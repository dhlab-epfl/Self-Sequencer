# Licences and third-party notices

Original Self-Sequencer code uses the [MIT licence](LICENSE), copyright © 2024 SesamePaste233. Separate terms apply to the bundled code listed below. Downloaded model weights keep the terms supplied by their owners.

## Bundled detector

`WordSpotter/adet/` and its build configuration come from [DeepSolo](https://github.com/ViTAE-Transformer/DeepSolo), which builds on AdelaiDet and Detectron2. The [DeepSolo/AdelaiDet licence](licenses/DeepSolo-AdelaiDet.txt) allows non-commercial use and requires you to retain its notices and disclaimer. For commercial licensing, use the contact given in that licence. Keep the copyright notices already in the source files, including those from Facebook and SenseTime.

Some components have their own licences:

| Component | Licence and attribution |
| --- | --- |
| Deformable DETR attention and transformer code in `WordSpotter/adet/layers/`, its C++/CUDA attention sources, and model code bearing the SenseTime notice | Apache-2.0; copyright © 2020 SenseTime; see [full upstream licence](licenses/Deformable-DETR.txt) |
| `WordSpotter/adet/modeling/swin/swin_transformer.py` and Swin-derived window operations | MIT; copyright © 2021 Microsoft; see [Microsoft licence](licenses/Swin-Transformer.txt) and [source project's notices](licenses/Swin-Object-Detection.txt) |
| timm-derived operations in `WordSpotter/adet/modeling/vitae_v2/NormalCell.py` | Apache-2.0; see [timm licence](licenses/timm.txt) |
| Performer-derived operations in the ViTAE modules | MIT; see [performer-pytorch licence](licenses/performer-pytorch.txt); the source also credits Simo Ryu |

The ViTAE modules came through DeepSolo and retain the terms supplied with that code. Their source files also credit timm, performer-pytorch and Simo Ryu.

`Utils/fitCurves.py` adapts [Volker Poplawski's fitCurves implementation](https://github.com/volkerp/fitCurves), under the [MIT licence](licenses/fitCurves.txt), copyright © 2014 Volker Poplawski. The bundled version moves the Bézier evaluation helpers into the same file and adjusts their calls. It also credits Philip J. Schneider's “An Algorithm for Automatically Fitting Digitized Curves,” *Graphics Gems*, Academic Press, 1990.

## Models and dependencies

The archive includes `Grouper/grouper_model_v1_epoch2.pth`. The older checkpoint remains in Git history. The repository retains its original MIT notice. No separate checkpoint licence was supplied, and any rights in the training material remain with their owners.

Download the detector and optional DeepFont weights separately, under the terms supplied by their owners. PyTorch, Detectron2 and the other installed packages also retain their own licences; they are not bundled in the archive.

## Rights on Zenodo

The archive combines the original code's MIT licence with the non-commercial DeepSolo/AdelaiDet licence and the component licences listed above. Include the full texts in `licenses/` when distributing it.

`.zenodo.json` uses Zenodo's legacy **Other (Non-Commercial)** category (`other-nc`). The description explains which terms apply to which files. A single MIT or Creative Commons label would omit the detector's non-commercial restriction. The [release guide](docs/zenodo_release.md) gives the licence entries to use when editing the Zenodo form.
