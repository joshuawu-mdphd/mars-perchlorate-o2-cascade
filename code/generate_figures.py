"""
Publication-Grade Vector Figure Generator for:
"The Cryo-Concentrated Perchlorate-to-Oxygen Cascade on Mars"

Generates 5 vector PDF figures (embedded directly into the final manuscript PDF)
plus 300-DPI PNG renderings via pypdfium2 for visual verification and web/journal use.

Palette: Colorblind-safe scientific palette inspired by Nature / Okabe-Ito.
"""

import json
import math
import os
import numpy as np
import pandas as pd
import pypdfium2 as pdfium
from reportlab.lib.colors import Color, HexColor, white, black
from reportlab.pdfgen import canvas

DATA_DIR = "/Users/joshuawu1998/.gemini/antigravity/scratch/mars-perchlorate-o2/data"
FIG_DIR = "/Users/joshuawu1998/.gemini/antigravity/scratch/mars-perchlorate-o2/figures"
os.makedirs(FIG_DIR, exist_ok=True)

# Scientific Colorblind-Safe Palette
C_NAVY   = HexColor("#1B365D")
C_BLUE   = HexColor("#0072B2")
C_TEAL   = HexColor("#009E73")
C_CYAN   = HexColor("#46ACC8")
C_ORANGE = HexColor("#E69F00")
C_VERM   = HexColor("#D55E00")
C_RED    = HexColor("#B22222")
C_PURPLE = HexColor("#7A4988")
C_SLATE  = HexColor("#4A5568")
C_GRAY   = HexColor("#A0AEC0")
C_LGRAY  = HexColor("#EDF2F7")
C_BG     = HexColor("#FAFBFC")
C_MARS   = HexColor("#C05621")
C_MARS_L = HexColor("#FEEBC8")
C_TEAL_L = HexColor("#E6FFFA")
C_BLUE_L = HexColor("#EBF8FF")
C_RED_L  = HexColor("#FFF5F5")
C_PURP_L = HexColor("#FAF5FF")


def render_pdf_to_png(pdf_path: str, png_path: str, scale: float = 3.0):
    pdf = pdfium.PdfDocument(pdf_path)
    page = pdf[0]
    bitmap = page.render(scale=scale)
    pil_image = bitmap.to_pil()
    pil_image.save(png_path, dpi=(int(72 * scale), int(72 * scale)))
    pdf.close()


def draw_rounded_box(c, x, y, w, h, r=6, fill=white, stroke=C_NAVY, lw=1.0, dash=None):
    c.saveState()
    c.setFillColor(fill)
    c.setStrokeColor(stroke)
    c.setLineWidth(lw)
    if dash:
        c.setDash(*dash)
    c.roundRect(x, y, w, h, r, stroke=1, fill=1)
    c.restoreState()


def draw_arrow(c, x1, y1, x2, y2, color=C_NAVY, lw=1.4, head=5.5, dash=None):
    c.saveState()
    c.setStrokeColor(color)
    c.setFillColor(color)
    c.setLineWidth(lw)
    if dash:
        c.setDash(*dash)
    c.line(x1, y1, x2, y2)
    c.setDash()
    ang = math.atan2(y2 - y1, x2 - x1)
    p = c.beginPath()
    p.moveTo(x2, y2)
    p.lineTo(x2 - head * math.cos(ang - 0.42), y2 - head * math.sin(ang - 0.42))
    p.lineTo(x2 - head * math.cos(ang + 0.42), y2 - head * math.sin(ang + 0.42))
    p.close()
    c.drawPath(p, stroke=0, fill=1)
    c.restoreState()


def draw_polyline_arrow(c, pts, color=C_NAVY, lw=1.4, head=5.5, dash=None):
    c.saveState()
    c.setStrokeColor(color)
    c.setFillColor(color)
    c.setLineWidth(lw)
    if dash:
        c.setDash(*dash)
    for i in range(len(pts) - 1):
        c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
    c.setDash()
    x1, y1 = pts[-2]
    x2, y2 = pts[-1]
    ang = math.atan2(y2 - y1, x2 - x1)
    p = c.beginPath()
    p.moveTo(x2, y2)
    p.lineTo(x2 - head * math.cos(ang - 0.42), y2 - head * math.sin(ang - 0.42))
    p.lineTo(x2 - head * math.cos(ang + 0.42), y2 - head * math.sin(ang + 0.42))
    p.close()
    c.drawPath(p, stroke=0, fill=1)
    c.restoreState()


def draw_panel_frame(c, x, y, w, h, title="", xlabel="", ylabel="", ylabel2="", panel_label=""):
    c.saveState()
    # Background
    c.setFillColor(white)
    c.setStrokeColor(C_SLATE)
    c.setLineWidth(0.9)
    c.rect(x, y, w, h, stroke=1, fill=1)
    # Panel letter & title
    if panel_label:
        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(C_NAVY)
        c.drawString(x - 2, y + h + 12, panel_label)
        c.setFont("Helvetica-Bold", 9.5)
        c.setFillColor(black)
        c.drawString(x + 16, y + h + 12, title)
    elif title:
        c.setFont("Helvetica-Bold", 9.5)
        c.setFillColor(black)
        c.drawCentredString(x + w / 2, y + h + 10, title)
    if xlabel:
        c.setFont("Helvetica-Bold", 8.5)
        c.setFillColor(C_SLATE)
        c.drawCentredString(x + w / 2, y - 28, xlabel)
    if ylabel:
        c.saveState()
        c.translate(x - 36, y + h / 2)
        c.rotate(90)
        c.setFont("Helvetica-Bold", 8.5)
        c.setFillColor(C_SLATE)
        c.drawCentredString(0, 0, ylabel)
        c.restoreState()
    if ylabel2:
        c.saveState()
        c.translate(x + w + 38, y + h / 2)
        c.rotate(-90)
        c.setFont("Helvetica-Bold", 8.5)
        c.setFillColor(C_VERM)
        c.drawCentredString(0, 0, ylabel2)
        c.restoreState()
    c.restoreState()


def draw_xticks(c, x, y, w, h, vals, labels, xmin, xmax, log=False, grid=True):
    c.saveState()
    for v, lbl in zip(vals, labels):
        if log:
            frac = (math.log10(v) - math.log10(xmin)) / (math.log10(xmax) - math.log10(xmin))
        else:
            frac = (v - xmin) / (xmax - xmin)
        px = x + frac * w
        if grid:
            c.setStrokeColor(C_LGRAY)
            c.setLineWidth(0.5)
            c.line(px, y, px, y + h)
        c.setStrokeColor(C_SLATE)
        c.setLineWidth(0.8)
        c.line(px, y, px, y - 3.5)
        c.setFont("Helvetica", 7.8)
        c.setFillColor(C_SLATE)
        c.drawCentredString(px, y - 13, lbl)
    c.restoreState()


def draw_yticks(c, x, y, w, h, vals, labels, ymin, ymax, log=False, grid=True, right=False, color=C_SLATE):
    c.saveState()
    for v, lbl in zip(vals, labels):
        if log:
            frac = (math.log10(v) - math.log10(ymin)) / (math.log10(ymax) - math.log10(ymin))
        else:
            frac = (v - ymin) / (ymax - ymin)
        py = y + frac * h
        if grid and not right:
            c.setStrokeColor(C_LGRAY)
            c.setLineWidth(0.5)
            c.line(x, py, x + w, py)
        c.setStrokeColor(color)
        c.setLineWidth(0.8)
        if not right:
            c.line(x, py, x - 3.5, py)
            c.setFont("Helvetica", 7.8)
            c.setFillColor(color)
            c.drawRightString(x - 6, py - 2.8, lbl)
        else:
            c.line(x + w, py, x + w + 3.5, py)
            c.setFont("Helvetica", 7.8)
            c.setFillColor(color)
            c.drawString(x + w + 6, py - 2.8, lbl)
    c.restoreState()


def draw_curve(c, xs, ys, x, y, w, h, xmin, xmax, ymin, ymax, color, lw=1.6, dash=None, logx=False, logy=False):
    c.saveState()
    c.setStrokeColor(color)
    c.setLineWidth(lw)
    if dash:
        c.setDash(*dash)
    p = c.beginPath()
    started = False
    for xv, yv in zip(xs, ys):
        if logx and xv <= 0:
            continue
        if logy and yv <= 0:
            continue
        fx = (math.log10(xv) - math.log10(xmin)) / (math.log10(xmax) - math.log10(xmin)) if logx else (xv - xmin) / (xmax - xmin)
        fy = (math.log10(yv) - math.log10(ymin)) / (math.log10(ymax) - math.log10(ymin)) if logy else (yv - ymin) / (ymax - ymin)
        px = x + fx * w
        py = y + fy * h
        if not started:
            p.moveTo(px, py)
            started = True
        else:
            p.lineTo(px, py)
    c.drawPath(p, stroke=1, fill=0)
    c.restoreState()


