# Neural Cellular Automata for Hippocampus Segmentation

Can a segmentation model fix itself after part of it gets wiped out? That was the question behind this project, which I worked on as a lab project at TU Darmstadt.

We trained a tiny Neural Cellular Automaton (NCA) to segment the hippocampus in brain MRI slices, then deliberately destroyed chunks of its internal state halfway through inference to see if it would grow the segmentation back. Spoiler: it mostly does. To keep ourselves honest, we also trained nnU-Net on the same data as a strong conventional baseline.

The idea comes from [Growing Neural Cellular Automata](https://distill.pub/2020/growing-ca/) (Mordvintsev et al., 2020). The baseline is [nnU-Net](https://www.nature.com/articles/s41592-020-01008-z) (Isensee et al., 2021). Data is Task04 (Hippocampus) from the [Medical Segmentation Decathlon](http://medicaldecathlon.com/).

## What we found

- The final NCA has just **9,600 parameters** (about a 60 KB checkpoint) and reaches a **test Dice of 0.717** (best validation 0.748).
- nnU-Net, with 300k+ parameters, gets **0.789** validation Dice. So it wins on raw accuracy, which is no surprise.
- Where the NCA gets interesting is damage. After we zero out part of the grid mid-inference:
  - **10% damage:** it recovers 99–100% of its original Dice. Basically fully healed.
  - **30% damage:** 79–90% recovery.
  - **50% damage:** still 75–87% recovery, even with half the state gone.

A regular feedforward U-Net has no way to do this. Once its activations are corrupted, the output is just wrong.

## How we got there

Our first NCA was pretty weak. Most of the gains came from data augmentation (Albumentations + TorchIO) and then giving the model more channels.

| Stage | Channels / hidden | Augmentation | Params | Best val Dice | Test Dice |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Baseline | 16 / 64 | none | 4,352 | 0.563 | 0.560 |
| Short aug run | 16 / 64 | 60 epochs | 4,352 | 0.568 | 0.568 |
| Longer aug run | 16 / 64 | 187 epochs | 4,352 | 0.619 | 0.626 |
| **Final** | **24 / 96** | **180 epochs** | **9,600** | **0.748** | **0.717** |

nnU-Net (2D config, fold 0) used 1.58 GB VRAM and scored 0.786 on the anterior and 0.792 on the posterior hippocampus, measured on 52 held-out validation cases (`results/nnunet_eval/metrics.json`).

## Pictures

NCA vs nnU-Net on a few slices (MRI, ground truth, NCA, nnU-Net, and nnU-Net's error map):

![Model comparison](results/model_comparison_visual.png)

Training curves for both:

![Training curves](results/comparative_training_curves.png)

The NCA healing itself after 35% of its cells are wiped at step 16:

![Healing grid](results/comparative_healing_grid.png)

Recovery across damage levels and timings:

![Repair analysis](results/comparative_repair_analysis.png)

## Running it

Everything was built to fit on a GTX 1650 (4 GB VRAM) with 8–16 GB of RAM.

### NCA

```bash
pip install -r requirements.txt

# get the data and cut the 3D volumes into 2D slices
python scripts/download_data.py
python scripts/preprocess_data.py

# train
python scripts/train.py --epochs 180 --batch_size 16 --n_channels 24 --hidden_dim 96 \
  --nca_steps_min 20 --nca_steps_max 36 --eval_steps 32 --augment

# damage it and watch it repair
python scripts/repair_experiment.py

# make the figures
python scripts/visualize.py
```

### nnU-Net

```bash
pip install nnunetv2

# point these wherever you keep the data
export nnUNet_raw=data/nnunet_raw
export nnUNet_preprocessed=data/nnunet_preprocessed
export nnUNet_results=data/nnunet_results

python -m nnunetv2.experiment_planning.plan_and_preprocess_entrypoints -d 004 -c 2d
python nnunet/run_training.py --fold 0 --device cuda
python nnunet/run_predict_eval.py --fold 0
```

More detail is in [nnunet/README.md](nnunet/README.md).

## What's where

- `src/` – the NCA model, dataset, augmentations, training loop, damage functions and plotting
- `scripts/` – download, preprocess, train, repair experiment, visualize
- `nnunet/` – dataset setup, training, prediction and evaluation for nnU-Net
- `checkpoints/` – trained NCA weights
- `results/` – plots, GIFs and metrics
- `docs/REPORT.md` – the full write-up with all the numbers
- `Hippocampus_Segmentation_NCA_and_nnUNet.pptx` – our presentation

## Corners we cut

We had one small GPU, so:

- It's 2D only. We take axial slices instead of running a full 3D NCA.
- We used 40 volumes (1,044 slices), not the whole dataset.
- Images are downsized to 64×64 so backprop through all the NCA steps fits in memory.
- Damage is just rectangles zeroed out. Real-world corruption would be messier.

## License

MIT. This is a student lab project from TU Darmstadt, a proof-of-concept and not a clinical tool.
