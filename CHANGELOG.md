# Changelog

## 1.0.0 — proposed Zenodo release

- Add citation files with all six authors and their ORCIDs, EPFL contact details, and links to the article and datasets.
- Rewrite the README to explain installation and use, the archive contents, and which licences apply.
- Correct the repository URL, example class name and documented defaults; add the missing NetworkX dependency.
- Include the third-party licence texts, including DeepSolo/AdelaiDet's non-commercial terms.
- Record checkpoint sizes and SHA-256 checksums in the model manifest.
- Clear saved notebook outputs; omit the old checkpoint and Windows binary from source archives.
- Add a script to check the metadata and archive, saving each run's settings and results in a text log.

The inference algorithms, defaults and active checkpoint are unchanged from commit `01696115a59d5e7c41b06c7174934eadf457e03f`. The release date and software DOI will be added after publication.