# =============================================================================
# FIGURE 1: PROCESS ARCHITECTURE & MASS-ENERGY CASCADE SCHEMATIC
# =============================================================================
def build_fig1():
    W, H = 680, 390
    pdf_path = os.path.join(FIG_DIR, "fig1_cascade_schematic.pdf")
    c = canvas.Canvas(pdf_path, pagesize=(W, H))
    c.setFillColor(white)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    # Top Banner
    c.setFont("Helvetica-Bold", 11)
    c.setFillColor(C_NAVY)
    c.drawString(16, H - 22, "Process Flow & Thermodynamic Architecture: Direct Roasting (P1) vs. Cryo-Concentrated Cascades (P2, P3a, P3b)")
    c.setFont("Helvetica", 8)
    c.setFillColor(C_SLATE)
    c.drawString(16, H - 34, "Basis: 1.0 kg breathable O2 produced from baseline Martian regolith (0.6 wt% ClO4-, 3:2 Ca(ClO4)2 : Mg(ClO4)2, T_Mars = 215 K)")

    # --- TOP LANE: P1 DIRECT ROASTING (THERMAL DILUTION TRAP) ---
    draw_rounded_box(c, 16, 286, W - 32, 62, r=6, fill=C_RED_L, stroke=C_RED, lw=1.0, dash=(4, 2))
    c.setFont("Helvetica-Bold", 8.5)
    c.setFillColor(C_RED)
    c.drawString(24, 335, "CONVENTIONAL ROUTE (P1): Direct Bulk Regolith Roasting — The 'Thermal Dilution Trap'")

    # P1 boxes
    draw_rounded_box(c, 26, 294, 128, 34, r=4, fill=white, stroke=C_MARS, lw=0.9)
    c.setFont("Helvetica-Bold", 7.8); c.setFillColor(black)
    c.drawCentredString(90, 316, "Raw Martian Regolith")
    c.setFont("Helvetica", 7.2); c.setFillColor(C_SLATE)
    c.drawCentredString(90, 304, "282 kg/kg O2 (215 K)")

    draw_arrow(c, 154, 311, 186, 311, color=C_MARS, lw=1.3)

    draw_rounded_box(c, 186, 294, 186, 34, r=4, fill=white, stroke=C_RED, lw=1.0)
    c.setFont("Helvetica-Bold", 7.8); c.setFillColor(C_RED)
    c.drawCentredString(279, 316, "450 C Rotary Kiln + 65% Recup.")
    c.setFont("Helvetica", 7.2); c.setFillColor(C_SLATE)
    c.drawCentredString(279, 304, "50.9 MJ_e/kg O2 (heats 99% inert basalt)")

    draw_arrow(c, 372, 311, 404, 311, color=C_RED, lw=1.3)

    draw_rounded_box(c, 404, 294, 250, 34, r=4, fill=white, stroke=C_RED, lw=0.9)
    c.setFont("Helvetica-Bold", 7.8); c.setFillColor(C_RED)
    c.drawCentredString(529, 316, "1.0 kg O2 + 102 g Cl2/HCl Off-Gas")
    c.setFont("Helvetica", 7.2); c.setFillColor(C_SLATE)
    c.drawCentredString(529, 304, "Heavy CaO scrubber consumables; dehydrated dead soil")

    # --- MAIN LANE: CRYO-CONCENTRATED PERCHLORATE CASCADE (P2, P3a, P3b) ---
    draw_rounded_box(c, 16, 14, W - 32, 260, r=6, fill=C_BG, stroke=C_NAVY, lw=1.1)
    c.setFont("Helvetica-Bold", 8.8)
    c.setFillColor(C_NAVY)
    c.drawString(24, 259, "NOVEL ARCHITECTURE: Mars-Native Cryo-Concentrated Perchlorate-to-Oxygen Cascade (P2 / P3a / P3b)")

    # Feedstock Box
    draw_rounded_box(c, 26, 150, 102, 58, r=5, fill=C_MARS_L, stroke=C_MARS, lw=1.0)
    c.setFont("Helvetica-Bold", 8); c.setFillColor(C_MARS)
    c.drawCentredString(77, 193, "Surface Regolith")
    c.setFont("Helvetica", 7.2); c.setFillColor(black)
    c.drawCentredString(77, 180, "270-278 kg/kg O2")
    c.drawCentredString(77, 169, "0.6 wt% ClO4-")
    c.drawCentredString(77, 158, "T = 215 K")

    draw_arrow(c, 128, 179, 152, 179, color=C_MARS, lw=1.4)

    # STAGE 1: Counter-Current Wash
    draw_rounded_box(c, 152, 134, 126, 90, r=5, fill=C_BLUE_L, stroke=C_BLUE, lw=1.1)
    c.setFont("Helvetica-Bold", 8); c.setFillColor(C_BLUE)
    c.drawCentredString(215, 211, "STAGE 1: Leaching")
    c.setFont("Helvetica-Bold", 7.4); c.setFillColor(black)
    c.drawCentredString(215, 198, "Counter-Current Wash")
    c.setFont("Helvetica", 7.1); c.setFillColor(C_SLATE)
    c.drawCentredString(215, 185, "L/S = 0.40 kg/kg (276 K)")
    c.drawCentredString(215, 174, "96% ClO4- dissolved")
    c.drawCentredString(215, 163, "99% basalt stays cold")
    c.drawCentredString(215, 152, "Centrifuge dewatering")
    c.setFont("Helvetica-Bold", 7.0); c.setFillColor(C_BLUE)
    c.drawCentredString(215, 140, "Yields 1.7 wt% brine")

    # Agricultural Soil Output downward from Stage 1
    draw_arrow(c, 215, 134, 215, 86, color=C_TEAL, lw=1.5)
    c.setFont("Helvetica-Bold", 7.0); c.setFillColor(C_TEAL)
    c.drawString(220, 108, "270 kg/kg O2")
    c.drawString(220, 98, "washed soil")

    draw_rounded_box(c, 126, 26, 178, 58, r=5, fill=C_TEAL_L, stroke=C_TEAL, lw=1.1)
    c.setFont("Helvetica-Bold", 8); c.setFillColor(C_TEAL)
    c.drawCentredString(215, 70, "CO-PRODUCT: Arable Martian Soil")
    c.setFont("Helvetica", 7.2); c.setFillColor(black)
    c.drawCentredString(215, 57, "<10 ppm residual ClO4- (polished)")
    c.drawCentredString(215, 45, "0.60 m2 greenhouse bed per kg O2")
    c.setFont("Helvetica-Bold", 7.1); c.setFillColor(C_TEAL)
    c.drawCentredString(215, 33, "Soil-to-Sky: 0.3m bed -> 5.9m O2 air")

    # Arrow Stage 1 -> Stage 2
    draw_arrow(c, 278, 179, 312, 179, color=C_BLUE, lw=1.5)
    c.setFont("Helvetica", 6.8); c.setFillColor(C_BLUE)
    c.drawCentredString(295, 192, "107 kg")
    c.drawCentredString(295, 184, "dilute")

    # STAGE 2: Mars-Ambient EFC
    draw_rounded_box(c, 312, 130, 144, 98, r=5, fill=HexColor("#E0F2FE"), stroke=C_NAVY, lw=1.2)
    c.setFont("Helvetica-Bold", 8); c.setFillColor(C_NAVY)
    c.drawCentredString(384, 215, "STAGE 2: Mars-Native EFC")
    c.setFont("Helvetica-Bold", 7.4); c.setFillColor(black)
    c.drawCentredString(384, 203, "Eutectic Freeze Concentration")
    c.setFont("Helvetica", 7.1); c.setFillColor(C_SLATE)
    c.drawCentredString(384, 190, "Mars cold sink (T_sky ~ 200 K)")
    c.drawCentredString(384, 179, "97.4% H2O frozen (ice floats)")
    c.drawCentredString(384, 168, "MgSO4*11H2O sinks @ 269 K")
    c.drawCentredString(384, 157, "T_f,avg = 270.6 K (COP = 6.2)")
    c.setFont("Helvetica-Bold", 7.2); c.setFillColor(C_NAVY)
    c.drawCentredString(384, 143, "43x less energy than evap.")
    c.setFont("Helvetica", 6.9); c.setFillColor(C_BLUE)
    c.drawCentredString(384, 134, "Concentrates 1.7 -> 40 wt%")

    # Closed Water Recycle Loop from Stage 2 back to Stage 1
    draw_polyline_arrow(c, [(384, 228), (384, 246), (215, 246), (215, 224)], color=C_CYAN, lw=1.5)
    c.setFont("Helvetica-Bold", 7.1); c.setFillColor(C_BLUE)
    c.drawCentredString(300, 249, "Closed-Loop Pure Ice Melt Recycle (102.5 kg H2O/kg O2)")

    # FSP Waste Heat / Cold Sink Input Box below Stage 2
    draw_rounded_box(c, 318, 28, 132, 62, r=5, fill=HexColor("#FFFBEB"), stroke=C_ORANGE, lw=1.0, dash=(3, 2))
    c.setFont("Helvetica-Bold", 7.6); c.setFillColor(C_VERM)
    c.drawCentredString(384, 77, "Planetary Thermal Coupling")
    c.setFont("Helvetica", 7.0); c.setFillColor(black)
    c.drawCentredString(384, 65, "Cold Sink: Mars sky (200 K)")
    c.drawCentredString(384, 54, "Heat Source: FSP waste heat")
    c.drawCentredString(384, 43, "(or closed-loop HP on Solar)")
    c.drawCentredString(384, 33, "Eliminates latent heat waste")
    draw_arrow(c, 384, 90, 384, 130, color=C_ORANGE, lw=1.3, dash=(3, 2))

    # Branching from Stage 2 -> Stage 3A (P2) and Stage 3B (P3a/P3b)
    draw_polyline_arrow(c, [(456, 202), (474, 202), (474, 214), (492, 214)], color=C_NAVY, lw=1.4)
    draw_polyline_arrow(c, [(456, 154), (474, 154), (474, 108), (492, 108)], color=C_PURPLE, lw=1.4)

    c.setFont("Helvetica-Bold", 6.5); c.setFillColor(C_NAVY)
    c.drawCentredString(474, 224, "4.5 kg")
    c.setFont("Helvetica", 6.4)
    c.drawCentredString(474, 216, "40 wt%")

    c.setFont("Helvetica-Bold", 6.0); c.setFillColor(C_PURPLE)
    c.drawCentredString(483, 128, "22%")
    c.setFont("Helvetica", 6.0)
    c.drawCentredString(483, 120, "brine")

    # STAGE 3A: P2 EFC-Thermolysis
    draw_rounded_box(c, 492, 158, 162, 92, r=5, fill=white, stroke=C_TEAL, lw=1.3)
    c.setFont("Helvetica-Bold", 8.0); c.setFillColor(C_TEAL)
    c.drawCentredString(573, 237, "STAGE 3A (P2): EFC-Thermolysis")
    c.setFont("Helvetica", 7.1); c.setFillColor(black)
    c.drawCentredString(573, 224, "MVR dry 2.7 kg H2O + Ca-stabilize")
    c.drawCentredString(573, 213, "Ca(ClO4)2 -> CaCl2 + 4 O2 (470 C)")
    c.setFont("Helvetica-Bold", 7.1); c.setFillColor(C_TEAL)
    c.drawCentredString(573, 201, "Exothermic: dH = -0.50 MJ/kg O2")
    c.setFont("Helvetica", 7.0); c.setFillColor(C_SLATE)
    c.drawCentredString(573, 189, "Standalone: 14.4 MJ_e/kg (4.0 kWh)")
    c.drawCentredString(573, 178, "Ag-Dual-Use: 7.3 MJ_e/kg (2.0 kWh)")
    c.setFont("Helvetica-Bold", 7.0); c.setFillColor(C_NAVY)
    c.drawCentredString(573, 165, "Lowest ESM (-30% to -60% vs MOXIE)")

    # STAGE 3B: P3a / P3b Bio-Electrochemical
    draw_rounded_box(c, 492, 34, 162, 110, r=5, fill=C_PURP_L, stroke=C_PURPLE, lw=1.3)
    c.setFont("Helvetica-Bold", 8.0); c.setFillColor(C_PURPLE)
    c.drawCentredString(573, 131, "STAGE 3B (P3a/P3b): Aqueous Bio-EC")
    c.setFont("Helvetica", 7.1); c.setFillColor(black)
    c.drawCentredString(573, 118, "ZERO evaporation | Ambient 295 K")
    c.drawCentredString(573, 107, "ClO4- + 4H+ + 4e- -> ClO2- + 2H2O")
    c.drawCentredString(573, 96, "Cld enzyme: ClO2- -> Cl- + O2")
    c.setFont("Helvetica-Bold", 7.1); c.setFillColor(C_PURPLE)
    c.drawCentredString(573, 84, "E_cell = -0.07 V | 2 O2 per 4 e-")
    c.setFont("Helvetica", 7.0); c.setFillColor(C_SLATE)
    c.drawCentredString(573, 72, "P3a (H2-Bio): 14.8-23.9 MJ_e/kg")
    c.drawCentredString(573, 61, "P3b (Direct Mo/PcrAB): 10.0-17.7 MJ_e")
    c.setFont("Helvetica-Bold", 7.0); c.setFillColor(C_TEAL)
    c.drawCentredString(573, 47, "ZERO Cl2 / HCl Gas Evolution")
    c.drawCentredString(573, 38, "Medical-grade breathing O2 safety")

    c.showPage()
    c.save()
    render_pdf_to_png(pdf_path, os.path.join(FIG_DIR, "fig1_cascade_schematic.png"))
    print("Built Figure 1")


