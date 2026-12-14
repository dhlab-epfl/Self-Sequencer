"""Validate citation metadata and source-archive preparation without CUDA imports."""

import ast
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile
from urllib.request import urlopen

import jsonschema
from tqdm import tqdm
import yaml


ROOT = Path(__file__).resolve().parents[1]
CONFIG = {
    "root": str(ROOT),
    "community": "epfl",
    "article_doi": "10.1007/s10032-026-00628-z",
    "log_directory": "logs",
    "schemas": {
        "cff-1.2.0.schema.json": {
            "url": "https://raw.githubusercontent.com/citation-file-format/citation-file-format/1.2.0/schema.json",
            "sha256": "0b8d22140da702d766df318dcff3a91af2f39521298dcf36d76315fd99cc169b",
        },
        "zenodo-legacy.schema.json": {
            "url": "https://raw.githubusercontent.com/zenodo/zenodo/master/zenodo/modules/deposit/jsonschemas/deposits/records/legacyrecord.json",
            "sha256": "e275ddb915367510c4809db54b672fdd1fd31d133b55d9509eb2460022073562",
        },
    },
    "excluded_paths": [
        "WordSpotter/adet/_C.cp38-win_amd64.pyd",
        "Grouper/grouper_model_epoch3.pth",
    ],
}


def require(condition, message):
    """Raise a validation error when a required condition is false."""
    if not condition:
        raise ValueError(message)


def load_schema(name):
    """Load a checksum-pinned official schema, downloading it only when uncached."""
    spec = CONFIG["schemas"][name]
    path = ROOT / CONFIG["log_directory"] / "schema" / name
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urlopen(spec["url"], timeout=30) as response:
            path.write_bytes(response.read())
    require(hashlib.sha256(path.read_bytes()).hexdigest() == spec["sha256"],
            "Schema checksum differs: " + name)
    return json.loads(path.read_text(encoding="utf-8"))


def validate_schemas():
    """Check CFF and legacy Zenodo structures, including documented newer fields."""
    pairs = [("CITATION.cff", "cff-1.2.0.schema.json"),
             (".zenodo.json", "zenodo-legacy.schema.json")]
    for filename, schema_name in pairs:
        data = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8"))
        schema = load_schema(schema_name)
        if filename == ".zenodo.json":
            # The schema linked from developers.zenodo.org predates these
            # fields, which are documented in the current Zenodo JSON guide:
            # https://help.zenodo.org/docs/vcs/describe-software/zenodo-json/
            schema["properties"]["version"] = {"type": "string", "minLength": 1}
            schema["properties"]["language"] = {"type": "string", "pattern": "^[a-z]{3}$"}
        validator = jsonschema.validators.validator_for(schema)
        validator.check_schema(schema)
        validator(schema).validate(data)


def valid_orcid(value):
    """Verify an ORCID's syntax and ISO 7064 MOD 11-2 check digit."""
    if not re.fullmatch(r"\d{4}-\d{4}-\d{4}-\d{3}[\dX]", value):
        return False
    digits = value.replace("-", "")
    total = 0
    for character in digits[:-1]:
        total = (total + int(character)) * 2
    result = (12 - total % 11) % 11
    return digits[-1] == ("X" if result == 10 else str(result))


def validate_metadata():
    """Check author agreement, ORCIDs, version, EPFL fields and DOI separation."""
    zen = json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))
    cff = yaml.safe_load((ROOT / "CITATION.cff").read_text(encoding="utf-8"))
    require(zen["title"] == cff["title"], "Titles differ")
    require(zen["version"] == cff["version"], "Versions differ")
    require(len(zen["creators"]) == len(cff["authors"]) == 6, "Expected six creators")
    for creator, author in zip(zen["creators"], cff["authors"]):
        require(creator["name"] == author["family-names"] + ", " + author["given-names"],
                "Author names or order differ")
        require(valid_orcid(creator["orcid"]), "Invalid ORCID for " + creator["name"])
        require(author["orcid"] == "https://orcid.org/" + creator["orcid"], "ORCIDs differ")
        require("EPFL" in creator["affiliation"], "Missing EPFL affiliation")
    require({"identifier": CONFIG["community"]} in zen["communities"], "Missing EPFL community")
    require(zen["upload_type"] == "software" and zen["access_right"] == "open", "Wrong record type/access")
    require("doi" not in zen and "doi" not in cff, "Let Zenodo assign the software DOI")
    require(any(item["identifier"] == CONFIG["article_doi"] and item["relation"] == "isSupplementTo"
                for item in zen["related_identifiers"]), "Missing related article DOI")
    require(len(zen["description"].split()) >= 150, "Description needs substantive detail")
    require("remi.petitpierre@epfl.ch" in zen["description"], "Missing contact")
    require(zen["license"] == "other-nc" and "non-commercial" in zen["description"],
            "Bundled non-commercial component must be disclosed")
    require("license" not in cff and cff["license-url"].endswith("/THIRD_PARTY_NOTICES.md"),
            "CFF must describe mixed licensing")


