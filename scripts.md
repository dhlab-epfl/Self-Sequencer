# Release preparation scripts

Run `scripts/validate_release.py` from a Git checkout after staging the files intended for release:

```sh
python scripts/validate_release.py
```

It requires Python 3.8 or later, PyYAML, jsonschema and tqdm. Settings are at the top of the script. Each run saves them with the results in a dated text log under `logs/`.

The first run downloads the official metadata schemas into `logs/schema/` and checks their SHA-256 hashes. Later runs use the cached files. The script runs without importing the CUDA pipeline.

| Function | Purpose |
| --- | --- |
| `require` | Raises an error if a required condition is false. |
| `load_schema` | Loads a cached schema or downloads it, then checks its SHA-256 hash. |
| `validate_schemas` | Checks CITATION.cff against the CFF 1.2.0 schema and .zenodo.json against Zenodo's legacy schema, adding the documented version and language fields. |
| `valid_orcid` | Checks an ORCID's format and ISO 7064 MOD 11-2 check digit. |
| `validate_metadata` | Checks that the citation files agree on authors, ORCIDs and version, and include the EPFL details, licence terms and related article DOI. |
| `validate_models` | Checks model sizes and SHA-256 hashes against the manifest. |
| `validate_documentation` | Compares the documented API and defaults with the code, then checks licence files and saved notebook outputs. |
| `validate_archive` | Checks a Git archive of the staged files for required content and unwanted binaries or generated files. |
| `main` | Runs the checks with a progress bar and writes the settings and results to a dated text log. |