# =============================================================================
# FIGURE 2: EFC THERMODYNAMIC CURVE & ENERGY BREAKDOWN BY ARCHITECTURE
# =============================================================================
def build_fig2():
    W, H = 680, 310
    pdf_path = os.path.join(FIG_DIR, "fig2_thermodynamics_efc.pdf")
    c = canvas.Canvas(pdf_path, pagesize=(W, H))
    c.setFillColor(white)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    df_efc = pd.read_csv(os.path.join(DATA_DIR, "efc_curve.csv"))
    with open(os.path.join(DATA_DIR, "mc_summary.json")) as f:
        mc_json = json.load(f)

    # --- PANEL A: EFC Phase Curve & Concentration Energy ---
    ax, ay, aw, ah = 54, 48, 252, 222
    draw_panel_frame(
        c, ax, ay, aw, ah,
        title="Eutectic Freeze Concentration Physics",
        xlabel="Target Brine Salt Concentration (wt%)",
        ylabel="Total Concentration Work (MJ_e / kg O2)",
        ylabel2="Liquidus Freezing Temp. T_f (K)",
        panel_label="a"
    )
    xmin, xmax = 2.0, 45.0
    ymin, ymax = 0.0, 55.0
    y2min, y2max = 195.0, 280.0

    # Shaded Mars ambient cold sink band (200-220 K) mapped to right axis
    c.saveState()
    y_m1 = ay + ((200.0 - y2min) / (y2max - y2min)) * ah
    y_m2 = ay + ((220.0 - y2min) / (y2max - y2min)) * ah
    c.setFillColor(HexColor("#EDF7FF"))
    c.rect(ax, y_m1, aw, y_m2 - y_m1, stroke=0, fill=1)
    c.setFont("Helvetica-Oblique", 6.9)
    c.setFillColor(C_BLUE)
    c.drawString(ax + 34, y_m2 - 10, "Mars Ambient Cold Sink (200-220 K)")
    c.restoreState()

    draw_xticks(c, ax, ay, aw, ah, [5, 10, 20, 30, 40], ["5", "10", "20", "30", "40"], xmin, xmax)
    draw_yticks(c, ax, ay, aw, ah, [0, 10, 20, 30, 40, 50], ["0", "10", "20", "30", "40", "50"], ymin, ymax, color=C_NAVY)
    draw_yticks(c, ax, ay, aw, ah, [200, 220, 240, 260, 280], ["200", "220", "240", "260", "280"], y2min, y2max, right=True, color=C_VERM, grid=False)

    # Plot MVR-only residual energy, HP EFC work, Total EFC+MVR (left axis)
    xs = df_efc["w_target_pct"].values
    draw_curve(c, xs, df_efc["e_mvr_rem_MJ"].values, ax, ay, aw, ah, xmin, xmax, ymin, ymax, C_CYAN, lw=1.3, dash=(3, 2))
    draw_curve(c, xs, (df_efc["W_hp_MJ"] + df_efc["W_aux_MJ"]).values, ax, ay, aw, ah, xmin, xmax, ymin, ymax, C_TEAL, lw=1.3, dash=(2, 2))
    draw_curve(c, xs, df_efc["e_total_conc_MJ"].values, ax, ay, aw, ah, xmin, xmax, ymin, ymax, C_NAVY, lw=2.2)

    # Plot Freezing Temp T_f_min and T_f_avg (right axis)
    draw_curve(c, xs, df_efc["T_f_min_K"].values, ax, ay, aw, ah, xmin, xmax, y2min, y2max, C_VERM, lw=1.8)
    draw_curve(c, xs, df_efc["T_f_avg_K"].values, ax, ay, aw, ah, xmin, xmax, y2min, y2max, C_ORANGE, lw=1.3, dash=(4, 2))
    # Overlay experimental liquidus anchor points (Pestova 2005; Toner 2014; R^2=0.9999, RMSE=0.22 K)
    exp_w_pts = [5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 44.0]
    exp_T_pts = [271.70, 269.40, 266.00, 261.20, 254.80, 246.40, 235.80, 222.50, 210.10]
    c.saveState()
    c.setFillColor(white); c.setStrokeColor(C_VERM); c.setLineWidth(1.0)
    for ew, et in zip(exp_w_pts, exp_T_pts):
        px = ax + ((ew - xmin) / (xmax - xmin)) * aw
        py = ay + ((et - y2min) / (y2max - y2min)) * ah
        c.circle(px, py, 2.3, stroke=1, fill=1)
    c.setFont("Helvetica-Oblique", 6.5); c.setFillColor(C_VERM)
    c.drawRightString(ax + aw - 5, ay + ah - 82, "Exp. fit: R^2=0.9999")
    c.drawRightString(ax + aw - 5, ay + ah - 91, "RMSE = 0.22 K")
    c.restoreState()

    # Highlight Optimal Operating Point (w = 40 wt%) with crisp callout box above curve
    idx_40 = int(np.argmin(np.abs(xs - 40.0)))
    x40 = ax + ((xs[idx_40] - xmin) / (xmax - xmin)) * aw
    y40 = ay + ((df_efc["e_total_conc_MJ"].values[idx_40] - ymin) / (ymax - ymin)) * ah
    c.setFillColor(C_NAVY); c.setStrokeColor(white); c.setLineWidth(1.0)
    c.circle(x40, y40, 4.0, stroke=1, fill=1)
    bx_c, by_c = ax + 34, ay + 82
    draw_rounded_box(c, bx_c, by_c, 152, 28, r=3, fill=Color(1, 1, 1, 0.94), stroke=C_NAVY, lw=0.7)
    draw_arrow(c, bx_c + 148, by_c, x40 - 3, y40 + 4, color=C_NAVY, lw=0.9, head=4)
    c.setFont("Helvetica-Bold", 7.0); c.setFillColor(C_NAVY)
    c.drawString(bx_c + 5, by_c + 16, "Optimal: 6.8 MJ_e/kg (97.4% H2O frozen)")
    c.setFont("Helvetica", 6.7); c.setFillColor(C_SLATE)
    c.drawString(bx_c + 5, by_c + 5, "vs. 237.5 MJ_th naive evap (43x savings)")

    # Legend inside Panel A (top center-right)
    lx, ly = ax + 72, ay + ah - 12
    items = [
        ("Total EFC+MVR (left)", C_NAVY, 2.0, None),
        ("MVR residual evap (left)", C_CYAN, 1.3, (3, 2)),
        ("EFC Heat Pump (left)", C_TEAL, 1.3, (2, 2)),
        ("Liquidus T_f,min (right)", C_VERM, 1.8, None),
        ("Mass-avg T_f,avg (right)", C_ORANGE, 1.3, (4, 2)),
    ]
    draw_rounded_box(c, lx - 4, ly - 58, 126, 64, r=3, fill=Color(1, 1, 1, 0.92), stroke=C_GRAY, lw=0.6)
    for idx, (lbl, col, lw, dsh) in enumerate(items):
        yy = ly - 7 - idx * 11.2
        c.saveState()
        c.setStrokeColor(col); c.setLineWidth(lw)
        if dsh: c.setDash(*dsh)
        c.line(lx, yy + 2.5, lx + 16, yy + 2.5)
        c.restoreState()
        c.setFont("Helvetica", 6.8); c.setFillColor(black)
        c.drawString(lx + 20, yy, lbl)

    # --- PANEL B: Specific Electrical Energy Comparison (Horizontal Stacked Bars) ---
    bx, by, bw, bh = 442, 48, 224, 222
    draw_panel_frame(
        c, bx, by, bw, bh,
        title="Specific Electrical Energy Breakdown",
        xlabel="Total Electrical Energy (MJ_e / kg O2)",
        panel_label="b"
    )
    bxmin, bxmax = 0.0, 120.0
    draw_xticks(c, bx, by, bw, bh, [0, 20, 40, 60, 80, 100, 120], ["0", "20", "40", "60", "80", "100", "120"], bxmin, bxmax)

    # Pull exact breakdowns for 100 CM FSP Standalone (S4) and AgDualUse (S5)
    bd_s4 = mc_json["breakdowns"]["S4_Colony_100CM_5yr_FSP_Standalone"]
    bd_s5 = mc_json["breakdowns"]["S5_Colony_100CM_5yr_FSP_AgDualUse"]

    bars = [
        ("B1a: MOXIE (Cons.)", [("Core Electrolysis/Kiln", bd_s4["B1a"]["SOXE + Compression"], C_GRAY)]),
        ("P1: Direct Roasting", [
            ("Excav. & Slurry", bd_s4["P1"]["Excavation"], C_MARS),
            ("Core Electrolysis/Kiln", bd_s4["P1"]["Kiln Sensible + Moisture"], C_RED),
            ("Aux / Polishing", bd_s4["P1"]["Gas Scrubbing & Filtration"], C_SLATE),
        ]),
        ("B1b: MOXIE (Opt.)", [("Core Electrolysis/Kiln", bd_s4["B1b"]["SOXE + Compression"], C_SLATE)]),
        ("B2: Ice + PEM", [
            ("Excav. & Slurry", bd_s4["B2"]["Ice Mining & Melting"] + bd_s4["B2"]["Water Purification"], C_CYAN),
            ("Core Electrolysis/Kiln", bd_s4["B2"]["PEM Electrolysis"], C_BLUE),
        ]),
        ("P3a: EFC-H2-Bio (St.)", [
            ("Excav. & Slurry", bd_s4["P3a"]["Excavation & Slurry"] + bd_s4["P3a"]["Regolith Warming (net)"], C_MARS),
            ("EFC / Moisture Rec.", bd_s4["P3a"]["EFC Freeze-Melt"] + bd_s4["P3a"]["Soil Moisture Recovery"], C_CYAN),
            ("Core Electrolysis/Kiln", bd_s4["P3a"]["Half-PEM + PcrAB/Cld"], C_PURPLE),
        ]),
        ("P3b: EFC-BioEC (St.)", [
            ("Excav. & Slurry", bd_s4["P3b"]["Excavation & Slurry"] + bd_s4["P3b"]["Regolith Warming (net)"], C_MARS),
            ("EFC / Moisture Rec.", bd_s4["P3b"]["EFC Freeze-Melt"] + bd_s4["P3b"]["Soil Moisture Recovery"], C_CYAN),
            ("Core Electrolysis/Kiln", bd_s4["P3b"]["Direct Bio-EC + Cld"], C_PURPLE),
        ]),
        ("P2: EFC-Therm (St.)", [
            ("Excav. & Slurry", bd_s4["P2"]["Excavation & Slurry"] + bd_s4["P2"]["Regolith Warming (net)"], C_MARS),
            ("EFC / Moisture Rec.", bd_s4["P2"]["EFC Freeze-Melt"] + bd_s4["P2"]["Soil Moisture Recovery"], C_CYAN),
            ("Core Electrolysis/Kiln", bd_s4["P2"]["Brine MVR + Thermolysis"], C_TEAL),
        ]),
        ("P3b: EFC-BioEC (Ag)", [
            ("Excav. & Slurry", bd_s5["P3b"]["Excavation & Slurry"] + bd_s5["P3b"]["Regolith Warming (net)"], C_MARS),
            ("EFC / Moisture Rec.", bd_s5["P3b"]["EFC Freeze-Melt"] + bd_s5["P3b"]["Soil Moisture Recovery"], C_CYAN),
            ("Core Electrolysis/Kiln", bd_s5["P3b"]["Direct Bio-EC + Cld"], C_PURPLE),
        ]),
        ("P2: EFC-Therm (Ag)", [
            ("Excav. & Slurry", bd_s5["P2"]["Excavation & Slurry"] + bd_s5["P2"]["Regolith Warming (net)"], C_MARS),
            ("EFC / Moisture Rec.", bd_s5["P2"]["EFC Freeze-Melt"] + bd_s5["P2"]["Soil Moisture Recovery"], C_CYAN),
            ("Core Electrolysis/Kiln", bd_s5["P2"]["Brine MVR + Thermolysis"], C_TEAL),
        ]),
    ]

    # Reference vertical dashed line for Water Electrolysis Thermodynamic Floor (17.9 MJ/kg)
    x_floor = bx + (17.87 / bxmax) * bw
    c.saveState()
    c.setStrokeColor(C_ORANGE); c.setLineWidth(1.0); c.setDash(3, 2)
    c.line(x_floor, by, x_floor, by + bh)
    c.setFont("Helvetica-Bold", 6.6); c.setFillColor(C_VERM)
    c.drawString(x_floor + 3, by + 4, "H2O/CO2 dH floor (17.9 MJ/kg)")
    c.restoreState()

    n_bars = len(bars)
    row_h = (bh - 22) / n_bars
    bar_h = row_h * 0.62
    for idx, (lbl, segs) in enumerate(bars):
        cy = by + bh - 12 - (idx + 0.5) * row_h
        c.setFont("Helvetica-Bold" if ("P2:" in lbl or "P3b:" in lbl) else "Helvetica", 7.4)
        c.setFillColor(C_NAVY if ("P2:" in lbl or "P3b:" in lbl) else C_SLATE)
        c.drawRightString(bx - 5, cy - 2.5, lbl)
        x_curr = bx
        tot = 0.0
        for _, val, col in segs:
            seg_w = (val / bxmax) * bw
            c.setFillColor(col)
            c.rect(x_curr, cy - bar_h / 2, seg_w, bar_h, stroke=0, fill=1)
            x_curr += seg_w
            tot += val
        c.setFont("Helvetica-Bold", 7.0); c.setFillColor(black)
        c.drawString(x_curr + 3, cy - 2.4, f"{tot:.1f}")

    # Compact legend at bottom-right of Panel B
    leg_b = [
        ("Excav./Mining", C_MARS), ("EFC/Water", C_CYAN),
        ("Thermolysis", C_TEAL), ("Bio-EC/Bio", C_PURPLE), ("SOXE/PEM/Kiln", C_BLUE)
    ]
    lx2, ly2 = bx + 84, by + 26
    draw_rounded_box(c, lx2 - 4, ly2 - 2, 134, 62, r=3, fill=Color(1, 1, 1, 0.92), stroke=C_GRAY, lw=0.6)
    for i, (t, col) in enumerate(leg_b):
        yy = ly2 + 48 - i * 11
        c.setFillColor(col)
        c.rect(lx2, yy, 8, 6.5, stroke=0, fill=1)
        c.setFont("Helvetica", 6.8); c.setFillColor(black)
        c.drawString(lx2 + 12, yy + 0.5, t)

    c.showPage()
    c.save()
    render_pdf_to_png(pdf_path, os.path.join(FIG_DIR, "fig2_thermodynamics_efc.png"))
    print("Built Figure 2")


