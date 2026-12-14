# Licences and third-party notices

The root [LICENSE](LICENSE) retains the MIT licence for the original Self-Sequencer code, copyright © 2024 SesamePaste233. It does not replace the licences of bundled third-party code or grant rights to separately downloaded model weights.

## Bundled detector

`WordSpotter/adet/` and the accompanying detector build configuration derive from [DeepSolo](https://github.com/ViTAE-Transformer/DeepSolo), which builds on AdelaiDet and Detectron2. The [DeepSolo/AdelaiDet licence](licenses/DeepSolo-AdelaiDet.txt) permits non-commercial use and requires retention of its notices and disclaimer. The upstream text gives a contact for commercial licensing. Preserve the existing source-file notices, including Facebook and SenseTime notices.

The following identified subcomponents retain their own terms:

| Component | Licence and attribution |
| --- | --- |
| Deformable DETR attention and transformer code in `WordSpotter/adet/layers/`, its C++/CUDA attention sources, and model code bearing the SenseTime notice | Apache-2.0; copyright © 2020 SenseTime; see [full upstream licence](licenses/Deformable-DETR.txt) |
| `WordSpotter/adet/modeling/swin/swin_transformer.py` and Swin-derived window operations | MIT; copyright © 2021 Microsoft; see [Microsoft licence](licenses/Swin-Transformer.txt) and [source project's notices](licenses/Swin-Object-Detection.txt) |
| timm-derived operations identified in `WordSpotter/adet/modeling/vitae_v2/NormalCell.py` | Apache-2.0; see [timm licence](licenses/timm.txt) |
| Performer-derived operations identified in the ViTAE modules | MIT; see [performer-pytorch licence](licenses/performer-pytorch.txt); the source also credits Simo Ryu |

The bundled ViTAE-derived modules retain the terms and notices supplied through DeepSolo. Existing acknowledgements of ViTAE, timm, performer-pytorch and Simo Ryu are preserved in the source.

`Utils/fitCurves.py` adapts [Volker Poplawski's fitCurves implementation](https://github.com/volkerp/fitCurves), under the [MIT licence](licenses/fitCurves.txt), copyright © 2014 Volker Poplawski. The bundled version inlines the Bézier evaluation helpers and adjusts their calls. It also credits Philip J. Schneider's “An Algorithm for Automatically Fitting Digitized Curves,” *Graphics Gems*, Academic Press, 1990; that attribution is preserved.

## Model files and external dependencies

Two grouper checkpoints were present in the repository at the start of release preparation. The source archive includes the active `Grouper/grouper_model_v1_epoch2.pth`; the older checkpoint remains in Git history. No separate checkpoint licence was supplied. The repository's existing MIT notice is retained; rights to external training material are not extended by this notice.

The separately hosted detector and optional DeepFont weights are not part of the source archive. Their reuse must follow the terms supplied by their owners. Installed dependencies, such as PyTorch, Detectron2 and other Python packages, retain their respective licences and are not bundled in this deposit.

## Zenodo rights description

Describe the archive as **mixed licences: MIT for original code, with a non-commercial DeepSolo/AdelaiDet component and separately licensed subcomponents**. Retain the full texts in `licenses/` in the deposited source archive. Do not replace the non-commercial condition with a blanket MIT or Creative Commons declaration. The prepared `.zenodo.json` uses Zenodo's legacy “Other (Non-Commercial)” category (`other-nc`), which preserves the restrictive component's condition without assigning a new licence. The deposit's description gives the file-level scope; the release guide explains how to display the scoped licences in the Zenodo form.
