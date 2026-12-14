# Zenodo release preparation

Prepared on 14 December 2026 for **Self-Sequencer 1.0.0**, based on source commit `01696115a59d5e7c41b06c7174934eadf457e03f`. All six article authors are included as software creators, in the article's order. The release has not been published and no software DOI has been assigned.

## Record metadata

| Field | Prepared value |
| --- | --- |
| Title | Self-Sequencer: recognizing and sequencing place names in historical maps |
| Resource type | Software |
| Version / proposed Git tag | `1.0.0` / `v1.0.0` |
| Creators | Mengjie Zou; Tianhao Dai; Rémi Petitpierre; Beatrice Vaienti; Frédéric Kaplan; Isabella di Lenardo |
| Affiliation at creation | Digital Humanities Laboratory, EPFL, Lausanne, Switzerland |
| Contact | Rémi Petitpierre, remi.petitpierre@epfl.ch; ORCID 0000-0001-9138-6727 |
| Community | EPFL - École Polytechnique Fédérale de Lausanne (`epfl`) |
| Access | Open files, subject to the stated reuse licences |
| Rights | Mixed licences; the bundle includes the non-commercial DeepSolo/AdelaiDet component |
| Language | English |
| Related article | `10.1007/s10032-026-00628-z`, relation **Is supplement to** |
| Related datasets | `10.5281/zenodo.14982663` and `10.5281/zenodo.14982947`, relation **References** |
| Main DOI | Leave unset so Zenodo assigns a software DOI |

The full description, six ORCIDs and separate keywords are in `.zenodo.json`. It takes precedence over `CITATION.cff` in Zenodo's GitHub integration, so changes to authors, title or version must be reflected in both files. No external grant number has been supplied; no grant identifier has been invented. EPFL research support is acknowledged in the description.

## EPFL community criteria