# =============================================================================
# FIGURE 3: ESM SCALING WITH CREW SIZE & 100-CREW COMPONENT DECOMPOSITION
# =============================================================================
def build_fig3():
    W, H = 680, 315
    pdf_path = os.path.join(FIG_DIR, "fig3_esm_scaling_breakdown.pdf")
    c = canvas.Canvas(pdf_path, pagesize=(W, H))
    c.setFillColor(white)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    df_sc = pd.read_csv(os.path.join(DATA_DIR, "crew_scaling.csv"))
    df_sum = pd.read_csv(os.path.join(DATA_DIR, "scenario_summary.csv"))

    # --- PANEL A: ESM per Crewmember vs Settlement Scale (Log-X, Linear-Y) ---
    ax, ay, aw, ah = 56, 48, 275, 224
    draw_panel_frame(
        c, ax, ay, aw, ah,
        title="ESM Scaling & Crossover Thresholds (FSP, 5-yr)",
        xlabel="Settlement Crew Size (Crewmembers, log scale)",
        ylabel="Equivalent System Mass per Crewmember (kg / CM)",
        panel_label="a"
    )
    xmin, xmax = 4.0, 500.0
    ymin, ymax = 0.0, 420.0
    draw_xticks(c, ax, ay, aw, ah, [4, 10, 20, 50, 100, 200, 500], ["4", "10", "20", "50", "100", "200", "500"], xmin, xmax, log=True)
    draw_yticks(c, ax, ay, aw, ah, [0, 100, 200, 300, 400], ["0", "100", "200", "300", "400"], ymin, ymax)

    df_st = df_sc[df_sc["mode"] == "Standalone"]
    df_ag = df_sc[df_sc["mode"] == "AgDualUse"]
    crews = df_st["crew"].values

    curves = [
        ("B1b: MOXIE (Opt.)", df_st["esm_cm_B1b"].values, C_SLATE, 2.0, None),
        ("B2: Ice + PEM", df_st["esm_cm_B2"].values, C_BLUE, 1.8, (5, 2)),
        ("P1: Direct Roasting", np.minimum(df_st["esm_cm_P1"].values, 419), C_RED, 1.4, (2, 2)),
        ("P2: EFC-Therm (Stand.)", df_st["esm_cm_P2"].values, C_TEAL, 2.2, None),
        ("P2: EFC-Therm (Ag-Dual)", df_ag["esm_cm_P2"].values, C_TEAL, 1.8, (4, 2)),
        ("P3b: EFC-BioEC (Stand.)", df_st["esm_cm_P3b"].values, C_PURPLE, 1.8, None),
        ("P3b: EFC-BioEC (Ag-Dual)", df_ag["esm_cm_P3b"].values, C_PURPLE, 1.5, (4, 2)),
    ]
    for lbl, ys, col, lw, dsh in curves:
        draw_curve(c, crews, ys, ax, ay, aw, ah, xmin, xmax, ymin, ymax, col, lw=lw, dash=dsh, logx=True)

    # Mark exact crossover N* = 15.9 (P2 Stand. beats MOXIE) and N* = 36.8 (P3b Stand. beats MOXIE)
    for n_star, col, txt, ypill in [(15.9, C_TEAL, "N*=15.9 (P2<MOXIE)", ay + 12), (36.8, C_PURPLE, "N*=36.8 (P3b<MOXIE)", ay + 4)]:
        fx = (math.log10(n_star) - math.log10(xmin)) / (math.log10(xmax) - math.log10(xmin))
        px = ax + fx * aw
        y_val = float(np.interp(n_star, crews, df_st["esm_cm_B1b"].values))
        py = ay + (y_val / ymax) * ah
        c.saveState()
        c.setStrokeColor(col); c.setLineWidth(0.9); c.setDash(2, 2)
        c.line(px, ay, px, py)
        c.setFillColor(col); c.setStrokeColor(white); c.setLineWidth(0.9)
        c.circle(px, py, 3.6, stroke=1, fill=1)
        # Clean white pill background for readability
        c.setFillColor(Color(1, 1, 1, 0.90)); c.setStrokeColor(col); c.setLineWidth(0.5); c.setDash()
        tx = px + 3 if n_star > 20 else px - 74
        c.roundRect(tx, ypill, 72, 11, 2, stroke=1, fill=1)
        c.setFont("Helvetica-Bold", 6.4); c.setFillColor(col)
        c.drawCentredString(tx + 36, ypill + 3, txt)
        c.restoreState()

    # Legend top-right of Panel A
    lx, ly = ax + 144, ay + ah - 8
    draw_rounded_box(c, lx - 4, ly - 80, 128, 84, r=3, fill=Color(1, 1, 1, 0.94), stroke=C_GRAY, lw=0.6)
    for i, (lbl, _, col, lw, dsh) in enumerate(curves):
        yy = ly - 7 - i * 11.2
        c.saveState()
        c.setStrokeColor(col); c.setLineWidth(lw)
        if dsh: c.setDash(*dsh)
        c.line(lx, yy + 2.5, lx + 16, yy + 2.5)
        c.restoreState()
        c.setFont("Helvetica", 6.8); c.setFillColor(black)
        c.drawString(lx + 20, yy, lbl)

    # --- PANEL B: 100-Crew, 5-Yr ESM Component Breakdown (Stacked Vertical Bars) ---
    bx, by, bw, bh = 388, 48, 276, 224
    draw_panel_frame(
        c, bx, by, bw, bh,
        title="100-Crew, 5-Year ESM Decomposition (FSP)",
        xlabel="Oxygen Production Architecture",
        ylabel="Total Equivalent System Mass (metric tons)",
        panel_label="b"
    )
    bymin, bymax = 0.0, 42.0
    draw_yticks(c, bx, by, bw, bh, [0, 10, 20, 30, 40], ["0", "10", "20", "30", "40"], bymin, bymax)

    s4 = df_sum[df_sum["scenario"] == "S4_Colony_100CM_5yr_FSP_Standalone"].set_index("arch_id")
    s5 = df_sum[df_sum["scenario"] == "S5_Colony_100CM_5yr_FSP_AgDualUse"].set_index("arch_id")

    bar_specs = [
        ("P1\nRoast", s4.loc["P1"]),
        ("B1a\nMOX-C", s4.loc["B1a"]),
        ("B1b\nMOX-O", s4.loc["B1b"]),
        ("B2\nIce+PEM", s4.loc["B2"]),
        ("P3b\nBio-St", s4.loc["P3b"]),
        ("P2\nTh-St", s4.loc["P2"]),
        ("P3a\nH2B-Ag", s5.loc["P3a"]),
        ("P3b\nBio-Ag", s5.loc["P3b"]),
        ("P2\nTh-Ag", s5.loc["P2"]),
    ]
    comps = [
        ("Hardware Mass", "esm_hw", C_NAVY),
        ("Consumables & Spares", "esm_cons", C_RED),
        ("Power (P * P_eq)", "esm_power", C_ORANGE),
        ("Thermal + Volume", "esm_cool_vol", C_CYAN),
    ]
    n_b = len(bar_specs)
    slot = bw / n_b
    bar_w = slot * 0.62
    for i, (lbl, row) in enumerate(bar_specs):
        cx = bx + (i + 0.5) * slot
        y_curr = by
        vals = [
            row["esm_hw"] / 1e3,
            row["esm_cons"] / 1e3,
            row["esm_power"] / 1e3,
            (row["esm_cool"] + row["esm_vol"]) / 1e3,
        ]
        for v, (_, _, col) in zip(vals, comps):
            sh = (v / bymax) * bh
            c.setFillColor(col)
            c.rect(cx - bar_w / 2, y_curr, bar_w, sh, stroke=0, fill=1)
            y_curr += sh
        tot_t = row["esm_total_kg"] / 1e3
        c.setFont("Helvetica-Bold", 6.8); c.setFillColor(black)
        c.drawCentredString(cx, y_curr + 3, f"{tot_t:.1f}t")
        # 2-line x tick label
        parts = lbl.split("\n")
        c.setFont("Helvetica-Bold" if ("P2" in lbl or "P3" in lbl) else "Helvetica", 6.8)
        c.setFillColor(C_NAVY if ("P2" in lbl or "P3" in lbl) else C_SLATE)
        c.drawCentredString(cx, by - 10, parts[0])
        c.drawCentredString(cx, by - 18, parts[1])

    # Horizontal dashed reference line at B1b (12.96 t)
    y_ref = by + (12.964 / bymax) * bh
    c.saveState()
    c.setStrokeColor(C_SLATE); c.setLineWidth(0.9); c.setDash(3, 2)
    c.line(bx, y_ref, bx + bw, y_ref)
    c.setFont("Helvetica-Oblique", 6.6); c.setFillColor(C_SLATE)
    c.drawRightString(bx + bw - 3, y_ref + 3, "Optimized MOXIE baseline (13.0 t)")
    c.restoreState()

    # Legend top-right of Panel B
    lx2, ly2 = bx + 150, by + bh - 8
    draw_rounded_box(c, lx2 - 4, ly2 - 48, 122, 52, r=3, fill=Color(1, 1, 1, 0.94), stroke=C_GRAY, lw=0.6)
    for i, (name, _, col) in enumerate(comps):
        yy = ly2 - 9 - i * 11
        c.setFillColor(col)
        c.rect(lx2, yy, 8, 6.5, stroke=0, fill=1)
        c.setFont("Helvetica", 6.9); c.setFillColor(black)
        c.drawString(lx2 + 12, yy + 0.5, name)

    c.showPage()
    c.save()
    render_pdf_to_png(pdf_path, os.path.join(FIG_DIR, "fig3_esm_scaling_breakdown.png"))
    print("Built Figure 3")


