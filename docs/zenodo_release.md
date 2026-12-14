# Zenodo release preparation

**Self-Sequencer 1.0.0** is the proposed release. It uses the research code from commit `01696115a59d5e7c41b06c7174934eadf457e03f` and includes all six article authors in the same order. Prepared on 14 December 2026; publication and DOI assignment are still pending.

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

Zenodo reads `.zenodo.json` ahead of `CITATION.cff`. Keep the authors, title and version consistent in both files. The JSON file also holds the description, six ORCIDs and keywords.

The description acknowledges EPFL support. The supplied material gives no external grant number.

## EPFL community criteria

The [EPFL curation policy](https://zenodo.org/communities/epfl/about) lists the criteria below. See also the [EPFL Library's Zenodo guidance](https://www.epfl.ch/campus/library/services-researchers/after-research/zenodo/).

| Criterion | Preparation |
| --- | --- |
| M1: EPFL affiliation at creation or submission | EPFL affiliation supplied for the creators |
| M2: EPFL author contact | Contact email and ORCID in the description, README and CFF |
| M3: Accessible content | Source archive prepared for open access; accessibility must be checked on the published record |
| M4: Detailed description | Description explains what the software does, what the archive contains and what is needed to run it |
| M5: Identifiable README | `README.md` at the archive root |
| M6: Zenodo-assigned main DOI | Article DOI appears only as a related work; software DOI awaits archiving |
| R1: All author ORCIDs | All six supplied and checked for valid check digits |
| R2: Human-readable title | Descriptive software title supplied |
| R3: Related works and DOIs | Article and two dataset DOIs supplied |
| R4: Required grant acknowledgements | EPFL support stated; no numbered grant identified in the supplied material |
| R5: Anonymized sensitive data | No research participant data are included; published author contact details are intentional |
| N1: Clean contents | Saved notebook outputs, old checkpoint and prebuilt Windows binary excluded or cleared |
| N2: Preferred licences | MIT terms for original code and non-commercial terms for the bundled detector are stated |
| N3: Detailed README | README explains the software's origin and method, describes the files and gives instructions for use, access and citation |
| N4: Thesis supervisor | Not identified as a thesis deposit |
| N5: Open formats | Source, Markdown, JSON, YAML and notebook files supplied; PyTorch checkpoint requires its documented loader and class definitions |
| N6: Source references | Upstream components credited and licence notices preserved |
| N7: Separate keywords | Keywords stored as individual entries |

EPFL curators decide whether to accept the record. Permissive licensing is a recommendation in their policy.

## Validation and archive

From the Git checkout, stage the intended release files and run:

```sh
python scripts/validate_release.py
```

The script checks the citation files, ORCIDs and model hashes, compares the README with the code, and inspects the staged archive. It saves the results and run settings in a dated `.txt` file under `logs/`.

On the first run, it downloads the official CFF 1.2.0 and Zenodo legacy JSON schemas and verifies their hashes. The Zenodo schema is older than its documented `version` and `language` fields, so the script adds those two string fields before checking the metadata.

`.gitattributes` excludes the old Windows binary, `WordSpotter/adet/_C.cp38-win_amd64.pyd`, and the superseded `Grouper/grouper_model_epoch3.pth` checkpoint from Git archives. The active checkpoint and detector extension sources remain included, along with the documentation and licence texts. To build a ZIP from the final release commit, run:

```sh
git archive --format=zip --prefix=Self-Sequencer-1.0.0/ -o ../Self-Sequencer-1.0.0.zip HEAD
```

Before running the full pipeline, download the DeepSolo files listed in the model manifest and install the documented NVIDIA/CUDA environment. Full map inference has not been retested for this release.

## Publish through the GitHub integration

1. Merge the reviewed preparation branch into `main` and use that commit for the release. Keep `.zenodo.json` and `CITATION.cff` in the release tree.
2. Sign into Zenodo and enable `dhlab-epfl/Self-Sequencer` in the GitHub integration. An organization owner may need to allow Zenodo access to this repository. Check whether the repository already belongs to an existing Zenodo software record before creating a new record.
3. Create the GitHub release with tag `v1.0.0`, title **Self-Sequencer 1.0.0**, and the release text below. With the integration enabled, publishing the release permanently archives it on Zenodo. Draft releases do not trigger archiving.
4. Compare the Zenodo record with the metadata above and check that its files are publicly downloadable. Confirm all six ORCIDs against `.zenodo.json`. Download the ZIP and check that the old Windows binary and superseded checkpoint are absent. If the integration has not requested inclusion in the EPFL community, submit the record from its Zenodo page.
5. Under Rights, keep the non-commercial condition and the description of which terms apply to which files. The legacy importer uses `other-nc`; the entries below can be used when editing the form. A single MIT or CC-BY label would omit the detector's restriction.
6. Add the assigned software DOI and actual release date to `CITATION.cff`, add the DOI badge to the README, and update the record metadata. Keep the article DOI in related works. For subsequent releases, retain the same Zenodo version series and update the version in both metadata files.

### Licence entries for the Zenodo form

- **MIT License** — original Self-Sequencer code and identified MIT subcomponents; retain their individual copyright notices.
- **Apache License 2.0** — Deformable DETR, timm and the other Apache-licensed components listed in `THIRD_PARTY_NOTICES.md`.
- **Custom: DeepSolo/AdelaiDet non-commercial licence** — applies to the bundled detector except separately licensed subcomponents; link to `https://github.com/dhlab-epfl/Self-Sequencer/blob/main/licenses/DeepSolo-AdelaiDet.txt` and preserve the full notice in the archive.

Zenodo supports [custom licences and uploads with several licences](https://help.zenodo.org/docs/deposit/describe-records/licenses/). The legacy GitHub JSON format accepts one category. Use the description and included notices to explain which files each licence covers.

### Ready-to-use release text

Self-Sequencer is an automated toponym extraction pipeline for historical maps. Sequencing multi-word texts involves both linking segments together and ordering them.

We use the DeepSolo model for word detection and recognition on overlapping cropped map regions and resolve redundant predictions in overlapping areas using directional cues. The Self-Sequencer consists of a Transformer encoder-decoder and an Attentive Pointer network. To recover the word ordering within each set, we use a consensus ranking strategy.

Release 1.0.0 includes the inference code and active grouper checkpoint. The notebook shows the pipeline's individual steps, and the README explains installation and use. The algorithms and checkpoint are unchanged from the preceding research version. Citation files give all six authors' ORCIDs and link to the article and datasets; the model manifest records checkpoint hashes.

Running the full pipeline requires the documented Python 3.8 / PyTorch 1.9 / CUDA environment and a separate download of the detector weights and configuration.

Original code uses the MIT licence. The bundled DeepSolo/AdelaiDet detector is restricted to non-commercial use; see the third-party notices for the terms that apply to each component.

## Sources

- [EPFL community curation policy](https://zenodo.org/communities/epfl/about).
- [EPFL Library: EPFL community on Zenodo](https://www.epfl.ch/campus/library/services-researchers/after-research/zenodo/).
- [Zenodo: software metadata in .zenodo.json](https://help.zenodo.org/docs/vcs/describe-software/zenodo-json/).
- [Zenodo: archiving software releases](https://help.zenodo.org/docs/vcs/archive-software/vcs-upload/).
- [Zenodo: custom and mixed licences](https://help.zenodo.org/docs/deposit/describe-records/licenses/).
- [Zenodo's current legacy licence vocabulary, including other-nc](https://github.com/zenodo/zenodo-rdm/blob/master/legacy/zenodo_legacy/data/legacy_licenses.json).
