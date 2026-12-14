# Self-Sequencer: recognizing and sequencing place names in historical maps

Self-Sequencer extracts place names from map images and assembles their words in reading order. It combines DeepSolo word detection and recognition, duplicate detection across overlapping image patches, and an attentive pointer network that groups and sequences neighbouring words. Font style embeddings are optional and disabled by default.

The software was developed at the Digital Humanities Laboratory, EPFL, Lausanne, Switzerland. It accompanies **Mengjie Zou, Tianhao Dai, Rémi Petitpierre, Beatrice Vaienti, Frédéric Kaplan and Isabella di Lenardo, “Recognizing and sequencing multi-word texts in maps using an attentive pointer,” International Journal on Document Analysis and Recognition**, [doi:10.1007/s10032-026-00628-z](https://doi.org/10.1007/s10032-026-00628-z). The [manuscript is available on Infoscience](https://infoscience.epfl.ch/entities/publication/66df77d4-357e-4831-9528-712cd4c35d84).

![Example of place names detected and grouped on a historical map](Imgs/toponym_extractor.jpg)

## Archive contents

This release preserves the inference source code, the active Self-Sequencer checkpoint, the demonstration notebook and the documentation needed to use them. The large DeepSolo detector weights and its YAML configuration are supplied separately; the archive alone cannot run the full pipeline. Training scripts, training data and the article's evaluation outputs are not included.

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

The source archive excludes a previously compiled Windows extension and the superseded `grouper_model_epoch3.pth` checkpoint. Both remain in Git history. The extension must be built for the target environment.

## Installation

The original full pipeline uses Python 3.8, PyTorch 1.9.0, Detectron2 and an NVIDIA GPU with CUDA 11.1. A compatible CUDA toolkit and C++ compiler are needed to build the detector extension. The bundled deformable attention operator has no CPU implementation; the full pipeline has not been validated on Apple MPS. Release preparation does not change these runtime requirements.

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

These are the historical dependency pins. They are retained for reproducibility; installation and full map inference have not been revalidated during archive preparation. The bundled grouper checkpoints serialize Python model objects and require the matching model class definitions. PyTorch 2.6 and later also changed the default checkpoint loader, so installing a newer PyTorch version without adapting the loader is unsupported. Only load model files from a trusted source.

## Model files

Download and extract the [pretrained model package on Google Drive](https://drive.google.com/file/d/153le_wEwPnzm8G566AWmDaC5aSmjabQR/view?usp=sharing), listed by the original repository as approximately 1.23 GB. Arrange the files as follows:

```text
Models/
├── config_96voc.yaml
├── finetune_v2/
│   └── model.pth
└── DeepFontEncoder_full.pth  # needed only for optional style embeddings
```

The active grouper checkpoint is already included in `Grouper/grouper_model_v1_epoch2.pth`; the example below points to it directly. The default in `pipeline.py` instead expects a copy in `Models/`. The external detector package has not been included or checksum-verified in this source archive. Its continued availability and reuse terms are separate from the source deposit; see the [model manifest](docs/model_manifest.json).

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

The log records the configuration, timings and progress output. The complete configuration is returned by `get_default_config()`. In particular, the current defaults are a detection threshold of **0.6**, a minimum patch resolution of **384 pixels**, and **no visualization images**. Set `save_visualization_images` to `True` to save annotated images. The article's experimental configuration may differ from these software defaults.

## Outputs and interpretation

Results are written to `Results/<task_name>/` unless `output_dir` is changed.

| File | Contents |
| --- | --- |
| `stacked_detections.json` | Word detections before duplicates are merged |
| `flattened_detections.json` | Merged word records, including text, geometry and detector scores |
| `grouper_graph.gexf` | Directed grouping graph, readable with graph software |
| `grouper_graph.json` | Observed word sequences used to determine reading order |
| `toponym_detections.json` | Place-name records with `text`, `center` and an ordered `group` of word records |

Coordinates are image pixels, with the origin at the upper left. They are not geographic coordinates. Detector `score` values are retained in the word records, including within each place name's `group`. They are model scores, not calibrated confidence intervals. The pipeline does not produce calibrated probabilities for the assembled place names; inspect results before using them as verified transcriptions.

## Evaluation and related data

The project placed first in the [ICDAR 2025 MapText competition's text linking task](https://rrc.cvc.uab.es/?ch=32&com=evaluation&task=2). The original README reported the following illustrative timings on an NVIDIA GeForce RTX 3070 Laptop GPU (8 GB VRAM), with an AMD Ryzen 7 5800H and 16 GB RAM. Repeated-run variability was not reported; these are historical measurements.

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

Affiliation at creation: Digital Humanities Laboratory, EPFL, Lausanne, Switzerland. Contact: [Rémi Petitpierre](mailto:remi.petitpierre@epfl.ch). Research support: Digital Humanities Institute, EPFL.

Use [CITATION.cff](CITATION.cff) to cite the software and cite the article above when discussing the method. A software DOI will be assigned by Zenodo when the release is archived; the article DOI is a related identifier and must not be used as the software DOI.

## Licensing and acknowledgements

Original Self-Sequencer code is distributed under the [MIT licence](LICENSE), copyright © 2024 SesamePaste233. The bundled detector has separate terms: **DeepSolo/AdelaiDet is limited to non-commercial use**, while identified subcomponents use Apache-2.0 or MIT licences. The complete archive therefore cannot be described as uniformly MIT-licensed. The scope and full notices are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and `licenses/`. External model weights are not relicensed by this repository.

The pipeline uses [DeepSolo](https://github.com/ViTAE-Transformer/DeepSolo) for word spotting ([paper](https://arxiv.org/abs/2211.10772)) and optionally [DeepFont](https://arxiv.org/abs/1507.03196) for font style representation. It also includes code derived from Deformable DETR, Swin Transformer, ViTAE, timm and the Graphics Gems curve-fitting algorithm; see the third-party notices.

## Release validation

For metadata and archive checks, use a Git checkout with Python 3.8 or later and `PyYAML`, `jsonschema` and `tqdm` installed. Stage any intended release edits first, then run:

```sh
python scripts/validate_release.py
```

The checks do not import the CUDA pipeline. They validate citation metadata, ORCID checksums, model checksums, notebook cleanup and archive exclusions. Logs include their configuration and are written to `logs/`. The [release guide](docs/zenodo_release.md) records the remaining Zenodo publication steps and the EPFL community criteria.