# =============================================================================
# FIGURE 4: 2D ARCHITECTURAL PHASE DIAGRAM & SOIL-TO-SKY GREENHOUSE THEOREM
# =============================================================================
def build_fig4():
    W, H = 680, 315
    pdf_path = os.path.join(FIG_DIR, "fig4_phase_diagram_soil2sky.pdf")
    c = canvas.Canvas(pdf_path, pagesize=(W, H))
    c.setFillColor(white)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    df_ph = pd.read_csv(os.path.join(DATA_DIR, "phase_diagram_grid.csv"))
    sub = df_ph[(df_ph["ag_mode"] == False) & (df_ph["power"] == "FSP")]
    crews = np.sort(sub["crew"].unique())
    ws = np.sort(sub["w_clo4_pct"].unique())
    nc, nw = len(crews), len(ws)

    # --- PANEL A: 2D Winner & ESM Savings Phase Diagram (Standalone FSP) ---
    ax, ay, aw, ah = 54, 48, 278, 224
    xmin, xmax = float(crews[0]), float(crews[-1])
    ymin, ymax = float(ws[0]), float(ws[-1])

    # Color map by winner + savings intensity
    pivot_win = sub.pivot(index="w_clo4_pct", columns="crew", values="win_all").values
    pivot_rat = sub.pivot(index="w_clo4_pct", columns="crew", values="ratio_P2_B1b").values

    cell_w = aw / (nc - 1)
    cell_h = ah / (nw - 1)
    for j in range(nw - 1):
        for i in range(nc - 1):
            win = pivot_win[j, i]
            rat = pivot_rat[j, i]
            if win == "B1b":
                col = HexColor("#CBD5E0")
            elif win == "B2":
                col = HexColor("#90CDF4")
            elif win == "P2":
                if rat < 0.65:
                    col = HexColor("#047857")
                elif rat < 0.80:
                    col = HexColor("#10B981")
                else:
                    col = HexColor("#6EE7B7")
            else:
                col = HexColor("#A78BFA")
            c.setFillColor(col)
            px = ax + (i / (nc - 1)) * aw
            py = ay + (j / (nw - 1)) * ah
            c.rect(px, py, cell_w + 0.4, cell_h + 0.4, stroke=0, fill=1)

    # Frame on top of cells
    c.saveState()
    c.setStrokeColor(C_SLATE); c.setLineWidth(0.9)
    c.rect(ax, ay, aw, ah, stroke=1, fill=0)
    c.setFont("Helvetica-Bold", 11); c.setFillColor(C_NAVY)
    c.drawString(ax - 2, ay + ah + 12, "a")
    c.setFont("Helvetica-Bold", 9.5); c.setFillColor(black)
    c.drawString(ax + 14, ay + ah + 12, "Architectural Dominance Map (Standalone FSP)")
    c.setFont("Helvetica-Bold", 8.5); c.setFillColor(C_SLATE)
    c.drawCentredString(ax + aw / 2, ay - 28, "Settlement Crew Size (Crewmembers, log scale)")
    c.saveState(); c.translate(ax - 36, ay + ah / 2); c.rotate(90)
    c.drawCentredString(0, 0, "Regolith Perchlorate Grade w(ClO4-) (wt%)")
    c.restoreState()
    c.restoreState()

    draw_xticks(c, ax, ay, aw, ah, [4, 10, 20, 50, 100, 200, 500], ["4", "10", "20", "50", "100", "200", "500"], xmin, xmax, log=True, grid=False)
    draw_yticks(c, ax, ay, aw, ah, [0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4], ["0.2", "0.4", "0.6", "0.8", "1.0", "1.2", "1.4"], ymin, ymax, grid=False)

    # Overlay Mars observed perchlorate site bands (Phoenix 0.4-0.6%, Curiosity 0.5-1.05%)
    for wval, lbl, col in [(0.50, "Phoenix WCL (0.4-0.6 wt%)", C_NAVY), (0.85, "Curiosity SAM / Gale (0.5-1.05 wt%)", white)]:
        py = ay + ((wval - ymin) / (ymax - ymin)) * ah
        c.saveState()
        c.setStrokeColor(col); c.setLineWidth(0.9); c.setDash(4, 2)
        c.line(ax, py, ax + aw, py)
        c.setFont("Helvetica-Bold", 7.0); c.setFillColor(col)
        c.drawRightString(ax + aw - 5, py + 3, lbl)
        c.restoreState()

    # Region labels
    c.setFont("Helvetica-Bold", 8.2); c.setFillColor(C_NAVY)
    c.drawString(ax + 8, ay + 150, "MOXIE")
    c.drawString(ax + 8, ay + 140, "(B1b)")
    c.drawString(ax + 178, ay + 10, "Ice + PEM (B2)")
    c.setFont("Helvetica-Bold", 8.6); c.setFillColor(white)
    c.drawString(ax + 118, ay + 172, "EFC-Thermolysis (P2)")
    c.setFont("Helvetica", 7.4); c.setFillColor(white)
    c.drawString(ax + 118, ay + 160, ">35% ESM savings vs MOXIE")

    # Small key below title / inside top-left
    key_items = [
        ("MOXIE (B1b)", HexColor("#CBD5E0")),
        ("Ice+PEM (B2)", HexColor("#90CDF4")),
        ("P2 (0-20% sav)", HexColor("#6EE7B7")),
        ("P2 (20-35% sav)", HexColor("#10B981")),
        ("P2 (>35% sav)", HexColor("#047857")),
    ]
    kx, ky = ax + 5, ay + ah - 15
    draw_rounded_box(c, kx - 2, ky - 46, 86, 59, r=3, fill=Color(1, 1, 1, 0.92), stroke=C_SLATE, lw=0.6)
    for i, (t, col) in enumerate(key_items):
        yy = ky + 2 - i * 11
        c.setFillColor(col); c.rect(kx + 2, yy, 7, 7, stroke=0, fill=1)
        c.setFont("Helvetica", 6.5); c.setFillColor(black)
        c.drawString(kx + 12, yy + 1, t)

    # --- PANEL B: Soil-to-Sky Self-Pressurizing Greenhouse Scaling Law ---
    bx, by, bw, bh = 388, 48, 276, 224
    draw_panel_frame(
        c, bx, by, bw, bh,
        title="Self-Pressurizing Greenhouse ('Soil-to-Sky') Law",
        xlabel="Regolith Perchlorate Grade w(ClO4-) (wt%)",
        ylabel="Overhead Breathable 0.21-atm O2 Column Height (m)",
        panel_label="b"
    )
    bxmin, bxmax = 0.2, 1.2
    bymin, bymax = 0.0, 20.0

    # Shaded Mars observed band (0.4 to 1.05 wt%)
    c.saveState()
    x_m1 = bx + ((0.40 - bxmin) / (bxmax - bxmin)) * bw
    x_m2 = bx + ((1.05 - bxmin) / (bxmax - bxmin)) * bw
    c.setFillColor(HexColor("#FEF3C7"))
    c.rect(x_m1, by, x_m2 - x_m1, bh, stroke=0, fill=1)
    c.setFont("Helvetica-Oblique", 7.0); c.setFillColor(C_MARS)
    c.drawCentredString((x_m1 + x_m2) / 2, by + bh - 12, "Measured Mars Range (0.4-1.05 wt%)")
    c.restoreState()

    # Horizontal shaded typical Martian greenhouse dome height (4-8 m)
    c.saveState()
    y_g1 = by + (4.0 / bymax) * bh
    y_g2 = by + (8.0 / bymax) * bh
    c.setFillColor(Color(0.0, 0.62, 0.45, 0.14))
    c.rect(bx, y_g1, bw, y_g2 - y_g1, stroke=0, fill=1)
    c.setFont("Helvetica-Oblique", 6.6); c.setFillColor(C_TEAL)
    c.drawString(bx + 4, y_g2 - 9, "Dome H (4-8 m)")
    c.restoreState()

    draw_xticks(c, bx, by, bw, bh, [0.2, 0.4, 0.6, 0.8, 1.0, 1.2], ["0.2", "0.4", "0.6", "0.8", "1.0", "1.2"], bxmin, bxmax)
    draw_yticks(c, bx, by, bw, bh, [0, 4, 8, 12, 16, 20], ["0", "4", "8", "12", "16", "20"], bymin, bymax)

    # h_air(w, d) = rho_reg * d * w * (2*M_O2/M_ClO4) * eta / rho_O2
    # At d=0.30, w=0.01 (1 wt%), h_air = 9.85 m -> slope = 9.85 * (d / 0.30) m per wt%
    w_arr = np.linspace(0.2, 1.2, 100)
    depths = [
        (0.50, "d = 0.50 m (deep root/sub-bed)", C_NAVY, 1.9, (4, 2)),
        (0.30, "d = 0.30 m (baseline crop bed)", C_TEAL, 2.3, None),
        (0.20, "d = 0.20 m (shallow leafy bed)", C_BLUE, 1.6, (2, 2)),
    ]
    for d, lbl, col, lw, dsh in depths:
        hs = w_arr * 9.85 * (d / 0.30)
        draw_curve(c, w_arr, hs, bx, by, bw, bh, bxmin, bxmax, bymin, bymax, col, lw=lw, dash=dsh)

    # Highlight baseline point (0.6 wt%, d=0.30m -> h=5.91 m, 82.5 kg O2 per 50m2 farm = 99 CM-days)
    x06 = bx + ((0.60 - bxmin) / (bxmax - bxmin)) * bw
    y06 = by + (5.91 / bymax) * bh
    c.setFillColor(C_TEAL); c.setStrokeColor(white); c.setLineWidth(1.1)
    c.circle(x06, y06, 4.2, stroke=1, fill=1)
    draw_rounded_box(c, x06 + 18, by + 8, 134, 42, r=4, fill=white, stroke=C_TEAL, lw=0.9)
    draw_arrow(c, x06 + 18, by + 44, x06 + 3.5, y06 - 3.5, color=C_TEAL, lw=1.0, head=4)
    c.setFont("Helvetica-Bold", 7.1); c.setFillColor(C_NAVY)
    c.drawString(x06 + 23, by + 39, "Phoenix Baseline (0.6 wt%, 0.3m)")
    c.setFont("Helvetica", 6.8); c.setFillColor(black)
    c.drawString(x06 + 23, by + 27, "Overhead O2 height: 5.91 m")
    c.drawString(x06 + 23, by + 16, "50 m2 farm -> 82.5 kg O2 (99 CM-d)")

    # Legend top-left of Panel B
    lx2, ly2 = bx + 6, by + bh - 24
    draw_rounded_box(c, lx2 - 2, ly2 - 36, 136, 42, r=3, fill=Color(1, 1, 1, 0.93), stroke=C_GRAY, lw=0.6)
    for i, (_, lbl, col, lw, dsh) in enumerate(depths):
        yy = ly2 - 6 - i * 11.5
        c.saveState()
        c.setStrokeColor(col); c.setLineWidth(lw)
        if dsh: c.setDash(*dsh)
        c.line(lx2 + 2, yy + 2.5, lx2 + 18, yy + 2.5)
        c.restoreState()
        c.setFont("Helvetica", 6.7); c.setFillColor(black)
        c.drawString(lx2 + 22, yy, lbl)

    c.showPage()
    c.save()
    render_pdf_to_png(pdf_path, os.path.join(FIG_DIR, "fig4_phase_diagram_soil2sky.png"))
    print("Built Figure 4")


