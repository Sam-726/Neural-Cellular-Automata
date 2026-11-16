"""
Build presentation combining NCA and nnU-Net results,
matching the exact design, typography, color scheme, and layout of the demo PPTX.
"""

import os
import shutil
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor
from pptx.oxml import parse_xml

BASE_DIR = Path(r"e:\Self repairing segmentation")
DEMO_PPTX = Path(r"C:\Users\welcome\.gemini\antigravity\brain\4b6308d5-7c80-4bab-8e93-de58d7e22554\.user_uploaded\media_1794825011635_4aae673f.pptx")
OUTPUT_PPTX = BASE_DIR / "Hippocampus_Segmentation_NCA_and_nnUNet.pptx"
ASSETS_DIR = BASE_DIR / "generated_slide_assets"

# Palette definitions matching theme1.xml
COLOR_DK1 = RGBColor(0x1E, 0x25, 0x2B)     # Primary text / dark charcoal
COLOR_DK2 = RGBColor(0x2B, 0x3A, 0x44)     # Dark slate
COLOR_LT1 = RGBColor(0xFF, 0xFF, 0xFF)     # Pure white
COLOR_LT2 = RGBColor(0xEE, 0xF1, 0xF3)     # Card fill / subtle grey
COLOR_ACC1 = RGBColor(0xA8, 0x32, 0x2B)    # Primary accent / burgundy red
COLOR_ACC2 = RGBColor(0x5E, 0x7A, 0x8A)    # Secondary accent / slate blue
COLOR_ACC4 = RGBColor(0x8C, 0x9A, 0xA3)    # Medium slate / muted grey
COLOR_ACC5 = RGBColor(0xC9, 0xD2, 0xD8)    # Light steel blue


def set_card_fill(shape, fill_rgb=COLOR_LT2, line_rgb=None):
    """Sets shape fill and optional border."""
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_rgb
    if line_rgb:
        shape.line.color.rgb = line_rgb
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()


def add_slide_header(slide, title_text):
    """Adds standardized slide header text box."""
    tx_box = slide.shapes.add_textbox(Emu(548640), Emu(365760), Emu(11064240), Emu(822960))
    tf = tx_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Cambria"
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = COLOR_DK1
    return tx_box


def add_slide_number(slide, num_str):
    """Adds bottom-right slide number placeholder."""
    tx_box = slide.shapes.add_textbox(Emu(11247120), Emu(6355080), Emu(457200), Emu(274320))
    tf = tx_box.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    p.text = num_str
    p.font.name = "Calibri"
    p.font.size = Pt(12)
    p.font.color.rgb = COLOR_ACC4
    return tx_box


def add_footer_note(slide, note_text, top=Emu(5600000)):
    """Adds bottom explanation note in standard style."""
    tx_box = slide.shapes.add_textbox(Emu(548640), top, Emu(11064240), Emu(700000))
    tf = tx_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = note_text
    p.font.name = "Calibri"
    p.font.size = Pt(13)
    p.font.color.rgb = COLOR_DK1
    return tx_box