def validate_models():
    """Verify all included model files against the model manifest."""
    manifest = json.loads((ROOT / "docs/model_manifest.json").read_text(encoding="utf-8"))
    for item in manifest["bundled_files"]:
        path = ROOT / item["path"]
        if not path.exists() and not item["included_in_source_archive"]:
            continue
        require(path.is_file(), "Missing model: " + item["path"])
        require(path.stat().st_size == item["bytes"], "Model size differs: " + item["path"])
        require(hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"],
                "Model checksum differs: " + item["path"])
    require(not manifest["external_package"]["included_in_source_archive"],
            "External weights need a revised manifest if bundled")


def validate_documentation():
    """Check documented API defaults, licensing files and notebook cleanup."""
    tree = ast.parse((ROOT / "pipeline.py").read_text(encoding="utf-8"))
    defaults_function = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                             and node.name == "get_default_config")
    defaults = ast.literal_eval(defaults_function.body[0].value)
    require(any(isinstance(node, ast.ClassDef) and node.name == "ToponymExtractor"
                for node in tree.body), "Documented API class is missing")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    require("from pipeline import ToponymExtractor, get_default_config" in readme, "Wrong example API")
    require(defaults["word_spotting_score_threshold"] == 0.6 and "**0.6**" in readme,
            "Document the current score threshold")
    require(defaults["save_visualization_images"] is False, "Review visualization default")
    require(defaults["pyramid_min_patch_resolution"] == 384 and "**384 pixels**" in readme,
            "Document the current patch resolution")
    for filename in ["LICENSE", "THIRD_PARTY_NOTICES.md", "licenses/DeepSolo-AdelaiDet.txt",
                     "licenses/Deformable-DETR.txt", "licenses/Swin-Transformer.txt"]:
        require((ROOT / filename).is_file(), "Missing licence: " + filename)
    notebook = json.loads((ROOT / "pipeline.ipynb").read_text(encoding="utf-8"))
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code":
            require(not cell.get("outputs") and cell.get("execution_count") is None,
                    "Notebook contains saved execution output")


def validate_archive():
    """Inspect a Git archive of the staged tree for required and excluded files."""
    # The index is read without staging or committing any files.
    tree = subprocess.check_output(["git", "write-tree"], cwd=ROOT, text=True).strip()
    payload = subprocess.check_output(["git", "archive", "--format=tar", tree], cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(payload)) as archive:
        names = set(archive.getnames())
    for filename in ["README.md", ".zenodo.json", "CITATION.cff", "THIRD_PARTY_NOTICES.md",
                     "Grouper/grouper_model_v1_epoch2.pth", "licenses/DeepSolo-AdelaiDet.txt"]:
        require(filename in names, "Archive missing " + filename + "; stage release files first")
    for filename in CONFIG["excluded_paths"]:
        require(filename not in names, "Unwanted archive file: " + filename)
    require(not any(part in {".git", "__pycache__", "logs", ".ipynb_checkpoints"}
                    for filename in names for part in Path(filename).parts),
            "Archive contains generated or internal files")
    require(not any(name.endswith((".pyd", ".pyc", ".DS_Store")) for name in names),
            "Archive contains platform binary or cache files")


def main():
    """Run release checks and save a timestamped text log including configuration."""
    directory = ROOT / CONFIG["log_directory"]
    directory.mkdir(exist_ok=True)
    path = directory / ("release_validation_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%SZ") + ".txt")
    checks = [validate_schemas, validate_metadata, validate_models,
              validate_documentation, validate_archive]
    failures = []
    with path.open("w", encoding="utf-8") as log:
        log.write("CONFIG " + json.dumps(CONFIG, sort_keys=True) + "\n")
        for check in tqdm(checks, desc="Release checks"):
            try:
                check()
                message = "PASS " + check.__name__
            except Exception as error:
                detail = error.message if isinstance(error, jsonschema.ValidationError) else str(error)
                message = "FAIL " + check.__name__ + ": " + detail
                failures.append(message)
            log.write(message + "\n")
            log.flush()
            tqdm.write(message)
        log.write("Scope: metadata and archive checks only; no end-to-end map inference.\n")
    print("Log:", path)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