# =============================================================================
# FIGURE 5: 10,000-TRIAL MONTE CARLO ROBUSTNESS & SPEARMAN TORNADO SENSITIVITY
# =============================================================================
def build_fig5():
    W, H = 680, 315
    pdf_path = os.path.join(FIG_DIR, "fig5_montecarlo_sensitivity.pdf")
    c = canvas.Canvas(pdf_path, pagesize=(W, H))
    c.setFillColor(white)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    npz = np.load(os.path.join(DATA_DIR, "mc_results.npz"))
    with open(os.path.join(DATA_DIR, "mc_summary.json")) as f:
        mc_json = json.load(f)

    # --- PANEL A: Monte Carlo ESM Uncertainty Distributions (100 CM, 5-yr) ---
    ax, ay, aw, ah = 104, 48, 240, 224
    draw_panel_frame(
        c, ax, ay, aw, ah,
        title="Monte Carlo ESM Uncertainty (N=10,000, 100 CM)",
        xlabel="Total 5-Year Equivalent System Mass (metric tons)",
        panel_label="a"
    )
    xmin, xmax = 0.0, 58.0
    draw_xticks(c, ax, ay, aw, ah, [0, 10, 20, 30, 40, 50], ["0", "10", "20", "30", "40", "50"], xmin, xmax)

    st_s = mc_json["mc_stats"]["Standalone"]
    ag_s = mc_json["mc_stats"]["AgDualUse"]
    mc_rows = [
        ("P1: Roasting", npz["st_P1"] / 1e3, C_RED, f"{100*st_s['P1']['prob_beat_B1b']:.0f}%"),
        ("B1a: MOXIE-C", npz["st_B1a"] / 1e3, C_GRAY, f"{100*st_s['B1a']['prob_beat_B1b']:.0f}%"),
        ("B1b: MOXIE-O", npz["st_B1b"] / 1e3, C_SLATE, "Ref"),
        ("B2: Ice+PEM", npz["st_B2"] / 1e3, C_BLUE, f"{100*st_s['B2']['prob_beat_B1b']:.0f}%"),
        ("P3a: H2Bio (St)", npz["st_P3a"] / 1e3, C_PURPLE, f"{100*st_s['P3a']['prob_beat_B1b']:.0f}%"),
        ("P3b: BioEC (St)", npz["st_P3b"] / 1e3, C_PURPLE, f"{100*st_s['P3b']['prob_beat_B1b']:.0f}%"),
        ("P2: Therm (St)", npz["st_P2"] / 1e3, C_TEAL, f"{100*st_s['P2']['prob_beat_B1b']:.0f}%"),
        ("P3a: H2Bio (Ag)", npz["ag_P3a"] / 1e3, C_PURPLE, f"{100*ag_s['P3a']['prob_beat_B1b']:.0f}%"),
        ("P3b: BioEC (Ag)", npz["ag_P3b"] / 1e3, C_PURPLE, f"{100*ag_s['P3b']['prob_beat_B1b']:.0f}%"),
        ("P2: Therm (Ag)", npz["ag_P2"] / 1e3, C_TEAL, f"{100*ag_s['P2']['prob_beat_B1b']:.0f}%"),
    ]

    # Reference vertical line at MOXIE-O median (15.93 t)
    med_b1b = float(np.median(npz["st_B1b"] / 1e3))
    x_med = ax + (med_b1b / xmax) * aw
    c.saveState()
    c.setStrokeColor(C_SLATE); c.setLineWidth(1.0); c.setDash(3, 2)
    c.line(x_med, ay, x_med, ay + ah)
    c.restoreState()

    n_r = len(mc_rows)
    row_h = (ah - 14) / n_r
    c.setFont("Helvetica-Bold", 6.7); c.setFillColor(C_NAVY)
    c.drawRightString(ax + aw - 2, ay + ah - 9, "P(<MOX-O)")

    for i, (lbl, arr, col, ptxt) in enumerate(mc_rows):
        cy = ay + ah - 18 - i * row_h
        p05, p25, p50, p75, p95 = np.percentile(arr, [5, 25, 50, 75, 95])
        x05 = ax + (min(p05, xmax) / xmax) * aw
        x25 = ax + (min(p25, xmax) / xmax) * aw
        x50 = ax + (min(p50, xmax) / xmax) * aw
        x75 = ax + (min(p75, xmax) / xmax) * aw
        x95 = ax + (min(p95, xmax) / xmax) * aw

        c.setFont("Helvetica-Bold" if ("P2:" in lbl or "P3b:" in lbl) else "Helvetica", 7.3)
        c.setFillColor(C_NAVY if ("P2:" in lbl or "P3b:" in lbl) else C_SLATE)
        c.drawRightString(ax - 5, cy - 2.5, lbl)

        # 5-95% whisker line
        c.saveState()
        c.setStrokeColor(col); c.setLineWidth(1.3)
        c.line(x05, cy, x95, cy)
        c.line(x05, cy - 3.2, x05, cy + 3.2)
        c.line(x95, cy - 3.2, x95, cy + 3.2)
        # 25-75% IQR box
        c.setFillColor(col)
        c.rect(x25, cy - 4.2, max(1.5, x75 - x25), 8.4, stroke=0, fill=1)
        # Median marker
        c.setFillColor(white); c.setStrokeColor(black); c.setLineWidth(0.7)
        c.circle(x50, cy, 2.7, stroke=1, fill=1)
        c.restoreState()

        # Win probability badge on right
        c.setFont("Helvetica-Bold", 6.8)
        c.setFillColor(C_TEAL if ptxt in ("93%", "94%", "100%") else (C_PURPLE if ptxt in ("74%", "77%") else C_SLATE))
        c.drawRightString(ax + aw - 3, cy - 2.3, ptxt)

    # --- PANEL B: Spearman Sensitivity Tornado (ESM_P2 / ESM_B1b, Standalone) ---
    bx, by, bw, bh = 468, 48, 198, 224
    draw_panel_frame(
        c, bx, by, bw, bh,
        title="Global Sensitivity (Spearman rho)",
        xlabel="Spearman Correlation with ESM(P2) / ESM(MOXIE)",
        panel_label="b"
    )
    bxmin, bxmax = -0.80, 0.50
    draw_xticks(c, bx, by, bw, bh, [-0.6, -0.4, -0.2, 0.0, 0.2, 0.4], ["-0.6", "-0.4", "-0.2", "0.0", "+0.2", "+0.4"], bxmin, bxmax)

    # Zero line
    x0 = bx + ((0.0 - bxmin) / (bxmax - bxmin)) * bw
    c.saveState()
    c.setStrokeColor(C_SLATE); c.setLineWidth(1.0)
    c.line(x0, by, x0, by + bh)
    c.restoreState()

    nice_names = {
        "w_clo4": "Perchlorate grade w(ClO4-)",
        "e_moxie_opt_kWh": "MOXIE specific energy",
        "mvr_evap_MJ_kg_w": "MVR drying energy",
        "w_res_soil": "Residual soil moisture",
        "ls_ratio": "Wash ratio (L/S)",
        "P_eq": "Power mass penalty (P_eq)",
        "e_excav_MJ_kg": "Excavation energy",
        "T_mars_reg": "Incoming regolith temp.",
        "eta_reg_rec": "Slurry heat recovery",
        "eta_hp_II": "EFC heat-pump efficiency",
    }
    sens_dict = mc_json["sensitivity_spearman"]["P2_vs_B1b_Standalone"]
    ranked = sorted(
        [(nice_names[k], sens_dict[k]) for k in nice_names if k in sens_dict],
        key=lambda x: -abs(x[1])
    )

    n_s = len(ranked)
    srow = (bh - 16) / n_s
    sbar = srow * 0.58
    for i, (name, rho) in enumerate(ranked):
        cy = by + bh - 12 - (i + 0.5) * srow
        c.setFont("Helvetica", 7.2); c.setFillColor(C_SLATE)
        c.drawRightString(bx - 5, cy - 2.4, name)
        x_end = bx + ((rho - bxmin) / (bxmax - bxmin)) * bw
        col = C_TEAL if rho < 0 else C_VERM
        c.setFillColor(col)
        if rho < 0:
            c.rect(x_end, cy - sbar / 2, x0 - x_end, sbar, stroke=0, fill=1)
            c.setFont("Helvetica-Bold", 6.8); c.setFillColor(C_NAVY)
            c.drawRightString(x_end - 3, cy - 2.3, f"{rho:+.2f}")
        else:
            c.rect(x0, cy - sbar / 2, x_end - x0, sbar, stroke=0, fill=1)
            c.setFont("Helvetica-Bold", 6.8); c.setFillColor(C_VERM)
            c.drawString(x_end + 3, cy - 2.3, f"{rho:+.2f}")

    # Directional annotations at bottom of Panel B
    c.setFont("Helvetica-Bold", 6.7)
    c.setFillColor(C_TEAL); c.drawString(bx + 4, by + 5, "<-- Favors P2")
    c.setFillColor(C_VERM); c.drawRightString(bx + bw - 4, by + 5, "Favors MOXIE -->")

    c.showPage()
    c.save()
    render_pdf_to_png(pdf_path, os.path.join(FIG_DIR, "fig5_montecarlo_sensitivity.png"))
    print("Built Figure 5")


