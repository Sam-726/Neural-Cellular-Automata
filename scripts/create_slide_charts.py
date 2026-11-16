"""
Generate styled charts matching the demo presentation theme for the nnU-Net slides.
Colors:
  #A8322B : Primary burgundy / crimson red
  #C9D2D8 : Secondary light steel grey-blue
  #5E7A8A : Slate teal-blue
  #1E252B : Dark charcoal text
  #8C9AA3 : Medium slate grey (axes)
  #E6E9EC : Subtle gridlines
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

OUT_DIR = Path("generated_slide_assets")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Set common font settings
plt.rcParams["font.sans-serif"] = ["Calibri", "Segoe UI", "Arial", "DejaVu Sans"]
plt.rcParams["font.serif"] = ["Cambria", "Georgia", "Times New Roman", "DejaVu Serif"]
plt.rcParams["text.color"] = "#1E252B"
plt.rcParams["axes.labelcolor"] = "#1E252B"
plt.rcParams["xtick.color"] = "#1E252B"
plt.rcParams["ytick.color"] = "#8C9AA3"


# ==============================================================================
# 1. Slide 7 - Left Chart: Dice across all runs (NCA + nnU-Net)
# ==============================================================================
def create_all_runs_dice_chart():
    fig, ax = plt.subplots(figsize=(8.0, 5.0), dpi=250)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    models = ["Baseline", "Aug. 60 ep", "Aug. 187 ep", "Bigger NCA", "nnU-Net (2D)"]
    val_dice = [0.563, 0.568, 0.619, 0.748, 0.789]
    test_dice = [0.560, 0.568, 0.626, 0.717, 0.789] # For nnUNet, 52 held-out val cases serve as benchmark

    x = np.arange(len(models))
    width = 0.35

    rects1 = ax.bar(x - width/2, val_dice, width, label="Best val Dice", color="#C9D2D8", edgecolor="none")
    rects2 = ax.bar(x + width/2, test_dice, width, label="Test / Holdout Dice", color="#A8322B", edgecolor="none")

    # Titles & labels
    ax.set_title("Dice (higher is better)", fontsize=18, fontfamily="serif", pad=20, color="#1E252B")
    ax.set_xticks(x)
    ax.set_xticklabels(models, fontsize=12, fontweight="medium")
    ax.set_ylim(0.40, 0.88)
    ax.set_yticks([0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85])
    ax.set_yticklabels([f"{y:.2f}" for y in [0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85]], fontsize=11)

    # Gridlines
    ax.grid(axis="y", color="#E6E9EC", linewidth=1.0, zorder=0)
    ax.set_axisbelow(True)

    # Spines
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color("#8C9AA3")
    ax.spines["bottom"].set_linewidth(1.0)
    ax.tick_params(axis="x", length=0, pad=8)
    ax.tick_params(axis="y", length=0, pad=8)

    # Add value labels
    for r in rects1:
        h = r.get_height()
        ax.text(r.get_x() + r.get_width()/2., h + 0.008, f"{h:.2f}",
                ha="center", va="bottom", fontsize=11, color="#1E252B")

    for r in rects2:
        h = r.get_height()
        ax.text(r.get_x() + r.get_width()/2., h + 0.008, f"{h:.2f}",
                ha="center", va="bottom", fontsize=11, color="#1E252B", fontweight="bold" if r == rects2[-1] else "normal")

    # Legend
    legend = ax.legend(loc="upper left", frameon=False, fontsize=11, ncol=2)
    for text in legend.get_texts():
        text.set_color("#1E252B")

    plt.tight_layout()
    out_file = OUT_DIR / "chart_all_runs_dice.png"
    plt.savefig(out_file, dpi=250)
    plt.close()
    print("Saved:", out_file)


# ==============================================================================
# 2. Slide 7 - Right Chart: Parameters & Model Capacity Scale
# ==============================================================================
def create_model_scale_chart():
    fig, ax = plt.subplots(figsize=(6.0, 5.0), dpi=250)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    models = ["NCA (Base)", "NCA (Final)", "nnU-Net 2D"]
    params = [4.352, 9.600, 312.000] # in thousands

    x = np.arange(len(models))
    width = 0.45

    colors = ["#C9D2D8", "#5E7A8A", "#A8322B"]
    rects = ax.bar(x, params, width, color=colors, edgecolor="none")

    ax.set_title("Parameters (in thousands)", fontsize=18, fontfamily="serif", pad=20, color="#1E252B")
    ax.set_xticks(x)
    ax.set_xticklabels(models, fontsize=12, fontweight="medium")
    ax.set_ylim(0, 360)
    ax.set_yticks([0, 50, 100, 150, 200, 250, 300, 350])
    ax.set_yticklabels(["0", "50k", "100k", "150k", "200k", "250k", "300k", "350k"], fontsize=11)

    ax.grid(axis="y", color="#E6E9EC", linewidth=1.0, zorder=0)
    ax.set_axisbelow(True)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color("#8C9AA3")
    ax.spines["bottom"].set_linewidth(1.0)
    ax.tick_params(axis="x", length=0, pad=8)
    ax.tick_params(axis="y", length=0, pad=8)

    labels = ["4,352", "9,600", "312,000\n(32.5×)"]
    for r, lbl in zip(rects, labels):
        h = r.get_height()
        ax.text(r.get_x() + r.get_width()/2., h + 6, lbl,
                ha="center", va="bottom", fontsize=11, color="#1E252B", fontweight="bold")

    plt.tight_layout()
    out_file = OUT_DIR / "chart_model_scale.png"
    plt.savefig(out_file, dpi=250)
    plt.close()
    print("Saved:", out_file)


# ==============================================================================
# 3. Slide 10 - Line chart: Test Dice by run including nnU-Net
# ==============================================================================
def create_test_dice_progression_chart():
    fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=250)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    runs = ["Baseline", "Aug. 60 ep", "Aug. 187 ep", "Bigger NCA", "nnU-Net 2D"]
    dices = [0.560, 0.568, 0.626, 0.717, 0.789]

    ax.plot(runs[:4], dices[:4], color="#A8322B", linewidth=3.2, marker="o", markersize=9, zorder=3)
    # Dashed connection to nnUNet to distinguish paradigm
    ax.plot(runs[3:], dices[3:], color="#5E7A8A", linewidth=3.2, linestyle="--", marker="s", markersize=9, zorder=3, label="Standard Deep Learning")

    ax.set_title("Test / Holdout Dice by Run", fontsize=18, fontfamily="serif", pad=20, color="#1E252B")
    ax.set_ylim(0.50, 0.85)
    ax.set_yticks([0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85])
    ax.set_yticklabels([f"{y:.2f}" for y in [0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85]], fontsize=11)
    ax.set_xticklabels(runs, fontsize=12, fontweight="medium")

    ax.grid(axis="y", color="#E6E9EC", linewidth=1.0, zorder=0)
    ax.set_axisbelow(True)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color("#8C9AA3")
    ax.spines["bottom"].set_linewidth(1.0)
    ax.tick_params(axis="x", length=0, pad=8)
    ax.tick_params(axis="y", length=0, pad=8)

    # Values on points
    for i, (r, d) in enumerate(zip(runs, dices)):
        color = "#5E7A8A" if i == 4 else "#A8322B"
        y_offset = 0.015 if i != 1 else 0.012
        ax.text(i, d + y_offset, f"{d:.3f}", ha="center", va="bottom",
                fontsize=11.5, fontweight="bold", color=color)

    plt.tight_layout()
    out_file = OUT_DIR / "chart_progression_with_nnunet.png"
    plt.savefig(out_file, dpi=250)
    plt.close()
    print("Saved:", out_file)


# ==============================================================================
# 4. Slide 8 - Clean Visual Slice Comparison Graphic
# ==============================================================================
def create_visual_comparison_graphic():
    import nibabel as nib
    import torch
    import sys
    sys.path.insert(0, str(Path(r"e:\Self repairing segmentation")))
    from src.nca_model import NCAModel

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    nca = NCAModel(n_channels=24, hidden_dim=96).to(device)
    ckpt = torch.load(Path(r"e:\Self repairing segmentation\checkpoints\best_model_aug.pt"), map_location=device, weights_only=False)
    nca.load_state_dict(ckpt["model_state_dict"])
    nca.eval()

    cases = ["hippocampus_017", "hippocampus_107"]
    fig, axes = plt.subplots(2, 5, figsize=(14, 5.6), dpi=250)
    fig.patch.set_facecolor("white")

    for row, case_id in enumerate(cases):
        mri_path = Path(rf"e:\Self repairing segmentation\data\nnunet_raw\Dataset004_Hippocampus\imagesTr\{case_id}_0000.nii.gz")
        gt_path = Path(rf"e:\Self repairing segmentation\data\nnunet_preprocessed\Dataset004_Hippocampus\gt_segmentations\{case_id}.nii.gz")
        pred_path = Path(rf"e:\Self repairing segmentation\data\nnunet_results\Dataset004_Hippocampus\nnUNetTrainer_1epoch__nnUNetPlans__2d\fold_0\validation\{case_id}.nii.gz")

        mri_vol = nib.load(mri_path).get_fdata()
        gt_vol = nib.load(gt_path).get_fdata()
        pred_vol = nib.load(pred_path).get_fdata()

        best_slice = int(np.argmax([gt_vol[i].sum() for i in range(gt_vol.shape[0])]))

        mri_slice = mri_vol[best_slice]
        gt_slice = (gt_vol[best_slice] > 0).astype(np.float32)
        nnunet_slice = (pred_vol[best_slice] > 0).astype(np.float32)

        mri_norm = (mri_slice - mri_slice.min()) / (mri_slice.max() - mri_slice.min() + 1e-8)

        # NCA run
        H, W = mri_slice.shape
        pad_h = (64 - H) // 2
        pad_w = (64 - W) // 2
        mri_64 = np.zeros((64, 64), dtype=np.float32)
        mri_64[pad_h:pad_h+H, pad_w:pad_w+W] = mri_norm

        with torch.no_grad():
            img_t = torch.from_numpy(mri_64).unsqueeze(0).unsqueeze(0).to(device)
            logits = nca(img_t, n_steps=32)
            nca_pred_64 = (torch.sigmoid(logits[0, 0]) > 0.5).cpu().numpy().astype(np.float32)
        nca_slice = nca_pred_64[pad_h:pad_h+H, pad_w:pad_w+W]

        def dice(p, g):
            return (2.0 * (p*g).sum() + 1e-6) / (p.sum() + g.sum() + 1e-6)

        d_nca = dice(nca_slice, gt_slice)
        d_nn = dice(nnunet_slice, gt_slice)

        # Col 0: MRI
        axes[row, 0].imshow(mri_norm, cmap="gray", origin="lower")
        axes[row, 0].set_title(f"MRI: {case_id}", fontsize=11, fontweight="bold", fontfamily="sans-serif", pad=8)
        axes[row, 0].axis("off")

        # Col 1: Ground Truth
        axes[row, 1].imshow(mri_norm, cmap="gray", origin="lower")
        axes[row, 1].imshow(gt_slice, cmap="Greens", alpha=0.55, origin="lower")
        axes[row, 1].set_title("Ground Truth Mask", fontsize=11, fontweight="bold", fontfamily="sans-serif", pad=8)
        axes[row, 1].axis("off")

        # Col 2: NCA
        axes[row, 2].imshow(mri_norm, cmap="gray", origin="lower")
        axes[row, 2].imshow(nca_slice, cmap="Reds", alpha=0.55, origin="lower")
        axes[row, 2].set_title(f"NCA (9.6k)\nDice: {d_nca:.3f}", fontsize=11, fontweight="bold", fontfamily="sans-serif", pad=8)
        axes[row, 2].axis("off")

        # Col 3: nnU-Net
        axes[row, 3].imshow(mri_norm, cmap="gray", origin="lower")
        axes[row, 3].imshow(nnunet_slice, cmap="Blues", alpha=0.55, origin="lower")
        axes[row, 3].set_title(f"nnU-Net (312k)\nDice: {d_nn:.3f}", fontsize=11, fontweight="bold", fontfamily="sans-serif", pad=8)
        axes[row, 3].axis("off")

        # Col 4: nnU-Net Error overlay (Green=TP, Red=FP, Yellow=FN)
        overlay = np.zeros((*mri_norm.shape, 3), dtype=np.float32)
        for c in range(3):
            overlay[..., c] = mri_norm * 0.75
        tp = (nnunet_slice > 0) & (gt_slice > 0)
        fp = (nnunet_slice > 0) & (gt_slice == 0)
        fn = (nnunet_slice == 0) & (gt_slice > 0)
        overlay[tp] = [0.15, 0.85, 0.25]
        overlay[fp] = [0.95, 0.25, 0.15]
        overlay[fn] = [0.95, 0.80, 0.10]
        axes[row, 4].imshow(overlay, origin="lower")
        axes[row, 4].set_title("nnU-Net Error Map\n(Grn:TP, Red:FP, Ylw:FN)", fontsize=10.5, fontweight="bold", fontfamily="sans-serif", pad=8)
        axes[row, 4].axis("off")

    plt.tight_layout()
    out_file = OUT_DIR / "visual_slice_comparison.png"
    plt.savefig(out_file, dpi=250)
    plt.close()
    print("Saved:", out_file)


if __name__ == "__main__":
    create_all_runs_dice_chart()
    create_model_scale_chart()
    create_test_dice_progression_chart()
    create_visual_comparison_graphic()