def main():
    print("Loading demo PPTX...")
    prs = Presentation(str(DEMO_PPTX))

    # ──────────────────────────────────────────────────────────────────────────
    # Slide 1: Update Title Slide
    # ──────────────────────────────────────────────────────────────────────────
    print("Updating Slide 1...")
    s1 = prs.slides[0]
    # Update title and subtitle
    title_found = False
    for sh in s1.shapes:
        if sh.has_text_frame:
            txt = sh.text_frame.text.strip()
            if "Neural Cellular Automata" in txt:
                sh.text_frame.text = "Neural Cellular Automata & nnU-Net for Brain MRI Segmentation"
                for p in sh.text_frame.paragraphs:
                    p.font.name = "Cambria"
                    p.font.size = Pt(36)
                    p.font.bold = True
                    p.font.color.rgb = COLOR_LT1
            elif "Effect of data augmentation" in txt:
                sh.text_frame.text = "Data augmentation, capacity scaling, self-repair dynamics, and state-of-the-art benchmarks"
                for p in sh.text_frame.paragraphs:
                    p.font.name = "Calibri"
                    p.font.size = Pt(18)
                    p.font.color.rgb = COLOR_LT1

    # Keep Slide 2, 3, 4, 5 as they are (original slides).
    # Slide 6 in demo is "Takeaways and next steps". We will extract its info and reconstruct it as the final slide (Slide 10)!
    # Wait, in python-pptx, slides can be added to the end of the presentation.
    # Currently prs has 6 slides:
    #   0: Title
    #   1: Model and augmentation
    #   2: Capacity upgrade
    #   3: Results across runs
    #   4: Training behaviour and damage recovery
    #   5: Takeaways and next steps (from demo)

    blank_layout = prs.slide_layouts[0] # layout 0

    # ──────────────────────────────────────────────────────────────────────────
    # Create Slide 6: Introducing nnU-Net: The Standard Benchmark
    # ──────────────────────────────────────────────────────────────────────────
    print("Creating Slide 6: nnU-Net Architecture & Configuration...")
    s6 = prs.slides.add_slide(blank_layout)
    add_slide_header(s6, "nnU-Net: Self-Configuring Medical Segmentation")

    # Left Card: 2D PlainConvUNet Architecture
    card_left = s6.shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(548640), Emu(1371600), Emu(5400000), Emu(4500000))
    set_card_fill(card_left, COLOR_LT2)

    tb_left_title = s6.shapes.add_textbox(Emu(800000), Emu(1550000), Emu(4900000), Emu(400000))
    tf = tb_left_title.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = "2D PlainConvUNet Architecture"
    p.font.name = "Cambria"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_ACC1

    tb_left_body = s6.shapes.add_textbox(Emu(800000), Emu(2050000), Emu(4900000), Emu(3600000))
    tf = tb_left_body.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    points_left = [
        ("Hierarchical U-Net:", " Symmetric encoder-decoder with skip connections"),
        ("4 Down/Up Stages:", " 32 → 64 → 128 → 256 feature channels"),
        ("Conv Kernels:", " 3×3 convolutions with LeakyReLU + InstanceNorm2d"),
        ("Deep Supervision:", " Multi-scale loss integration across decoder levels"),
        ("Trainable Parameters:", " 312,000 weights (32.5× larger than NCA)"),
        ("Medical Gold Standard:", " Proven top-tier benchmark across clinical challenges")
    ]
    for i, (title, desc) in enumerate(points_left):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(12)
        r1 = p.add_run()
        r1.text = title
        r1.font.name = "Calibri"
        r1.font.size = Pt(13)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_DK1

        r2 = p.add_run()
        r2.text = desc
        r2.font.name = "Calibri"
        r2.font.size = Pt(13)
        r2.font.color.rgb = COLOR_DK1

    # Right Card: Hardware & Dataset Configuration
    card_right = s6.shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(6240000), Emu(1371600), Emu(5400000), Emu(4500000))
    set_card_fill(card_right, COLOR_LT2)

    tb_right_title = s6.shapes.add_textbox(Emu(6500000), Emu(1550000), Emu(4900000), Emu(400000))
    tf = tb_right_title.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = "Task04 & Hardware Optimization"
    p.font.name = "Cambria"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_ACC2

    tb_right_body = s6.shapes.add_textbox(Emu(6500000), Emu(2050000), Emu(4900000), Emu(3600000))
    tf = tb_right_body.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    points_right = [
        ("Dataset004 Hippocampus:", " 260 train volumes, 130 held-out test cases"),
        ("Dual-Structure Output:", " Simultaneous Anterior (1) & Posterior (2) heads"),
        ("GTX 1650 (4 GB VRAM) Profile:", " 1.58 GB peak VRAM usage (zero OOM)"),
        ("Optimized Batching:", " 366 slices/batch on 56×40 voxel patch footprint"),
        ("Deterministic IPC Tuning:", " nnUNet_n_proc_DA=0 eliminates Windows multiprocessing lockups"),
        ("Loss Formulation:", " Compound Dice + Robust Cross-Entropy with PolyLR")
    ]
    for i, (title, desc) in enumerate(points_right):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(12)
        r1 = p.add_run()
        r1.text = title
        r1.font.name = "Calibri"
        r1.font.size = Pt(13)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_DK1

        r2 = p.add_run()
        r2.text = desc
        r2.font.name = "Calibri"
        r2.font.size = Pt(13)
        r2.font.color.rgb = COLOR_DK1

    add_slide_number(s6, "6")

    # ──────────────────────────────────────────────────────────────────────────
    # Create Slide 7: Results Across Models: NCA vs. nnU-Net
    # ──────────────────────────────────────────────────────────────────────────
    print("Creating Slide 7: Comparative Quantitative Results...")
    s7 = prs.slides.add_slide(blank_layout)
    add_slide_header(s7, "Results across models: NCA vs. nnU-Net")

    # Insert Left Chart: All runs Dice
    s7.shapes.add_picture(str(ASSETS_DIR / "chart_all_runs_dice.png"), Emu(457200), Emu(1280160), Emu(6400800), Emu(4206240))

    # Insert Right Chart: Model scale
    s7.shapes.add_picture(str(ASSETS_DIR / "chart_model_scale.png"), Emu(7132320), Emu(1280160), Emu(4572000), Emu(4206240))

    # Footer note
    add_footer_note(s7, "nnU-Net sets a new high of 0.789 Dice on Task04 with 312k parameters. NCA achieves 0.717 test Dice with only 9.6k parameters (3% of nnU-Net's size) while offering intrinsic self-repair.")
    add_slide_number(s7, "7")

    # ──────────────────────────────────────────────────────────────────────────
    # Create Slide 8: Visual Comparison & Error Diagnostic
    # ──────────────────────────────────────────────────────────────────────────
    print("Creating Slide 8: Visual Slice Comparison...")
    s8 = prs.slides.add_slide(blank_layout)
    add_slide_header(s8, "Visual comparison: slice predictions and error maps")

    # Insert visual slice comparison picture
    s8.shapes.add_picture(str(ASSETS_DIR / "visual_slice_comparison.png"), Emu(548640), Emu(1300000), Emu(11064240), Emu(4400000))

    # Footer note
    add_footer_note(s8, "nnU-Net delineates sharp, anatomically accurate anterior-posterior boundaries. NCA captures core volume morphology through distributed cellular consensus despite 32.5× fewer weights.", top=Emu(5800000))
    add_slide_number(s8, "8")

    # ──────────────────────────────────────────────────────────────────────────
    # Create Slide 9: Paradigm Comparison & Self-Repair Trade-Off
    # ──────────────────────────────────────────────────────────────────────────
    print("Creating Slide 9: Self-Repair Resilience vs Feedforward Precision...")
    s9 = prs.slides.add_slide(blank_layout)
    add_slide_header(s9, "Self-repair resilience vs. feedforward precision")

    # Left Card: NCA Self-Repair
    c_nca = s9.shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(548640), Emu(1371600), Emu(5400000), Emu(4750000))
    set_card_fill(c_nca, COLOR_LT2)

    tb_nca_title = s9.shapes.add_textbox(Emu(800000), Emu(1550000), Emu(4900000), Emu(400000))
    tf = tb_nca_title.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = "Neural Cellular Automata (NCA)"
    p.font.name = "Cambria"
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = COLOR_ACC1

    tb_nca_body = s9.shapes.add_textbox(Emu(800000), Emu(2050000), Emu(4900000), Emu(3800000))
    tf = tb_nca_body.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    points_nca = [
        ("Dynamical Attractor:", " Recurrent fixed-point convergence across 32 steps"),
        ("Intrinsic Self-Repair:", " Cells re-grow lost structures from local boundaries"),
        ("10% State Damage:", " 99.3% – 100.5% recovery (damage completely healed)"),
        ("30% State Damage:", " 79.1% – 89.7% recovery"),
        ("50% State Damage:", " 74.5% – 86.7% recovery even after wiping half the grid"),
        ("Parameter Scale:", " Ultra-compact 9,600 weights (~60 KB checkpoint)"),
        ("Core Strength:", " Fault-tolerant, self-healing, bio-inspired robustness")
    ]
    for i, (title, desc) in enumerate(points_nca):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(10)
        r1 = p.add_run()
        r1.text = title
        r1.font.name = "Calibri"
        r1.font.size = Pt(13)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_DK1

        r2 = p.add_run()
        r2.text = desc
        r2.font.name = "Calibri"
        r2.font.size = Pt(13)
        r2.font.color.rgb = COLOR_DK1

    # Right Card: nnU-Net Feedforward
    c_un = s9.shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(6240000), Emu(1371600), Emu(5400000), Emu(4750000))
    set_card_fill(c_un, COLOR_LT2)

    tb_un_title = s9.shapes.add_textbox(Emu(6500000), Emu(1550000), Emu(4900000), Emu(400000))
    tf = tb_un_title.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = "nnU-Net (2D PlainConvUNet)"
    p.font.name = "Cambria"
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = COLOR_ACC2

    tb_un_body = s9.shapes.add_textbox(Emu(6500000), Emu(2050000), Emu(4900000), Emu(3800000))
    tf = tb_un_body.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    points_un = [
        ("Static Feedforward:", " Direct single forward pass through hierarchical layers"),
        ("Benchmark Accuracy:", " 0.789 mean Dice across 52 held-out validation cases"),
        ("Subregion Specialization:", " Anterior: 0.786 | Posterior: 0.792"),
        ("Zero Self-Repair:", " No recurrent feedback loop or attractor state"),
        ("Vulnerability to Perturbation:", " Intermediate feature corruption cascades forward"),
        ("Parameter Scale:", " Standard 312,000 weights (~15.5 MB checkpoint)"),
        ("Core Strength:", " Maximum boundary overlap and clinical precision")
    ]
    for i, (title, desc) in enumerate(points_un):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(10)
        r1 = p.add_run()
        r1.text = title
        r1.font.name = "Calibri"
        r1.font.size = Pt(13)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_DK1

        r2 = p.add_run()
        r2.text = desc
        r2.font.name = "Calibri"
        r2.font.size = Pt(13)
        r2.font.color.rgb = COLOR_DK1

    add_slide_number(s9, "9")

    # ──────────────────────────────────────────────────────────────────────────
    # Slide 10: Updated Takeaways and Next Steps (Modify existing Slide 5 or reconstruct)
    # ──────────────────────────────────────────────────────────────────────────
    print("Updating Slide 10: Takeaways and Next Steps...")
    # In prs, slide index 5 was the demo Slide 6. Let's move or update it to be Slide 10!
    # Let's inspect slide 5 shapes in prs:
    s_take = prs.slides[5]
    for sh in s_take.shapes:
        if sh.name == "c_take":
            # Replace picture with the new chart that includes nnU-Net!
            # Delete old shape and add new
            left, top, w, h = sh.left, sh.top, sh.width, sh.height
            sp = sh._element
            sp.getparent().remove(sp)
            s_take.shapes.add_picture(str(ASSETS_DIR / "chart_progression_with_nnunet.png"), left, top, w, h)
        elif sh.has_text_frame:
            txt = sh.text_frame.text
            if "+0.16" in txt:
                sh.text_frame.text = "+0.23 test / holdout Dice   0.560 → 0.789 across models"
                for p in sh.text_frame.paragraphs:
                    p.font.name = "Cambria"
                    p.font.size = Pt(18)
                    p.font.bold = True
                    p.font.color.rgb = COLOR_DK1
            elif "Extend to a 3D NCA" in txt:
                # Update next steps
                sh.text_frame.text = (
                    "Combine nnU-Net encoder with NCA recurrent attractor heads\n"
                    "Extend both models to 3D volumetric MRI segmentation\n"
                    "Fault injection benchmark: quantify U-Net latent breakdown vs NCA healing\n"
                    "Complete full 5-fold cross-validation & ensembling on nnU-Net\n"
                    "Clinical boundary ablation on small subfield structures"
                )
                for p in sh.text_frame.paragraphs:
                    p.font.name = "Calibri"
                    p.font.size = Pt(13)
                    p.font.color.rgb = COLOR_DK1
            elif txt.strip() == "6":
                sh.text_frame.text = "10"

    # Now, let's rearrange slide order so that s_take is at the end (Slide 10)!
    # In pptx, prs.slides is a SlideCollection. We can reorder slide elements in prs._element.spTree / slideIdList!
    # Let's check slide IDs:
    sldIdLst = prs._element.spTree if hasattr(prs._element, 'spTree') else prs._element.xpath('//p:sldIdLst')[0]
    # Move the 6th slide element (index 5) to the end of sldIdLst
    sldId_take = sldIdLst[5]
    sldIdLst.remove(sldId_take)
    sldIdLst.append(sldId_take)

    prs.save(str(OUTPUT_PPTX))
    print(f"\n✅ Presentation saved successfully to:\n   {OUTPUT_PPTX}")


if __name__ == "__main__":
    main()
