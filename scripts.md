# Release preparation scripts

`scripts/validate_release.py` checks the staged release without importing the CUDA inference pipeline; its configuration is at the top of the file, and timestamped text logs include that configuration.

- `require` raises a validation error when a required condition is false.
- `load_schema` loads an official metadata schema from a local cache or its upstream URL and verifies its SHA-256 checksum.
- `validate_schemas` validates CITATION.cff against the official CFF 1.2.0 schema and .zenodo.json against Zenodo's legacy structural schema extended with the currently documented version and language fields.
- `valid_orcid` verifies ORCID syntax and the ISO 7064 MOD 11-2 check digit.
- `validate_metadata` checks author order, ORCIDs, version agreement, EPFL affiliation and community, contact details, licence disclosure and DOI separation.
- `validate_models` verifies model sizes and SHA-256 checksums against the manifest.
- `validate_documentation` checks the documented API and defaults, licence files and notebook cleanup.
- `validate_archive` inspects a Git archive of the staged tree for required files, excluded binaries and generated files.
- `main` runs the checks with a progress bar and saves the results and configuration in a timestamped text log.

Run from a Git checkout after staging the intended release files:

```sh
python scripts/validate_release.py
```

Dependencies: Python 3.8 or later, PyYAML, jsonschema and tqdm; the first run needs network access to cache the checksum-pinned official schemas under `logs/schema/`.