This table applies the [EPFL curation policy](https://zenodo.org/communities/epfl/about), linked from the [EPFL Library's Zenodo guidance](https://www.epfl.ch/campus/library/services-researchers/after-research/zenodo/).

| Criterion | Preparation |
| --- | --- |
| M1: EPFL affiliation at creation or submission | EPFL affiliation supplied for the creators |
| M2: EPFL author contact | Contact email and ORCID in the description, README and CFF |
| M3: Accessible content | Source archive prepared for open access; accessibility must be checked on the published record |
| M4: Detailed description | Standalone description explains the method, contents, dependencies, outputs and limitations |
| M5: Identifiable README | `README.md` at the archive root |
| M6: Zenodo-assigned main DOI | Article DOI appears only as a related work; software DOI awaits archiving |
| R1: All author ORCIDs | All six supplied and checked for valid check digits |
| R2: Human-readable title | Descriptive software title supplied |
| R3: Related works and DOIs | Article and two dataset DOIs supplied |
| R4: Required grant acknowledgements | EPFL support stated; no numbered grant identified in the supplied material |
| R5: Anonymized sensitive data | No research participant data are included; published author contact details are intentional |
| N1: Clean contents | Saved notebook outputs, old checkpoint and prebuilt Windows binary excluded or cleared |
| N2: Preferred licences | Original MIT terms retained; bundled non-commercial terms disclosed, so the archive is not wholly permissive |
| N3: Detailed README | Authors, place of creation, method, organization, formats, installation, models, access and citation documented |
| N4: Thesis supervisor | Not identified as a thesis deposit |
| N5: Open formats | Source, Markdown, JSON, YAML and notebook files supplied; PyTorch checkpoint requires its documented loader and class definitions |
| N6: Source references | Upstream components credited and licence notices preserved |
| N7: Separate keywords | Keywords stored as individual entries |

EPFL community acceptance is decided by its curators after submission. The non-commercial upstream condition affects reuse; a permissive licence is a preference in the policy, rather than a MUST criterion.

## Validation and archive

From the Git checkout, stage the intended release files and run:

```sh
python scripts/validate_release.py
```

This validates the CFF 1.2.0 and Zenodo legacy JSON structures, checks metadata agreement and ORCID check digits, verifies checkpoint hashes, checks the README against source defaults, and inspects the staged source archive. Zenodo's linked legacy schema predates the currently documented `version` and `language` fields; the validator adds those two string fields explicitly. It writes a timestamped `.txt` log with its configuration under `logs/`. The first run downloads checksum-pinned official schemas into the ignored local cache.

The archive uses `.gitattributes` to exclude `WordSpotter/adet/_C.cp38-win_amd64.pyd` and the superseded `Grouper/grouper_model_epoch3.pth`. It retains the active checkpoint, detector extension sources, documentation and full licence texts. A source archive can be generated from the final release commit:

```sh
git archive --format=zip --prefix=Self-Sequencer-1.0.0/ -o ../Self-Sequencer-1.0.0.zip HEAD
```

Full map inference has not been revalidated during preparation. It requires the separately hosted DeepSolo package and a suitable NVIDIA/CUDA environment. The model manifest records this external dependency rather than claiming that all pretrained weights are archived.

## Publish through the GitHub integration

1. Merge the reviewed preparation branch into `main` and use that commit for the release. Keep `.zenodo.json` and `CITATION.cff` in the release tree.
2. Sign into Zenodo and enable `dhlab-epfl/Self-Sequencer` in the GitHub integration. An organization owner may need to allow Zenodo access to this repository. Check whether the repository already belongs to an existing Zenodo software record before creating a new record.
3. Create the GitHub release with tag `v1.0.0`, title **Self-Sequencer 1.0.0**, and the release text below. Publishing this release triggers permanent archiving when the integration is enabled; a draft GitHub release does not.
4. Inspect the resulting Zenodo record: confirm the six creators and ORCIDs, version, detailed description, related works, open files and assigned software DOI. Download the archived ZIP and confirm that the unwanted binary and old checkpoint are absent. Check the EPFL community request; if it was not created by the integration, submit the record to the EPFL community from the record page.
5. Inspect the record's Rights section. The legacy importer uses `other-nc` for this mixed bundle. Preserve the non-commercial condition and the file-level scope in the description; use the scoped licence entries below if editing the form. Do not leave the record labelled solely MIT or with Zenodo's default CC-BY licence.
6. Add the assigned software DOI and actual release date to `CITATION.cff`, add the DOI badge to the README, and update the record metadata. Keep the article DOI in related works. For subsequent releases, retain the same Zenodo version series and update the version in both metadata files.

### Scoped rights entries for the Zenodo form

- **MIT License** — original Self-Sequencer code and identified MIT subcomponents; retain their individual copyright notices.
- **Apache License 2.0** — identified Deformable DETR, timm and other Apache-licensed subcomponents; retain the scope in `THIRD_PARTY_NOTICES.md`.
- **Custom: DeepSolo/AdelaiDet non-commercial licence** — applies to the bundled detector except separately licensed subcomponents; link to `https://github.com/dhlab-epfl/Self-Sequencer/blob/main/licenses/DeepSolo-AdelaiDet.txt` and preserve the full notice in the archive.

Zenodo supports [custom and mixed licence entries](https://help.zenodo.org/docs/deposit/describe-records/licenses/). Its legacy GitHub JSON format accepts a single licence category, so the detailed scope remains in the description and included notices.

### Ready-to-use release text

Self-Sequencer extracts place names from historical maps and assembles their words in reading order. It combines DeepSolo word spotting, merging of overlapping detections, and an attentive pointer network for grouping and sequencing words.

This first archival release contains the inference source code, active grouper checkpoint, exploratory notebook, model manifest and usage documentation. It adds citation metadata with six author ORCIDs, related article and dataset DOIs, and EPFL community information. The inference algorithms and active checkpoint are unchanged from the preceding research-code version.

The full pipeline uses the documented Python 3.8 / PyTorch 1.9 / CUDA environment. The large detector weights and configuration remain a separate download. Original code is MIT-licensed; the bundled DeepSolo/AdelaiDet detector has a non-commercial condition. See the README and third-party notices for details.

## Sources

- [EPFL community curation policy](https://zenodo.org/communities/epfl/about).
- [EPFL Library: EPFL community on Zenodo](https://www.epfl.ch/campus/library/services-researchers/after-research/zenodo/).
- [Zenodo: software metadata in .zenodo.json](https://help.zenodo.org/docs/vcs/describe-software/zenodo-json/).
- [Zenodo: archiving software releases](https://help.zenodo.org/docs/vcs/archive-software/vcs-upload/).
- [Zenodo: custom and mixed licences](https://help.zenodo.org/docs/deposit/describe-records/licenses/).
- [Zenodo's current legacy licence vocabulary, including other-nc](https://github.com/zenodo/zenodo-rdm/blob/master/legacy/zenodo_legacy/data/legacy_licenses.json).
