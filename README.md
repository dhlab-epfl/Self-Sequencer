# Self-Sequencer: recognizing and sequencing place names in historical maps

Automated toponym extraction pipeline for historical maps. This is the code repository for the project "**Automated Toponym Extraction Pipeline for Historical Maps**" at the Digital Humanities Lab, EPFL.

We use the DeepSolo model for word detection and recognition on overlapping cropped map regions and resolve redundant predictions in overlapping areas using directional cues.

Sequencing multi-word texts involves both linking segments together and ordering them. The Self-Sequencer consists of a Transformer encoder-decoder and an Attentive Pointer network. To recover the word ordering within each set, we use a consensus ranking strategy. Optional font style embeddings are disabled by default.

The software was developed at the Digital Humanities Laboratory, EPFL, Lausanne, Switzerland. It accompanies **Mengjie Zou, Tianhao Dai, Rémi Petitpierre, Beatrice Vaienti, Frédéric Kaplan and Isabella di Lenardo, “Recognizing and sequencing multi-word texts in maps using an attentive pointer,” International Journal on Document Analysis and Recognition**, [doi:10.1007/s10032-026-00628-z](https://doi.org/10.1007/s10032-026-00628-z). The [manuscript is available on Infoscience](https://infoscience.epfl.ch/entities/publication/66df77d4-357e-4831-9528-712cd4c35d84).

![Example of place names detected and grouped on a historical map](Imgs/toponym_extractor.jpg)

## Archive contents

The code is released in open access. The archive includes the active grouper checkpoint. Download the DeepSolo detector weights and YAML configuration separately, as explained under [Model files](#model-files). Training scripts, training data and the article's evaluation outputs are not included.

| Path | Contents |
| --- | --- |
| `pipeline.py` | `ToponymExtractor` and the default configuration |
| `WordSpotting.py`, `PatchCutter/` | Image tiling and word spotting |
| `Flattening.py` | Merging detections from overlapping patches |
| `ToponymsAssignment.py`, `Grouper/` | Grouping and word sequencing; the active checkpoint is `grouper_model_v1_epoch2.pth` |
| `WordSpotter/` | DeepSolo wrapper and bundled detector source, including CUDA extension sources |
| `StyleEmbedding.py`, `StyleEncoder/` | Optional font style encoding |
| `Utils/` | Geometry, serialization and visualization utilities |
| `pipeline.ipynb` | Step-by-step exploratory notebook; edit its local paths before running |
| `docs/model_manifest.json` | Checkpoint sizes, SHA-256 checksums and external model locations |
| `CITATION.cff`, `.zenodo.json` | Software citation and Zenodo deposit metadata |
| `LICENSE`, `THIRD_PARTY_NOTICES.md`, `licenses/` | Original MIT licence and the separate terms for bundled components |

Build the detector extension for your own machine. The archive omits the old Windows binary and the superseded `grouper_model_epoch3.pth` checkpoint; both remain in Git history.

## Installation

Run the full pipeline with Python 3.8, PyTorch 1.9.0, Detectron2 and an NVIDIA GPU with CUDA 11.1. Building the detector extension also requires a compatible CUDA toolkit and C++ compiler. Its deformable attention operator has no CPU implementation, and the full pipeline has not been tested on Apple MPS.

Run the following in a separate environment from the repository root:

```sh
git clone https://github.com/dhlab-epfl/Self-Sequencer.git
cd Self-Sequencer
conda create -n self-sequencer python=3.8 -y
conda activate self-sequencer
python -m pip install torch==1.9.0+cu111 torchvision==0.10.0+cu111 -f https://download.pytorch.org/whl/torch_stable.html
python -m pip install -r requirements.txt
python -m pip install detectron2 -f https://dl.fbaipublicfiles.com/detectron2/wheels/cu111/torch1.9/index.html
cd WordSpotter
python setup.py build develop
cd ..
```

These instructions use the original dependency versions. Installation and full map inference have not been retested for this release.

The grouper checkpoints contain serialized Python model objects, so their class definitions must be available when loading them. PyTorch 2.6 changed the default loader; using a newer version requires adapting the loading code. Only load model files from a trusted source.

## Model files

After setting up the environment, the pipeline requires trained weights for its neural networks. The weights are provided in an all-in-one `.7z` package. Put the extracted files inside `./Models` and configure the model paths when calling the pipeline.

**Google Drive**: [All In One](https://drive.google.com/file/d/153le_wEwPnzm8G566AWmDaC5aSmjabQR/view?usp=sharing) (listed as approximately 1.23 GB).

Arrange the files as follows:

```text
Models/
├── config_96voc.yaml
├── finetune_v2/
│   └── model.pth
└── DeepFontEncoder_full.pth  # needed only for optional style embeddings
```

The example below loads the included checkpoint from `Grouper/grouper_model_v1_epoch2.pth`. To use the default path in `pipeline.py`, copy it into `Models/`.

The external detector package is supplied through Google Drive. It has not been archived or checked against a checksum for this release. Its availability and licence terms depend on that separate distribution; the [model manifest](docs/model_manifest.json) records the files needed.

## Extract place names

Run Python from the repository root. Replace `Input/map.jpg` with your map image. Save the following as a local script, for example `run_map.py`:

```python
from contextlib import redirect_stdout, redirect_stderr
from datetime import datetime
from pathlib import Path
import json

from pipeline import ToponymExtractor, get_default_config
# Names required by the original serialized grouper checkpoint.
from Grouper.GrouperCaller_v1 import (
    GrouperTransformerEncoderDecoderAttentionNoFont, PointerNetwork, PositionalEncoding,
)

CONFIG = get_default_config()
CONFIG.update({
    "img_path": "Input/map.jpg",
    "task_name": "map",
    "output_dir": "Results/",
    "deepsolo_config_path": "Models/config_96voc.yaml",
    "deepsolo_model_path": "Models/finetune_v2/model.pth",
    "grouper_model_path": "Grouper/grouper_model_v1_epoch2.pth",
})

log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)
log_path = log_dir / f"map_inference_{datetime.now():%Y%m%d_%H%M%S}.txt"
with log_path.open("w", encoding="utf-8") as log:
    log.write("CONFIG " + json.dumps(CONFIG, ensure_ascii=False) + "\n")
    log.flush()
    with redirect_stdout(log), redirect_stderr(log):
        toponyms = ToponymExtractor(CONFIG).run()
print(f"Saved {len(toponyms)} place names; run log: {log_path}")
```

`get_default_config()` returns all settings. By default, the detection threshold is **0.6** and the minimum patch resolution is **384 pixels**. Visualization images are disabled; set `save_visualization_images` to `True` to save annotated maps. Check the article's experimental configuration when reproducing its results, since it may differ from these defaults. The example saves the settings and progress output in a dated log, together with the reported timings.

## Outputs and interpretation

Results are written to `Results/<task_name>/` unless `output_dir` is changed.

| File | Contents |
| --- | --- |
| `stacked_detections.json` | Word detections before duplicates are merged |
| `flattened_detections.json` | Merged word records, including text, geometry and detector scores |
| `grouper_graph.gexf` | Directed grouping graph, readable with graph software |
| `grouper_graph.json` | Observed word sequences used to determine reading order |
| `toponym_detections.json` | Place-name records with `text`, `center` and an ordered `group` of word records |

Coordinates are measured in image pixels from the upper-left corner. Each word record retains the detector's `score`, including within a place name's `group`. These scores have not been calibrated as probabilities, and the pipeline provides no calibrated confidence estimate for a complete place name. Check the transcriptions before using them.

## Evaluation and related data

The pipeline achieved 1st place in the text linking task at the [ICDAR 2025 MapText Competition](https://rrc.cvc.uab.es/?ch=32&com=evaluation&task=2). The timings below were reported in the original README for an NVIDIA GeForce RTX 3070 Laptop GPU (8 GB VRAM), with an AMD Ryzen 7 5800H and 16 GB RAM. The report gives no measurements of variation between runs.

| Image resolution | Approximate place names | Word spotting (s) | Flattening (s) | Assignment (s) | Total (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 7,400 × 6,200 | 300 | 33 | 45 | 32 | 120 |
| 8,200 × 6,300 | 3,000 | 104 | 218 | 45 | 367 |

Related datasets are deposited separately:

- [Paris and Jerusalem Maps Text Dataset, doi:10.5281/zenodo.14982663](https://doi.org/10.5281/zenodo.14982663).
- [London 1890s Ordnance Survey Text Layer, doi:10.5281/zenodo.14982947](https://doi.org/10.5281/zenodo.14982947).

## Authors, contact and citation

| Author | ORCID |
| --- | --- |
| Mengjie Zou | [0009-0006-4796-4968](https://orcid.org/0009-0006-4796-4968) |
| Tianhao Dai | [0009-0000-5639-3737](https://orcid.org/0009-0000-5639-3737) |
| Rémi Petitpierre | [0000-0001-9138-6727](https://orcid.org/0000-0001-9138-6727) |
| Beatrice Vaienti | [0000-0002-2379-2974](https://orcid.org/0000-0002-2379-2974) |
| Frédéric Kaplan | [0000-0002-6991-5730](https://orcid.org/0000-0002-6991-5730) |
| Isabella di Lenardo | [0000-0002-1747-9164](https://orcid.org/0000-0002-1747-9164) |

Affiliation at creation: Digital Humanities Laboratory, EPFL, Lausanne, Switzerland. Contact: [Rémi Petitpierre](mailto:remi.petitpierre@epfl.ch).

This research was funded by the Digital Humanities Institute at EPFL.

Use [CITATION.cff](CITATION.cff) to cite the software, and cite the article above when discussing the method. Zenodo will assign a software DOI when the release is archived. Keep the article DOI under related works.

## Licensing and acknowledgements

Original Self-Sequencer code uses the [MIT licence](LICENSE), copyright © 2024 SesamePaste233. **The bundled DeepSolo/AdelaiDet detector is restricted to non-commercial use.** Some of its components have Apache-2.0 or MIT licences. [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) explains which terms apply to which files, with the full texts in `licenses/`. Downloaded model weights keep the terms supplied by their owners.

Credits:

- **DeepSolo for word spotting**: [paper](https://arxiv.org/abs/2211.10772), [repository](https://github.com/ViTAE-Transformer/DeepSolo).
- **DeepFont for style recognition** (optional): [paper](https://arxiv.org/abs/1507.03196).

The third-party notices also cover code from Deformable DETR, Swin Transformer, ViTAE, timm and the Graphics Gems curve-fitting algorithm.

## Release validation

For metadata and archive checks, use a Git checkout with Python 3.8 or later and `PyYAML`, `jsonschema` and `tqdm` installed. Stage any intended release edits first, then run:

```sh
python scripts/validate_release.py
```

This checks the citation files and ORCIDs, verifies the model hashes, and inspects the notebook and archive contents. It runs without importing the CUDA pipeline and saves its configuration and results under `logs/`. Follow the [release guide](docs/zenodo_release.md) to publish on Zenodo and submit to the EPFL community.