def build_graphical_abstract():
    """Elsevier Acta Astronautica Graphical Abstract (landscape ~2.45:1, 300-DPI PNG + vector PDF)."""
    W, H = 680, 275
    pdf_path = os.path.join(FIG_DIR, "graphical_abstract.pdf")
    c = canvas.Canvas(pdf_path, pagesize=(W, H))
    c.setFillColor(white)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    # Top Navy Banner
    c.setFillColor(C_NAVY)
    c.rect(0, H - 36, W, 36, stroke=0, fill=1)
    c.setFont("Helvetica-Bold", 11.5); c.setFillColor(white)
    c.drawCentredString(W / 2, H - 17, "The Mars-Native Cryo-Concentrated Perchlorate-to-Oxygen Cascade")
    c.setFont("Helvetica", 8.2); c.setFillColor(HexColor("#CBD5E1"))
    c.drawCentredString(W / 2, H - 29, "Turning Toxic Martian Regolith Perchlorates (0.6 wt%) into Low-ESM Breathable O2 + Self-Pressurizing Greenhouses")

    # 4 Visual Cards left -> right
    # Card 1: Feedstock
    draw_rounded_box(c, 16, 48, 134, 174, r=7, fill=C_MARS_L, stroke=C_MARS, lw=1.3)
    c.setFont("Helvetica-Bold", 9.0); c.setFillColor(C_MARS)
    c.drawCentredString(83, 204, "1. Martian Regolith")
    c.setFont("Helvetica-Bold", 8.0); c.setFillColor(black)
    c.drawCentredString(83, 186, "Globally Ubiquitous")
    c.setFont("Helvetica", 7.6); c.setFillColor(C_SLATE)
    c.drawCentredString(83, 171, "0.4-1.05 wt% ClO4-")
    c.drawCentredString(83, 159, "1.3 wt% soluble SO4^2-")
    c.drawCentredString(83, 147, "Equatorial & Polar")
    draw_rounded_box(c, 26, 98, 114, 38, r=4, fill=white, stroke=C_MARS, lw=0.8)
    c.setFont("Helvetica-Bold", 7.6); c.setFillColor(C_RED)
    c.drawCentredString(83, 124, "Exothermic O2 Store:")
    c.setFont("Helvetica", 7.4); c.setFillColor(black)
    c.drawCentredString(83, 112, "ClO4- -> Cl- + 2 O2")
    c.drawCentredString(83, 102, "dG = -1.92 MJ/kg O2")
    c.setFont("Helvetica-Bold", 7.3); c.setFillColor(C_MARS)
    c.drawCentredString(83, 76, "2-Stage Cold Wash (276 K)")
    c.setFont("Helvetica", 7.1); c.setFillColor(C_SLATE)
    c.drawCentredString(83, 64, "99% basalt stays cold;")
    c.drawCentredString(83, 54, "no thermal dilution trap")

    draw_arrow(c, 150, 135, 172, 135, color=C_NAVY, lw=1.8, head=6.5)

    # Card 2: 3-Phase Fractional EFC
    draw_rounded_box(c, 172, 48, 162, 174, r=7, fill=HexColor("#E0F2FE"), stroke=C_NAVY, lw=1.4)
    c.setFont("Helvetica-Bold", 9.0); c.setFillColor(C_NAVY)
    c.drawCentredString(253, 204, "2. Mars-Native 3-Phase EFC")
    c.setFont("Helvetica", 7.5); c.setFillColor(C_BLUE)
    c.drawCentredString(253, 190, "Mars Sky Cold Sink (~200 K)")

    # Stratified tank visual inside Card 2
    draw_rounded_box(c, 186, 154, 134, 24, r=3, fill=white, stroke=C_CYAN, lw=1.0)
    c.setFont("Helvetica-Bold", 7.3); c.setFillColor(C_BLUE)
    c.drawCentredString(253, 168, "TOP: Pure Ice (0.92 g/cm3)")
    c.setFont("Helvetica", 6.8); c.setFillColor(C_SLATE)
    c.drawCentredString(253, 158, "97.4% H2O recycled to wash")

    draw_rounded_box(c, 186, 124, 134, 26, r=3, fill=HexColor("#BAE6FD"), stroke=C_NAVY, lw=1.0)
    c.setFont("Helvetica-Bold", 7.3); c.setFillColor(C_NAVY)
    c.drawCentredString(253, 139, "MID: 40 wt% ClO4- Brine")
    c.setFont("Helvetica", 6.8); c.setFillColor(black)
    c.drawCentredString(253, 129, "1.32 g/cm3 | T_f = 222-271 K")

    draw_rounded_box(c, 186, 94, 134, 26, r=3, fill=C_TEAL_L, stroke=C_TEAL, lw=1.0)
    c.setFont("Helvetica-Bold", 7.3); c.setFillColor(C_TEAL)
    c.drawCentredString(253, 109, "BOT: MgSO4*11H2O Sinks")
    c.setFont("Helvetica", 6.8); c.setFillColor(C_SLATE)
    c.drawCentredString(253, 99, "1.51 g/cm3 | Greenhouse Mg/S")

    c.setFont("Helvetica-Bold", 8.2); c.setFillColor(C_NAVY)
    c.drawCentredString(253, 73, "43x Less Energy vs. Evap.")
    c.setFont("Helvetica", 7.2); c.setFillColor(C_SLATE)
    c.drawCentredString(253, 60, "COP_eff = 6.17 (FSP waste heat")
    c.drawCentredString(253, 51, "melts pure ice at 273 K)")

    draw_arrow(c, 334, 158, 356, 158, color=C_TEAL, lw=1.8, head=6.5)
    draw_arrow(c, 334, 106, 356, 106, color=C_PURPLE, lw=1.8, head=6.5)

    # Card 3: Dual O2 Converters (P2 & P3b)
    draw_rounded_box(c, 356, 138, 154, 84, r=6, fill=C_TEAL_L, stroke=C_TEAL, lw=1.3)
    c.setFont("Helvetica-Bold", 8.3); c.setFillColor(C_TEAL)
    c.drawCentredString(433, 208, "3A. EFC-Thermolysis (P2)")
    c.setFont("Helvetica", 7.2); c.setFillColor(black)
    c.drawCentredString(433, 194, "Ca-stabilized salt @ 470 C")
    c.drawCentredString(433, 182, "7.3 - 14.4 MJ_e/kg O2")
    c.setFont("Helvetica-Bold", 7.6); c.setFillColor(C_NAVY)
    c.drawCentredString(433, 166, "-30% to -60% ESM vs MOXIE")
    c.setFont("Helvetica", 7.0); c.setFillColor(C_SLATE)
    c.drawCentredString(433, 153, "Beats MOXIE at N* >= 16 crew")
    c.drawCentredString(433, 143, "93-100% Monte Carlo win rate")

    draw_rounded_box(c, 356, 48, 154, 82, r=6, fill=C_PURP_L, stroke=C_PURPLE, lw=1.3)
    c.setFont("Helvetica-Bold", 8.3); c.setFillColor(C_PURPLE)
    c.drawCentredString(433, 116, "3B. Aqueous Bio-EC (P3b)")
    c.setFont("Helvetica", 7.2); c.setFillColor(black)
    c.drawCentredString(433, 102, "PcrAB/Mo + Cld @ 295 K")
    c.drawCentredString(433, 90, "E_cell = -0.066 V | 2 O2 / 4e-")
    c.setFont("Helvetica-Bold", 7.6); c.setFillColor(C_PURPLE)
    c.drawCentredString(433, 75, "ZERO Cl2 / HCl Off-Gas")
    c.setFont("Helvetica", 7.0); c.setFillColor(C_SLATE)
    c.drawCentredString(433, 62, "10.0 - 17.7 MJ_e/kg O2")
    c.drawCentredString(433, 52, "Medical-grade breathing O2")

    draw_arrow(c, 510, 135, 532, 135, color=C_TEAL, lw=1.8, head=6.5)

    # Card 4: Soil-to-Sky Impact
    draw_rounded_box(c, 532, 48, 132, 174, r=7, fill=HexColor("#ECFDF5"), stroke=C_TEAL, lw=1.4)
    c.setFont("Helvetica-Bold", 8.8); c.setFillColor(C_NAVY)
    c.drawCentredString(598, 204, "4. Soil-to-Sky Law")
    c.setFont("Helvetica-Bold", 7.6); c.setFillColor(C_TEAL)
    c.drawCentredString(598, 189, "Self-Pressurizing Domes")

    # Simple dome icon inside Card 4
    c.saveState()
    c.setStrokeColor(C_TEAL); c.setFillColor(HexColor("#D1FAE5")); c.setLineWidth(1.2)
    p = c.beginPath()
    p.moveTo(552, 132)
    p.curveTo(552, 178, 644, 178, 644, 132)
    p.close()
    c.drawPath(p, stroke=1, fill=1)
    # Soil bed beneath dome
    c.setFillColor(C_MARS); c.setStrokeColor(C_MARS)
    c.rect(552, 120, 92, 12, stroke=1, fill=1)
    c.setFont("Helvetica-Bold", 6.8); c.setFillColor(white)
    c.drawCentredString(598, 124, "0.30 m Arable Soil")
    c.setFont("Helvetica-Bold", 7.8); c.setFillColor(C_NAVY)
    c.drawCentredString(598, 154, "5.91 m")
    c.setFont("Helvetica", 6.8); c.setFillColor(C_SLATE)
    c.drawCentredString(598, 143, "0.21-atm O2 Air")
    c.restoreState()

    c.setFont("Helvetica-Bold", 7.4); c.setFillColor(C_NAVY)
    c.drawCentredString(598, 102, "50 m2 Farm / Astronaut:")
    c.setFont("Helvetica", 7.2); c.setFillColor(black)
    c.drawCentredString(598, 90, "82.5 kg O2 (99 CM-days)")
    c.drawCentredString(598, 78, "Detoxified <10 ppm soil")
    c.setFont("Helvetica-Bold", 7.1); c.setFillColor(C_TEAL)
    c.drawCentredString(598, 62, "Ice-Independent")
    c.drawCentredString(598, 53, "Equatorial Settlements")

    # Bottom caption strip
    c.setFillColor(C_LGRAY)
    c.rect(0, 0, W, 32, stroke=0, fill=1)
    c.setFont("Helvetica-Bold", 7.6); c.setFillColor(C_NAVY)
    c.drawCentredString(W / 2, 18, "100-Crew, 5-Year Mars Colony ESM (FSP):   MOXIE = 13.0 t   |   Ice+PEM = 12.6 t   |   EFC-Thermolysis = 9.1 t (Standalone) / 5.2 t (Ag-Dual-Use)")
    c.setFont("Helvetica", 7.1); c.setFillColor(C_SLATE)
    c.drawCentredString(W / 2, 7, "Full 0.60-bar breathable dome (0.21 bar O2 + 0.39 bar N2/Ar): 43-52% lower total pressurization energy vs. MOXIE + N2/Ar cryoseparation")

    c.showPage()
    c.save()
    render_pdf_to_png(pdf_path, os.path.join(FIG_DIR, "graphical_abstract.png"))
    print("Built Graphical Abstract")


if __name__ == "__main__":
    build_fig1()
    build_fig2()
    build_fig3()
    build_fig4()
    build_fig5()
    build_graphical_abstract()
    print("ALL 5 PUBLICATION FIGURES + GRAPHICAL ABSTRACT GENERATED.")
