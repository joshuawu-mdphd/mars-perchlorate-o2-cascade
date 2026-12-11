"""
Typeset Publication-Ready PDF Manuscript Builder (v2.0 - Hardened & Elsevier Compliant)
"The Cryo-Concentrated Perchlorate-to-Oxygen Cascade on Mars:
 Coupled Thermodynamics, Equivalent System Mass Crossover Regimes,
 and Dual-Use Agricultural Remediation"

Fully aligned with Elsevier Acta Astronautica guidelines:
  - Sole author: Joshua Wu (Independent Researcher)
  - Hardened sulfate-aware fractional 3-phase EFC model
  - Experimental liquidus calibration (Pestova 2005; Toner 2014: R^2=0.99992, RMSE=0.22 K)
  - First-principles Cld kinetic sizing & 17,000-turnover ceiling (Streit & DuBois 2008)
  - Exact 0.60-bar full breathable dome pressurization energy (O2 + N2/Ar)
  - Official Elsevier Generative AI Declaration, CRediT, Competing Interest, Funding
  - 27 verified peer-reviewed references with DOIs
"""

import json
import os
import pypdfium2 as pdfium
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    Image, KeepTogether, HRFlowable
)

BASE_DIR = "/Users/joshuawu1998/.gemini/antigravity/scratch/mars-perchlorate-o2"
FIG_DIR = os.path.join(BASE_DIR, "figures")
MS_DIR = os.path.join(BASE_DIR, "manuscript")
PDF_OUT = os.path.join(MS_DIR, "Mars_Perchlorate_O2_Cascade_Manuscript.pdf")
PAGE_PREVIEW_DIR = os.path.join(MS_DIR, "pdf_preview_pages")
os.makedirs(PAGE_PREVIEW_DIR, exist_ok=True)

C_NAVY   = HexColor("#1B365D")
C_TEAL   = HexColor("#007A5E")
C_SLATE  = HexColor("#334155")
C_MUTED  = HexColor("#64748B")
C_LINE   = HexColor("#CBD5E1")
C_BG_BOX = HexColor("#F8FAFC")
C_BG_EQ  = HexColor("#F1F5F9")
C_BG_HL  = HexColor("#F0FDF9")


def draw_header_footer(canvas_obj, doc):
    canvas_obj.saveState()
    w, h = letter
    page_num = canvas_obj.getPageNumber()
    if page_num > 1:
        canvas_obj.setStrokeColor(C_LINE)
        canvas_obj.setLineWidth(0.6)
        canvas_obj.line(0.8 * inch, h - 0.58 * inch, w - 0.8 * inch, h - 0.58 * inch)
        canvas_obj.setFont("Helvetica-Oblique", 7.8)
        canvas_obj.setFillColor(C_MUTED)
        canvas_obj.drawString(0.8 * inch, h - 0.50 * inch, "Wu (2026)  |  The Cryo-Concentrated Perchlorate-to-Oxygen Cascade on Mars")
        canvas_obj.drawRightString(w - 0.8 * inch, h - 0.50 * inch, "Acta Astronautica Preprint (v2.0)")
    canvas_obj.setStrokeColor(C_LINE)
    canvas_obj.setLineWidth(0.5)
    canvas_obj.line(0.8 * inch, 0.58 * inch, w - 0.8 * inch, 0.58 * inch)
    canvas_obj.setFont("Helvetica", 8.0)
    canvas_obj.setFillColor(C_MUTED)
    canvas_obj.drawString(0.8 * inch, 0.42 * inch, "Submitted Preprint Format: Acta Astronautica (Elsevier) / EarthArXiv")
    canvas_obj.setFont("Helvetica-Bold", 8.2)
    canvas_obj.setFillColor(C_NAVY)
    canvas_obj.drawRightString(w - 0.8 * inch, 0.42 * inch, f"Page {page_num}")
    canvas_obj.restoreState()


def build_pdf():
    doc = SimpleDocTemplate(
        PDF_OUT,
        pagesize=letter,
        leftMargin=0.8 * inch,
        rightMargin=0.8 * inch,
        topMargin=0.78 * inch,
        bottomMargin=0.75 * inch,
        title="The Cryo-Concentrated Perchlorate-to-Oxygen Cascade on Mars",
        author="Joshua Wu",
    )
    avail_w = letter[0] - 1.6 * inch

    styles = getSampleStyleSheet()
    s_kicker = ParagraphStyle("Kicker", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.0, textColor=C_TEAL, spaceAfter=4, leading=10)
    s_title = ParagraphStyle("Title", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=15.2, textColor=C_NAVY, leading=19.0, spaceAfter=7)
    s_authors = ParagraphStyle("Authors", parent=styles["Normal"], fontName="Helvetica", fontSize=9.6, textColor=C_SLATE, leading=13, spaceAfter=3)
    s_affil = ParagraphStyle("Affil", parent=styles["Normal"], fontName="Helvetica-Oblique", fontSize=8.0, textColor=C_MUTED, leading=11, spaceAfter=9)
    s_abs_hdr = ParagraphStyle("AbsHdr", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.8, textColor=C_NAVY, spaceAfter=3)
    s_abs = ParagraphStyle("Abs", parent=styles["Normal"], fontName="Times-Roman", fontSize=9.1, textColor=black, leading=12.4, alignment=TA_JUSTIFY)
    s_kw = ParagraphStyle("KW", parent=styles["Normal"], fontName="Helvetica", fontSize=7.9, textColor=C_SLATE, leading=10.8, spaceBefore=5, spaceAfter=7)
    s_h1 = ParagraphStyle("H1", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=11.2, textColor=C_NAVY, spaceBefore=11, spaceAfter=4.5, keepWithNext=True)
    s_h2 = ParagraphStyle("H2", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9.6, textColor=C_TEAL, spaceBefore=7.5, spaceAfter=3.0, keepWithNext=True)
    s_body = ParagraphStyle("Body", parent=styles["Normal"], fontName="Times-Roman", fontSize=9.6, textColor=black, leading=13.2, alignment=TA_JUSTIFY, spaceAfter=5.0)
    s_bullet = ParagraphStyle("Bullet", parent=s_body, leftIndent=14, firstLineIndent=-8, spaceAfter=3.2)
    s_eq = ParagraphStyle("Eq", parent=styles["Normal"], fontName="Times-Italic", fontSize=9.3, textColor=C_NAVY, leading=12.6, alignment=TA_CENTER)
    s_eq_num = ParagraphStyle("EqNum", parent=styles["Normal"], fontName="Helvetica", fontSize=8.4, textColor=C_MUTED, alignment=TA_RIGHT)
    s_cap = ParagraphStyle("Cap", parent=styles["Normal"], fontName="Helvetica", fontSize=7.9, textColor=C_SLATE, leading=10.5, alignment=TA_JUSTIFY, spaceBefore=3.5, spaceAfter=8)
    s_tbl_cap = ParagraphStyle("TblCap", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.1, textColor=C_NAVY, leading=10.8, spaceBefore=7, spaceAfter=3.5, keepWithNext=True)
    s_tbl_hdr = ParagraphStyle("TblHdr", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=7.4, textColor=white, leading=9.3, alignment=TA_CENTER)
    s_tbl_cell = ParagraphStyle("TblCell", parent=styles["Normal"], fontName="Helvetica", fontSize=7.3, textColor=black, leading=9.2, alignment=TA_CENTER)
    s_tbl_left = ParagraphStyle("TblLeft", parent=s_tbl_cell, alignment=TA_LEFT)
    s_ref = ParagraphStyle("Ref", parent=styles["Normal"], fontName="Times-Roman", fontSize=8.0, textColor=C_SLATE, leading=10.4, leftIndent=16, firstLineIndent=-16, spaceAfter=2.6, alignment=TA_JUSTIFY)
    s_decl = ParagraphStyle("Decl", parent=styles["Normal"], fontName="Times-Roman", fontSize=8.7, textColor=C_SLATE, leading=11.8, alignment=TA_JUSTIFY, spaceAfter=4.0)

    def eq_block(eq_html, num_str):
        t = Table([[Paragraph(eq_html, s_eq), Paragraph(f"({num_str})", s_eq_num)]], colWidths=[avail_w - 0.55 * inch, 0.55 * inch])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), C_BG_EQ),
            ("BOX", (0, 0), (-1, -1), 0.4, C_LINE),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ]))
        return KeepTogether([Spacer(1, 2), t, Spacer(1, 4.5)])

    def fig_block(png_name, fig_num, caption_html, aspect_ratio):
        img_w = avail_w
        img_h = img_w * aspect_ratio
        img = Image(os.path.join(FIG_DIR, png_name), width=img_w, height=img_h)
        cap = Paragraph(f"<b>Figure {fig_num}.</b> {caption_html}", s_cap)
        return KeepTogether([Spacer(1, 3), img, cap])

    story = []

    # --- TITLE BLOCK ---
    story.append(Paragraph("ORIGINAL RESEARCH ARTICLE  |  MARS ISRU &amp; PLANETARY HABITATION SYSTEMS", s_kicker))
    story.append(Paragraph(
        "The Cryo-Concentrated Perchlorate-to-Oxygen Cascade on Mars: Coupled Thermodynamics, "
        "Equivalent System Mass Crossover Regimes, and Dual-Use Agricultural Remediation",
        s_title
    ))
    story.append(Paragraph("<b>Joshua Wu</b><sup>*</sup>", s_authors))
    story.append(Paragraph("Brown University, Providence, RI 02912, USA &nbsp;|&nbsp; <sup>*</sup>Corresponding author: joshua_wu@brown.edu &nbsp;|&nbsp; Preprint v2.0 (Dec 2026)", s_affil))
    story.append(HRFlowable(width="100%", thickness=1.4, color=C_NAVY, spaceAfter=7))

    # --- ABSTRACT ---
    abs_text = (
        "Sustained, suit-free human habitation on Mars requires mass-producing breathable oxygen (O<sub>2</sub>) at low "
        "Equivalent System Mass (ESM) without relying exclusively on geographically restricted mid-latitude subsurface ice "
        "or power-intensive atmospheric CO<sub>2</sub> solid-oxide electrolysis (MOXIE). Globally distributed Martian regolith "
        "perchlorates (ClO<sub>4</sub><sup>&minus;</sup>, 0.4&ndash;1.05 wt% across polar and equatorial sites) represent a chemically "
        "pre-paid oxygen reservoir whose decomposition (ClO<sub>4</sub><sup>&minus;</sup> &rarr; Cl<sup>&minus;</sup> + 2 O<sub>2</sub>) "
        "is thermodynamically spontaneous (&Delta;<i>G</i>&deg; = &minus;123.1 kJ/mol = &minus;1.92 MJ/kg O<sub>2</sub>) and exothermic "
        "in anhydrous salt form (&Delta;<i>H</i>&deg; = &minus;0.50 MJ/kg O<sub>2</sub>), contrasting sharply with the endothermic floors "
        "of water splitting (+17.87 MJ/kg O<sub>2</sub>) and CO<sub>2</sub> electrolysis (+17.69 MJ/kg O<sub>2</sub>). Here we prove "
        "quantitatively that naive direct regolith roasting (P1) fails due to a &ldquo;thermal dilution trap&rdquo;&mdash;requiring "
        "50.9 MJ<sub>e</sub>/kg O<sub>2</sub>, co-evolving 102 g Cl<sub>2</sub>/HCl per kg O<sub>2</sub>, and inflating 100-crew, 5-year "
        "ESM to 38.0 metric tons (2.9&times; worse than optimized MOXIE). To break this barrier, we introduce a Mars-native "
        "<i>Cryo-Concentrated Perchlorate-to-Oxygen Cascade</i> combining closed-loop counter-current regolith washing "
        "(<i>L</i>/<i>S</i> = 0.40 kg/kg at 276 K) with <i>Three-Phase Fractional Eutectic Freeze Concentration (EFC)</i> exploiting "
        "Mars's ambient 200&ndash;220 K sky sink and the deep eutectic of Martian 3:2 Ca(ClO<sub>4</sub>)<sub>2</sub>:Mg(ClO<sub>4</sub>)<sub>2</sub> "
        "brines (calibrated liquidus <i>R</i><sup>2</sup> = 0.99992, RMSE = 0.22 K). Exact Gauss&ndash;Legendre integration shows EFC freezes out "
        "97.4% of wash water as floating pure ice at 270.6 K average (COP<sub>eff</sub> = 6.17), while co-leached Martian sulfates "
        "(1.3 wt% SO<sub>4</sub><sup>2&minus;</sup>) precipitate as dense meridianiite (MgSO<sub>4</sub>&middot;11H<sub>2</sub>O, 9.64 kg/kg O<sub>2</sub>) "
        "near 269 K for greenhouse fertilizer, cutting concentration energy 43&times; vs. evaporation. Feeding purified brine to Ca-stabilized "
        "exothermic thermolysis (P2) or an ambient, self-regenerating whole-cell bio-electrochemical perchlorate reductase / chlorite dismutase "
        "reactor (P3a/P3b; <i>E</i>&deg;<sub>cell</sub> = &minus;0.066 V, zero Cl<sub>2</sub>/HCl) lowers electrical demand to 7.3&ndash;17.7 MJ<sub>e</sub>/kg O<sub>2</sub>. "
        "Under NASA Fission Surface Power (<i>P</i><sub>eq</sub> = 175 kg/kW<sub>e</sub>), optimized MOXIE retains the lowest ESM for early "
        "4&ndash;12 crew sorties, but standalone P2 beats Ice+PEM at <i>N</i>* = 8.5 crew and optimized MOXIE at <i>N</i>* = 15.9 crew "
        "(<i>N</i>* = 36.8 crew for zero-chlorine P3b), cutting 100-crew ESM by 29.7% standalone (9.11 t vs. 12.96 t) and 59.6% (5.23 t) "
        "under dual-use agricultural remediation (92.9% and 100.0% win rates across 10,000 Monte Carlo trials). Finally, a &ldquo;Soil-to-Sky&rdquo; "
        "law proves that detoxifying a 0.30 m crop bed at 0.6 wt% ClO<sub>4</sub><sup>&minus;</sup> releases enough O<sub>2</sub> to pressurize "
        "a 5.91 m tall breathable 0.21-atm O<sub>2</sub> greenhouse overhead (82.5 kg O<sub>2</sub> per 50 m<sup>2</sup> farm), cutting full "
        "0.60-bar (O<sub>2</sub> + N<sub>2</sub>/Ar) dome pressurization energy by 43&ndash;52%."
    )
    abs_tbl = Table([[Paragraph("ABSTRACT", s_abs_hdr)], [Paragraph(abs_text, s_abs)]], colWidths=[avail_w])
    abs_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), C_BG_BOX),
        ("BOX", (0, 0), (-1, -1), 0.6, C_LINE),
        ("LINEBEFORE", (0, 0), (0, -1), 3.0, C_NAVY),
        ("TOPPADDING", (0, 0), (-1, 0), 6), ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
        ("TOPPADDING", (0, 1), (-1, 1), 2), ("BOTTOMPADDING", (0, 1), (-1, 1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
    ]))
    story.append(abs_tbl)
    story.append(Paragraph(
        "<b>Keywords:</b> Mars ISRU &bull; Perchlorate &bull; Eutectic Freeze Concentration &bull; Oxygen Production &bull; "
        "Equivalent System Mass (ESM) &bull; Chlorite Dismutase &bull; Martian Agriculture",
        s_kw
    ))

    # --- HIGHLIGHTS (Strict Elsevier <= 85 chars each!) ---
    hl_items = [
        "&bull; Direct Martian regolith roasting fails: 50.9 MJ<sub>e</sub>/kg O<sub>2</sub> and 38.0 t ESM at 100 crew.",
        "&bull; Mars-native 3-phase EFC freezes 97.4% wash water (43&times; energy cut) &amp; separates MgSO<sub>4</sub>.",
        "&bull; EFC-thermolysis &amp; zero-Cl<sub>2</sub> Bio-EC cut O<sub>2</sub> power to 7.3&ndash;17.7 MJ<sub>e</sub>/kg O<sub>2</sub>.",
        "&bull; Standalone P2 beats MOXIE at N* &ge; 15.9 crew (&minus;30% to &minus;60% ESM; 93&ndash;100% MC win).",
        "&bull; Soil-to-Sky law: washing a 0.30 m crop bed pressurizes a 5.91 m O<sub>2</sub> dome overhead.",
    ]
    hl_rows = [[Paragraph("HIGHLIGHTS (Elsevier &le;85-character format)", ParagraphStyle("HLH", parent=s_abs_hdr, textColor=C_TEAL))]]
    for item in hl_items:
        hl_rows.append([Paragraph(item, ParagraphStyle("HLI", parent=s_tbl_left, fontSize=8.0, leading=10.5))])
    hl_tbl = Table(hl_rows, colWidths=[avail_w])
    hl_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), C_BG_HL),
        ("BOX", (0, 0), (-1, -1), 0.6, C_TEAL),
        ("TOPPADDING", (0, 0), (-1, -1), 2.8), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.8),
        ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
    ]))
    story.append(hl_tbl)
    story.append(Spacer(1, 5))

    # --- SECTION 1 ---
    story.append(Paragraph("1. Introduction", s_h1))
    story.append(Paragraph(
        "Transitioning humanity from short-duration planetary sorties to permanent, suit-free settlements on Mars hinges on "
        "breaking the thermodynamic and launch-mass wall of breathable oxygen (O<sub>2</sub>) production. At global terraforming "
        "scales, establishing a breathable 0.21-bar O<sub>2</sub> partial pressure across Mars (<i>g</i> = 3.72 m/s<sup>2</sup>, "
        "surface area 1.44 &times; 10<sup>14</sup> m<sup>2</sup>) requires 8.15 &times; 10<sup>17</sup> kg of O<sub>2</sub>&mdash;exceeding "
        "the accessible Martian CO<sub>2</sub> inventory [9] and demanding at least 1.2 &times; 10<sup>25</sup> J of bond-breaking "
        "energy. Consequently, near- to medium-term unsuited living relies on <i>paraterraforming</i>: pressurized habitats, "
        "lava tubes, and silica-aerogel or tensioned agricultural domes [10] requiring 10<sup>6</sup>&ndash;10<sup>10</sup>&times; less "
        "O<sub>2</sub>, yet still demanding tens to hundreds of metric tons of O<sub>2</sub> for initial pressurization, life support, "
        "and Mars Ascent Vehicle (MAV) propellant.", s_body
    ))
    story.append(Paragraph(
        "Baseline Martian O<sub>2</sub> ISRU architectures bifurcate into two paradigms [14]: (1) <b>Atmospheric CO<sub>2</sub> "
        "Solid-Oxide Electrolysis (MOXIE / SOXE)</b> [11, 12], which operates with zero mining hardware but requires 12.5&ndash;28 kWh/kg "
        "(45&ndash;101 MJ<sub>e</sub>/kg) due to rarefied gas compression and the +17.69 MJ/kg endothermic reaction floor; and "
        "(2) <b>Subsurface Water-Ice Mining + PEM Electrolysis</b> [13, 14], which lowers electrical load to ~20&ndash;28 MJ<sub>e</sub>/kg "
        "but remains bound by the +17.87 MJ/kg H<sub>2</sub>O enthalpy floor and is geographically restricted to mid-to-high latitudes "
        "(&gt;30&ndash;40&deg;), excluding warm equatorial basins such as Gale Crater, Jezero Crater, and Valles Marineris.", s_body
    ))
    story.append(Paragraph(
        "Globally ubiquitous <b>Martian regolith perchlorates (ClO<sub>4</sub><sup>&minus;</sup>)</b>&mdash;confirmed by Phoenix WCL at "
        "0.4&ndash;0.6 wt% [1] as ~3:2 Ca(ClO<sub>4</sub>)<sub>2</sub>:Mg(ClO<sub>4</sub>)<sub>2</sub> [4] alongside 1.3 &plusmn; 0.5 wt% "
        "soluble sulfate (SO<sub>4</sub><sup>2&minus;</sup>) [25], and across equatorial Gale Crater at 0.5&ndash;1.05 wt% by Curiosity/SAM "
        "[3, 6, 7]&mdash;inhibit human thyroid function (EPA oral RfD = 7 &times; 10<sup>&minus;4</sup> mg/kg-day) and prevent seed germination "
        "[19, 20]. Although Davila et al. [2] conceptually proposed perchlorate O<sub>2</sub> extraction [16, 17], four barriers blocked adoption: "
        "(i) the <b>thermal dilution trap</b> of roasting 99% inert basalt and co-evolving corrosive Cl<sub>2</sub>/HCl [7, 8]; "
        "(ii) the <b>238 MJ<sub>th</sub>/kg O<sub>2</sub> evaporation penalty</b> of drying wash brines; (iii) co-leached Martian sulfates and "
        "enzyme turnover limits [27]; and (iv) lack of a NASA BVAD ESM crossover study against MOXIE and Ice+PEM. Here we introduce the "
        "<b>Mars-Native Three-Phase Cryo-Concentrated Perchlorate-to-Oxygen Cascade</b>, evaluating Ca-stabilized thermolysis (P2) and "
        "zero-chlorine ambient bio-electrochemical reactors (P3a, P3b; distinct from brine water-electrolyzers [15] that split H<sub>2</sub>O "
        "without reducing ClO<sub>4</sub><sup>&minus;</sup>).", s_body
    ))

    # --- SECTION 2 ---
    story.append(Paragraph("2. Thermodynamic Foundations and System Architectures", s_h1))
    story.append(Paragraph("2.1 First-Principles Reaction Thermochemistry", s_h2))
    story.append(Paragraph(
        "Standard-state (298.15 K, 1 bar) enthalpies and Gibbs free energies from NIST-JANAF [22] and NBS [23] (Table 1) confirm that "
        "perchlorates release O<sub>2</sub> exothermically in anhydrous solid form and spontaneously in aqueous solution:", s_body
    ))
    story.append(eq_block("Ca(ClO<sub>4</sub>)<sub>2</sub>(s) &rarr; CaCl<sub>2</sub>(s) + 4 O<sub>2</sub>(g), &nbsp;&nbsp;&Delta;H&deg; = &minus;59.0 kJ/mol (&minus;0.461 MJ/kg O<sub>2</sub>)", "1"))
    story.append(eq_block("Mg(ClO<sub>4</sub>)<sub>2</sub>(s) &rarr; MgCl<sub>2</sub>(s) + 4 O<sub>2</sub>(g), &nbsp;&nbsp;&Delta;H&deg; = &minus;72.7 kJ/mol (&minus;0.568 MJ/kg O<sub>2</sub>)", "2"))
    story.append(eq_block("ClO<sub>4</sub><sup>&minus;</sup>(aq) &rarr; Cl<sup>&minus;</sup>(aq) + 2 O<sub>2</sub>(g), &nbsp;&nbsp;&Delta;G&deg; = &minus;123.14 kJ/mol (&minus;1.924 MJ/kg O<sub>2</sub>)", "3"))
    story.append(Paragraph(
        "Mars's 3:2 Ca/Mg perchlorate mix [4] decomposes exothermically at &Delta;<i>H</i>&deg;<sub>mix</sub> = &minus;0.504 MJ/kg O<sub>2</sub>. "
        "In bulk Fe<sub>2</sub>O<sub>3</sub>-bearing regolith (P1), hydrated Mg(ClO<sub>4</sub>)<sub>2</sub> hydrolyzes toward MgO + Cl<sub>2</sub> + 3.5 O<sub>2</sub> "
        "and HCl [7, 8], evolving 102 g Cl<sub>2</sub>/HCl per kg O<sub>2</sub>. In P2, pre-drying aqueous lime precipitation converts Mg(ClO<sub>4</sub>)<sub>2</sub> "
        "to Ca(ClO<sub>4</sub>)<sub>2</sub>, suppressing Cl<sub>2</sub> below 3% (6.7 g/kg O<sub>2</sub>).", s_body
    ))

    # Table 1
    t1_data = [
        [Paragraph("<b>Reaction Pathway</b>", s_tbl_hdr), Paragraph("<b>&Delta;H&deg; (MJ/kg O<sub>2</sub>)</b>", s_tbl_hdr),
         Paragraph("<b>&Delta;G&deg; (MJ/kg O<sub>2</sub>)</b>", s_tbl_hdr), Paragraph("<b>Reversible E&deg;<sub>cell</sub> (V)</b>", s_tbl_hdr)],
        [Paragraph("H<sub>2</sub>O(l) &rarr; H<sub>2</sub> + &frac12; O<sub>2</sub> (PEM Water Splitting)", s_tbl_left), Paragraph("+17.87", s_tbl_cell), Paragraph("+14.82", s_tbl_cell), Paragraph("&minus;1.229", s_tbl_cell)],
        [Paragraph("CO<sub>2</sub>(g) &rarr; CO + &frac12; O<sub>2</sub> (MOXIE SOXE)", s_tbl_left), Paragraph("+17.69", s_tbl_cell), Paragraph("+16.08", s_tbl_cell), Paragraph("&minus;1.333", s_tbl_cell)],
        [Paragraph("CO<sub>2</sub>(g) &rarr; C(s) + O<sub>2</sub> (Solid-Carbon Limit)", s_tbl_left), Paragraph("+12.30", s_tbl_cell), Paragraph("+12.32", s_tbl_cell), Paragraph("&minus;1.022", s_tbl_cell)],
        [Paragraph("Ca(ClO<sub>4</sub>)<sub>2</sub>(s) &rarr; CaCl<sub>2</sub>(s) + 4 O<sub>2</sub> (Exothermic)", s_tbl_left), Paragraph("<b>&minus;0.46</b>", s_tbl_cell), Paragraph("<b>&minus;2.25</b>", s_tbl_cell), Paragraph("&mdash;", s_tbl_cell)],
        [Paragraph("Mg(ClO<sub>4</sub>)<sub>2</sub>(s) &rarr; MgCl<sub>2</sub>(s) + 4 O<sub>2</sub> (Exothermic)", s_tbl_left), Paragraph("<b>&minus;0.57</b>", s_tbl_cell), Paragraph("<b>&minus;2.38</b>", s_tbl_cell), Paragraph("&mdash;", s_tbl_cell)],
        [Paragraph("ClO<sub>4</sub><sup>&minus;</sup>(aq) &rarr; Cl<sup>&minus;</sup>(aq) + 2 O<sub>2</sub> (Bio-EC + Cld)", s_tbl_left), Paragraph("<b>&minus;0.41</b>", s_tbl_cell), Paragraph("<b>&minus;1.92</b>", s_tbl_cell), Paragraph("<b>&minus;0.066*</b>", s_tbl_cell)],
    ]
    t1 = Table(t1_data, colWidths=[3.2 * inch, 1.25 * inch, 1.25 * inch, 1.2 * inch])
    t1.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), C_NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, C_BG_BOX]),
        ("LINEBELOW", (0, -1), (-1, -1), 1.0, C_NAVY),
        ("GRID", (0, 0), (-1, -1), 0.3, C_LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 3.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.6),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(KeepTogether([
        Paragraph("Table 1. Standard-state (298.15 K) thermochemical comparison per kg O<sub>2</sub>. *Bio-EC two-step cell (4e<sup>&minus;</sup>) + spontaneous Cld (&Delta;G&deg; = &minus;148.4 kJ/mol).", s_tbl_cap),
        t1, Spacer(1, 5)
    ]))

    story.append(Paragraph("2.2 Bio-Electrochemical Stoichiometry, Kinetics, and Cld Turnover Limits", s_h2))
    story.append(Paragraph(
        "Coupling a water-oxidation anode (<i>E</i>&deg; = +1.229 V) with a perchlorate reductase (PcrAB) or bioinspired Mo-catalyst cathode [16&ndash;18] "
        "and downstream chlorite dismutase (Cld) closes the water balance completely at near-zero reversible voltage:", s_body
    ))
    story.append(eq_block("Cathode (PcrAB/Mo): ClO<sub>4</sub><sup>&minus;</sup> + 4 H<sup>+</sup> + 4 e<sup>&minus;</sup> &rarr; ClO<sub>2</sub><sup>&minus;</sup> + 2 H<sub>2</sub>O (E&deg; = +1.163 V) &nbsp;&rArr;&nbsp; E&deg;<sub>cell</sub> = &minus;0.066 V", "4"))
    story.append(Paragraph(
        "Across the literature uncertainty in &Delta;<sub>f</sub><i>G</i>&deg;(ClO<sub>2</sub><sup>&minus;</sup>) (&minus;10.25 to +26.1 kJ/mol), "
        "<i>E</i>&deg;<sub>cell</sub> &isin; [&minus;0.089, +0.006] V while yielding <b>2 mol O<sub>2</sub> per 4<i>F</i> charge</b> (2&times; Faradaic yield). "
        "High-TRL H<sub>2</sub>-mediated <b>P3a</b> (PEM at 1.85 V) halves electrolysis energy to 11.5 MJ<sub>e</sub>/kg O<sub>2</sub>; direct <b>P3b</b> "
        "(<i>V</i><sub>op</sub> = 0.85 V, &eta;<sub>F</sub> = 0.92) needs just 5.75 MJ<sub>e</sub>/kg at 295 K with <b>zero Cl<sub>2</sub>/HCl evolution</b>. "
        "First-principles kinetics critically constrain reactor design: <i>Dechloromonas aromatica</i> Cld turns over at <i>k</i><sub>cat</sub> = 7,500 s<sup>&minus;1</sup> "
        "(<i>k</i><sub>cat</sub>/<i>K</i><sub>m</sub> = 3.5 &times; 10<sup>7</sup> M<sup>&minus;1</sup>s<sup>&minus;1</sup>, &gt;100&times; faster than PcrAB), "
        "preventing chlorite buildup, but purified cell-free Cld irreversibly inactivates after ~17,000 turnovers per 28 kDa heme [27]. Earth-shipped cell-free "
        "Cld cartridges would consume <b>51.5 g enzyme/kg O<sub>2</sub> (9.03 t per 100 crew over 5 yr)</b>&mdash;proving cell-free systems unviable and "
        "mandating <b>in-situ self-regenerating immobilized whole-cell bioreactors</b>. At 5% <i>V</i><sub>max</sub>, a 2.5 kg/h plant needs only 0.81 g "
        "steady-state active Cld, and conservative whole-cell productivity (0.5&ndash;1.8 g O<sub>2</sub>/(L&middot;h)) yields 0.69&ndash;2.50 m<sup>3</sup> "
        "liquid reactor volume (midpoint 1.25 m<sup>3</sup>), independently validating our BVAD volume budget.", s_body
    ))

    story.append(Paragraph("2.3 Three-Phase Fractional Eutectic Freeze Concentration (EFC) and Sulfate Management", s_h2))
    story.append(Paragraph(
        "Stage 1 washes raw regolith (270&ndash;278 kg/kg O<sub>2</sub>) at 276 K (<i>L</i>/<i>S</i> = 0.40 kg/kg, &eta;<sub>leach</sub> = 0.96), leaving "
        "arable soil while dissolving perchlorates (1.7 wt%) and co-leaching 3.96 kg MgSO<sub>4</sub>/kg O<sub>2</sub> (3.48 wt% from Phoenix's 1.3 wt% "
        "soluble SO<sub>4</sub><sup>2&minus;</sup> [25]). In Stage 2 (Figure 1), cooling against Mars's 200 K cold sky stratifies three phases gravitationally: "
        "(i) <b>floating pure water ice</b> (&rho; = 0.917 g/cm<sup>3</sup>) crystallizing along the calibrated 3:2 Ca/Mg(ClO<sub>4</sub>)<sub>2</sub> liquidus [5, 26]:", s_body
    ))
    story.append(eq_block("T<sub>f</sub>(w) = 273.15 &minus; (22.0 w + 115.0 w<sup>2</sup> + 370.0 w<sup>3</sup>) [K], &nbsp;&nbsp; R<sup>2</sup> = 0.99992, RMSE = 0.22 K", "5"))
    story.append(Paragraph(
        "(ii) <b>sinking meridianiite</b> (MgSO<sub>4</sub>&middot;11H<sub>2</sub>O, &rho; = 1.51 g/cm<sup>3</sup>, 9.64 kg/kg O<sub>2</sub> carrying 6.00 kg "
        "crystal H<sub>2</sub>O), precipitating cleanly near the 269.3 K MgSO<sub>4</sub> eutectic for greenhouse Mg/S fertilizer while preventing downstream "
        "evaporator fouling; and (iii) <b>middle sulfate-depleted perchlorate brine</b> (&rho; &approx; 1.32 g/cm<sup>3</sup>) concentrating to 40 wt% (222.3 K) "
        "for P2 or 22 wt% (259 K) for P3a/P3b. Integrating closed-loop heat-pump work (&Delta;<i>T</i><sub>pinch</sub> = 14 K, &eta;<sub>II</sub> = 0.42, "
        "scraped-surface crystallizer work <i>e</i><sub>aux</sub> = 6 kJ/kg ice):", s_body
    ))
    story.append(eq_block("W<sub>EFC</sub> = &int;<sub>0</sub><sup>m<sub>ice</sub></sup> [ L<sub>f</sub> / (&eta;<sub>II</sub> T<sub>m</sub> / (T<sub>m</sub> &minus; T<sub>f</sub>(w(m)) + &Delta;T<sub>pinch</sub>)) + e<sub>aux</sub> ] dm", "6"))
    story.append(Paragraph(
        "removes 102.5 kg H<sub>2</sub>O/kg O<sub>2</sub> (<b>97.4% water removal</b>) at 270.6 K average for 5.54 MJ<sub>e</sub>/kg O<sub>2</sub> "
        "(COP<sub>eff</sub> = 6.17). Including MVR drying of the final 2.73 kg water (1.23 MJ<sub>e</sub>/kg) and fractional sulfate decantation "
        "(+0.35 MJ<sub>e</sub>/kg AgDualUse; +0.85 MJ<sub>e</sub>/kg Standalone) cuts concentration work 43&times; vs. naive evaporation (Figure 2a). "
        "Per kg O<sub>2</sub>, P2 yields 0.82 kg CaCl<sub>2</sub>/MgCl<sub>2</sub> solid dust-suppressant and 9.64 kg meridianiite; in AgDualUse, residual "
        "6 wt% soil moisture and meridianiite water recycle via greenhouse dehumidifiers (&lt;0.5% net water make-up).", s_body
    ))

    story.append(fig_block(
        "fig1_cascade_schematic.png", 1,
        "Process flow and thermodynamic architecture contrasting direct bulk roasting (P1, top) against the Mars-native Three-Phase "
        "Cryo-Concentrated Perchlorate-to-Oxygen Cascade (P2, P3a, P3b, bottom) on a 1.0 kg O<sub>2</sub> basis (0.6 wt% ClO<sub>4</sub><sup>&minus;</sup>, 215 K).",
        390.0 / 680.0
    ))

    story.append(Paragraph("2.4 NASA BVAD Equivalent System Mass Framework", s_h2))
    story.append(Paragraph(
        "Seven configurations (B1a/B1b MOXIE [11, 12]; B2 Ice+PEM [13, 14]; P1 Roasting; P2 EFC-Thermolysis; P3a EFC-H<sub>2</sub>-Bio; "
        "P3b EFC-Direct Bio-EC) are evaluated under NASA BVAD ESM [21]:", s_body
    ))
    story.append(eq_block("ESM = M<sub>hw</sub> + M<sub>cons</sub> + P<sub>tot</sub> &middot; P<sub>eq</sub> + C<sub>tot</sub> &middot; C<sub>eq</sub> + V<sub>press</sub> &middot; V<sub>eq</sub>", "7"))
    story.append(Paragraph(
        "with <i>P</i><sub>eq</sub> = 175 kg/kW<sub>e</sub> (FSP, 2.5 kW<sub>th</sub>/kW<sub>e</sub> waste heat) or 350 kg/kW<sub>e</sub> (Solar PV+storage), "
        "<i>C</i><sub>eq</sub> = 100 kg/kW<sub>th</sub>, <i>V</i><sub>eq</sub> = 35 kg/m<sup>3</sup>, 350.7 kg O<sub>2</sub>/CM-yr demand (90% availability), "
        "and realistic fixed skid floors (45 kg MOXIE; 320 kg Ice+PEM; 550&ndash;620 kg standalone regolith skids; 240&ndash;280 kg marginal in AgDualUse "
        "when shared with mandatory 50 m<sup>2</sup>/CM agricultural beds [24]).", s_body
    ))

    # --- SECTION 3 ---
    story.append(Paragraph("3. Results", s_h1))
    story.append(Paragraph("3.1 Specific Electrical Energy Breakdown", s_h2))
    story.append(Paragraph(
        "Figure 2b confirms the thermal dilution trap: direct roasting (P1) needs 50.92 MJ<sub>e</sub>/kg O<sub>2</sub> (worse than optimized MOXIE at "
        "45.00 MJ<sub>e</sub>/kg). With explicit sulfate fractional-EFC work included, <b>P2 cuts electrical energy to 14.39 MJ<sub>e</sub>/kg standalone "
        "(4.00 kWh/kg) and 7.28 MJ<sub>e</sub>/kg (2.02 kWh/kg) in AgDualUse</b>&mdash;well below the 17.87 MJ/kg water-splitting enthalpy floor. "
        "Zero-chlorine <b>P3b</b> needs 17.69 MJ<sub>e</sub>/kg standalone (10.03 MJ<sub>e</sub>/kg AgDualUse), while high-TRL <b>P3a</b> needs "
        "23.93 MJ<sub>e</sub>/kg standalone (14.79 MJ<sub>e</sub>/kg AgDualUse), outperforming Ice+PEM (27.58 MJ<sub>e</sub>/kg).", s_body
    ))

    story.append(fig_block(
        "fig2_thermodynamics_efc.png", 2,
        "(a) Calibrated 3:2 Ca/Mg(ClO<sub>4</sub>)<sub>2</sub> liquidus curve overlaid with experimental anchor points [5, 26] (<i>R</i><sup>2</sup> = 0.9999, "
        "RMSE = 0.22 K, right axis) and total EFC + MVR work (left axis). (b) Sulfate-aware electrical energy breakdown under FSP (0.6 wt% ClO<sub>4</sub><sup>&minus;</sup>).",
        310.0 / 680.0
    ))

    story.append(Paragraph("3.2 Equivalent System Mass Scaling and Crossover Thresholds", s_h2))
    story.append(Paragraph(
        "Table 2 and Figure 3 map the scale transition: for early 6-crew, 2-year sorties, optimized MOXIE (B1b) wins at <b>924 kg ESM</b> (vs. 1,149 kg "
        "Ice+PEM and 1,252 kg P2). Beyond early sorties (0.6 wt% ClO<sub>4</sub><sup>&minus;</sup>, 5 yr), standalone <b>P2 beats Ice+PEM at <i>N</i>* = 8.5 crew "
        "and optimized MOXIE at <i>N</i>* = 15.9 crew</b>; zero-chlorine <b>P3b beats MOXIE at <i>N</i>* = 36.8 crew</b> (Ice+PEM at 26.9 crew). Under Solar PV "
        "(350 kg/kW<sub>e</sub>), crossovers accelerate to <b>11.0 crew (P2)</b> and <b>27.4 crew (P3b)</b>; under AgDualUse, all three cascades win by "
        "<b><i>N</i>* = 2&ndash;7 crew</b>. At 100 crew (5 yr, FSP; Figure 3b), direct roasting balloons to 37.98 t (21.9 t CaO scrubber consumables), whereas "
        "standalone P2 cuts ESM to <b>9.11 t (&minus;29.7% vs. MOXIE)</b>, standalone P3b reaches <b>11.45 t (&minus;11.7%)</b>, and AgDualUse plunges to "
        "<b>5.23 t (P2, &minus;59.6%)</b> and <b>7.28 t (P3b, &minus;43.9%)</b> while remediating &gt;21,000 m<sup>2</sup>/yr of arable soil.", s_body
    ))

    # Table 2 (Hardened Sulfate-Aware Numbers!)
    t2_data = [
        [Paragraph("<b>Mission Scenario</b>", s_tbl_hdr), Paragraph("<b>Architecture</b>", s_tbl_hdr),
         Paragraph("<b>E<sub>el</sub> (MJ/kg)</b>", s_tbl_hdr), Paragraph("<b>Power (kW)</b>", s_tbl_hdr),
         Paragraph("<b>M<sub>hw</sub> (kg)</b>", s_tbl_hdr), Paragraph("<b>ESM (kg)</b>", s_tbl_hdr),
         Paragraph("<b>&Delta; vs B1b</b>", s_tbl_hdr)],
        [Paragraph("Early Sortie (6 CM, 2 yr, FSP, St.)", s_tbl_left), Paragraph("<b>B1b: MOXIE (Opt.)</b>", s_tbl_left), Paragraph("45.00", s_tbl_cell), Paragraph("3.33", s_tbl_cell), Paragraph("228", s_tbl_cell), Paragraph("<b>924</b>", s_tbl_cell), Paragraph("Ref", s_tbl_cell)],
        [Paragraph("Early Sortie (6 CM, 2 yr, FSP, St.)", s_tbl_left), Paragraph("B2: Ice + PEM", s_tbl_left), Paragraph("27.58", s_tbl_cell), Paragraph("2.04", s_tbl_cell), Paragraph("579", s_tbl_cell), Paragraph("1,149", s_tbl_cell), Paragraph("+24.3%", s_tbl_cell)],
        [Paragraph("Early Sortie (6 CM, 2 yr, FSP, St.)", s_tbl_left), Paragraph("P2: EFC-Thermolysis", s_tbl_left), Paragraph("14.39", s_tbl_cell), Paragraph("1.07", s_tbl_cell), Paragraph("887", s_tbl_cell), Paragraph("1,252", s_tbl_cell), Paragraph("+35.5%", s_tbl_cell)],
        [Paragraph("Early Sortie (6 CM, 2 yr, FSP, St.)", s_tbl_left), Paragraph("P1: Direct Roasting", s_tbl_left), Paragraph("50.92", s_tbl_cell), Paragraph("3.77", s_tbl_cell), Paragraph("956", s_tbl_cell), Paragraph("2,331", s_tbl_cell), Paragraph("+152.1%", s_tbl_cell)],
        [Paragraph("Colony (100 CM, 5 yr, FSP, St.)", s_tbl_left), Paragraph("B1a: MOXIE (Cons.)", s_tbl_left), Paragraph("100.80", s_tbl_cell), Paragraph("124.48", s_tbl_cell), Paragraph("1,742", s_tbl_cell), Paragraph("26,973", s_tbl_cell), Paragraph("+108.1%", s_tbl_cell)],
        [Paragraph("Colony (100 CM, 5 yr, FSP, St.)", s_tbl_left), Paragraph("B1b: MOXIE (Opt.)", s_tbl_left), Paragraph("45.00", s_tbl_cell), Paragraph("55.57", s_tbl_cell), Paragraph("1,515", s_tbl_cell), Paragraph("12,964", s_tbl_cell), Paragraph("Ref", s_tbl_cell)],
        [Paragraph("Colony (100 CM, 5 yr, FSP, St.)", s_tbl_left), Paragraph("B2: Ice + PEM", s_tbl_left), Paragraph("27.58", s_tbl_cell), Paragraph("34.06", s_tbl_cell), Paragraph("2,162", s_tbl_cell), Paragraph("12,647", s_tbl_cell), Paragraph("&minus;2.4%", s_tbl_cell)],
        [Paragraph("Colony (100 CM, 5 yr, FSP, St.)", s_tbl_left), Paragraph("P1: Direct Roasting", s_tbl_left), Paragraph("50.92", s_tbl_cell), Paragraph("62.88", s_tbl_cell), Paragraph("3,190", s_tbl_cell), Paragraph("37,982", s_tbl_cell), Paragraph("+193.0%", s_tbl_cell)],
        [Paragraph("Colony (100 CM, 5 yr, FSP, St.)", s_tbl_left), Paragraph("<b>P2: EFC-Thermolysis</b>", s_tbl_left), Paragraph("<b>14.39</b>", s_tbl_cell), Paragraph("<b>17.77</b>", s_tbl_cell), Paragraph("3,342", s_tbl_cell), Paragraph("<b>9,113</b>", s_tbl_cell), Paragraph("<b>&minus;29.7%</b>", s_tbl_cell)],
        [Paragraph("Colony (100 CM, 5 yr, FSP, St.)", s_tbl_left), Paragraph("P3a: EFC-H<sub>2</sub>-Bio", s_tbl_left), Paragraph("23.93", s_tbl_cell), Paragraph("29.55", s_tbl_cell), Paragraph("4,030", s_tbl_cell), Paragraph("12,925", s_tbl_cell), Paragraph("&minus;0.3%", s_tbl_cell)],
        [Paragraph("Colony (100 CM, 5 yr, FSP, St.)", s_tbl_left), Paragraph("<b>P3b: EFC-Direct Bio-EC</b>", s_tbl_left), Paragraph("17.69", s_tbl_cell), Paragraph("21.84", s_tbl_cell), Paragraph("3,933", s_tbl_cell), Paragraph("<b>11,449</b>", s_tbl_cell), Paragraph("<b>&minus;11.7%</b>", s_tbl_cell)],
        [Paragraph("Colony (100 CM, 5 yr, FSP, Ag)", s_tbl_left), Paragraph("<b>P2: EFC-Thermolysis</b>", s_tbl_left), Paragraph("<b>7.28</b>", s_tbl_cell), Paragraph("<b>8.99</b>", s_tbl_cell), Paragraph("1,600", s_tbl_cell), Paragraph("<b>5,232</b>", s_tbl_cell), Paragraph("<b>&minus;59.6%</b>", s_tbl_cell)],
        [Paragraph("Colony (100 CM, 5 yr, FSP, Ag)", s_tbl_left), Paragraph("P3a: EFC-H<sub>2</sub>-Bio", s_tbl_left), Paragraph("14.79", s_tbl_cell), Paragraph("18.27", s_tbl_cell), Paragraph("2,593", s_tbl_cell), Paragraph("8,685", s_tbl_cell), Paragraph("&minus;33.0%", s_tbl_cell)],
        [Paragraph("Colony (100 CM, 5 yr, FSP, Ag)", s_tbl_left), Paragraph("<b>P3b: EFC-Direct Bio-EC</b>", s_tbl_left), Paragraph("10.03", s_tbl_cell), Paragraph("12.38", s_tbl_cell), Paragraph("2,213", s_tbl_cell), Paragraph("<b>7,276</b>", s_tbl_cell), Paragraph("<b>&minus;43.9%</b>", s_tbl_cell)],
        [Paragraph("Colony (100 CM, 5 yr, Solar, Ag)", s_tbl_left), Paragraph("B1b: MOXIE (Opt.)", s_tbl_left), Paragraph("45.00", s_tbl_cell), Paragraph("55.57", s_tbl_cell), Paragraph("1,515", s_tbl_cell), Paragraph("22,689", s_tbl_cell), Paragraph("Ref", s_tbl_cell)],
        [Paragraph("Colony (100 CM, 5 yr, Solar, Ag)", s_tbl_left), Paragraph("<b>P2: EFC-Thermolysis</b>", s_tbl_left), Paragraph("<b>10.85</b>", s_tbl_cell), Paragraph("<b>13.39</b>", s_tbl_cell), Paragraph("1,140", s_tbl_cell), Paragraph("<b>8,002</b>", s_tbl_cell), Paragraph("<b>&minus;64.7%</b>", s_tbl_cell)],
    ]
    t2 = Table(t2_data, colWidths=[1.82 * inch, 1.48 * inch, 0.72 * inch, 0.72 * inch, 0.72 * inch, 0.72 * inch, 0.72 * inch])
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), C_NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, C_BG_BOX]),
        ("LINEBELOW", (0, 4), (-1, 4), 0.8, C_NAVY),
        ("LINEBELOW", (0, 11), (-1, 11), 0.8, C_NAVY),
        ("LINEBELOW", (0, 14), (-1, 14), 0.8, C_NAVY),
        ("LINEBELOW", (0, -1), (-1, -1), 1.0, C_NAVY),
        ("GRID", (0, 0), (-1, -1), 0.25, C_LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 2.8), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.8),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(KeepTogether([
        Paragraph("Table 2. Hardened sulfate-aware electrical energy, power, hardware mass, and NASA BVAD ESM across mission archetypes (0.6 wt% ClO<sub>4</sub><sup>&minus;</sup>, 1.3 wt% SO<sub>4</sub><sup>2&minus;</sup>).", s_tbl_cap),
        t2, Spacer(1, 5)
    ]))

    story.append(fig_block(
        "fig3_esm_scaling_breakdown.png", 3,
        "(a) ESM per crewmember vs. settlement size (4&ndash;500 crew, 5-yr FSP, 0.6 wt% ClO<sub>4</sub><sup>&minus;</sup>), marking exact crossovers "
        "(<i>N</i>* = 15.9 standalone P2; <i>N</i>* = 36.8 zero-chlorine P3b vs. MOXIE). (b) 100-crew, 5-year ESM component decomposition.",
        315.0 / 680.0
    ))

    story.append(Paragraph("3.3 2D Dominance Phase Map and the &ldquo;Soil-to-Sky&rdquo; Greenhouse Law", s_h2))
    story.append(Paragraph(
        "Figure 4a confirms that across Mars's observed geochemical range (Phoenix 0.4&ndash;0.6 wt%, Gale Crater 0.5&ndash;1.05 wt%), EFC-Thermolysis (P2) "
        "dominates for bases &ge;16&ndash;25 crew, providing the sole ice-independent, low-ESM alternative to MOXIE at equatorial latitudes. Linking "
        "perchlorate stoichiometry to crop-bed geometry gives the analytical <b>&ldquo;Soil-to-Sky&rdquo; law</b> for the overhead column height "
        "<i>h</i><sub>air</sub> of breathable 0.21-atm O<sub>2</sub> (&rho;<sub>O2</sub> = 0.2793 kg/m<sup>3</sup> at 293 K) released solely by washing "
        "a greenhouse's own floor:", s_body
    ))
    story.append(eq_block("h<sub>air</sub>(w<sub>ClO4</sub>, d<sub>root</sub>) = [ &rho;<sub>reg</sub> &middot; d<sub>root</sub> &middot; w<sub>ClO4</sub> &middot; (2 M<sub>O2</sub> / M<sub>ClO4</sub>) &middot; &eta;<sub>ext</sub> ] / &rho;<sub>O2</sub> &approx; 9.85 m &middot; (w<sub>ClO4</sub> / 1 wt%) &middot; (d<sub>root</sub> / 0.30 m)", "8"))
    story.append(Paragraph(
        "At 0.6 wt% and <i>d</i><sub>root</sub> = 0.30 m (Figure 4b), floor remediation releases <b>5.91 m</b> of breathable 0.21-atm O<sub>2</sub> overhead "
        "(3.94&ndash;9.85 m across Mars's 0.4&ndash;1.0 wt% range; 82.5 kg O<sub>2</sub> or 98.8 CM-days per 50 m<sup>2</sup> farm [24]).", s_body
    ))

    story.append(fig_block(
        "fig4_phase_diagram_soil2sky.png", 4,
        "(a) 2D architectural dominance map across crew size and perchlorate grade (standalone FSP), overlaid with Phoenix and Curiosity SAM sites. "
        "(b) The &ldquo;Soil-to-Sky&rdquo; Self-Pressurizing Greenhouse Law (Eq. 8).",
        315.0 / 680.0
    ))

    story.append(Paragraph("3.4 Probabilistic Monte Carlo Robustness and Sensitivity (N = 10,000)", s_h2))
    story.append(Paragraph(
        "Across 10,000 Monte Carlo trials varying 12 geochemical and architectural parameters (100 crew, 5 yr; Figure 5a), standalone P2 achieves median "
        "<b>11.21 t [90% CI: 7.73&ndash;18.41 t]</b>, beating optimized MOXIE (15.93 t) in <b>92.9%</b> of trials and Ice+PEM (14.11 t) in <b>84.6%</b>; "
        "zero-chlorine P3b achieves 13.88 t (73.7% win rate vs. MOXIE). Under AgDualUse, P2 (5.92 t [4.57&ndash;8.42 t]), P3b (8.19 t), and P3a (9.77 t) "
        "beat both MOXIE and Ice+PEM in <b>100.0%</b> of trials, while P1 (38.53 t) wins 0.0%. Spearman sensitivity (Figure 5b) confirms perchlorate grade "
        "(&rho; = &minus;0.625), MOXIE efficiency (&rho; = &minus;0.487), MVR drying work (&rho; = +0.313), residual soil moisture (&rho; = +0.265), and "
        "<i>L</i>/<i>S</i> (&rho; = +0.217) dominate performance, while excavation work (&rho; = +0.081) is secondary.", s_body
    ))

    story.append(fig_block(
        "fig5_montecarlo_sensitivity.png", 5,
        "(a) 10,000-trial Monte Carlo ESM uncertainty distributions (100 crew, 5 yr) with win probabilities <i>P</i>(ESM &lt; ESM<sub>MOXIE-O</sub>). "
        "(b) Global Spearman rank-correlation tornado plot for standalone ESM<sub>P2</sub>/ESM<sub>MOXIE</sub>.",
        315.0 / 680.0
    ))

    # --- SECTION 4 ---
    story.append(Paragraph("4. Discussion: Safety, Full-Atmosphere Synergy, and Roadmap", s_h1))
    story.append(Paragraph("4.1 Chlorine Safety, Supercooling Mitigation, and Full 0.60-Bar Habitat Atmospheres", s_h2))
    story.append(Paragraph(
        "Because Ca-stabilized P2 retains trace Cl<sub>2</sub>/HCl (6.7 g/kg O<sub>2</sub> requiring alkaline polishing and halogen sensors), P2 is optimal "
        "for <b>MAV LOX propellant</b> and bulk dome pressurization, whereas zero-chlorine ambient P3a/P3b (using self-regenerating whole-cell bioreactors) "
        "are ideal for direct breathing air and habitat greywater oxidation. Terminating EFC at 40 wt% (222.3 K) for P2 and 22 wt% (259 K) for P3a/P3b "
        "inside seeded scraped-surface heat exchangers avoids glass transitions [5] while crystallizing &gt;90% of ice above 269 K.", s_body
    ))
    story.append(Paragraph(
        "For fire-safe shirt-sleeve domes (0.60 bar total at 293 K: 0.21 bar O<sub>2</sub> [&rho; = 0.2757 kg/m<sup>3</sup>] + 0.39 bar N<sub>2</sub>/Ar "
        "[&rho; = 0.5296 kg/m<sup>3</sup>]), harvesting inert N<sub>2</sub>/Ar from Mars's 6 mbar air (~4.5% N<sub>2</sub>+Ar) via CO<sub>2</sub>-freeze "
        "cryoseparation costs ~14.5 MJ<sub>e</sub>/kg (7.68 MJ<sub>e</sub>/m<sup>3</sup>). Pairing N<sub>2</sub>/Ar cryoseparation with P2 lowers total "
        "full-atmosphere pressurization energy from <b>20.09 MJ<sub>e</sub>/m<sup>3</sup></b> (MOXIE Opt. + N<sub>2</sub>/Ar) to <b>11.48 MJ<sub>e</sub>/m<sup>3</sup> "
        "(&minus;42.9% standalone)</b> and <b>9.62 MJ<sub>e</sub>/m<sup>3</sup> (&minus;52.1% AgDualUse; &minus;48.4% for P3b)</b>&mdash;revealing that once "
        "perchlorates solve O<sub>2</sub>, inert buffer-gas harvesting becomes the remaining ~70&ndash;80% pressurization load.", s_body
    ))
    story.append(Paragraph("4.2 Phased Martian Deployment Roadmap", s_h2))
    story.append(Paragraph("&bull; <b>Phase I (<i>N</i> &le; 12):</b> Deploy optimized MOXIE (B1b) alongside a ~50 kg equatorial EFC-wash pilot validating 3-phase ice/meridianiite separation, Ca-stabilization, and crop growth.", s_bullet))
    story.append(Paragraph("&bull; <b>Phase II (<i>N</i> = 15&ndash;50):</b> Commission dual-use P2 and high-TRL P3a units to remediate 50 m<sup>2</sup>/CM crop beds while self-pressurizing overhead domes via Eq. 8.", s_bullet))
    story.append(Paragraph("&bull; <b>Phase III (<i>N</i> &ge; 100):</b> Scale P2 (MAV LOX + dome expansion) and P3b (zero-chlorine breathing O<sub>2</sub>), saving 30&ndash;60% ESM without polar ice dependence.", s_bullet))

    # --- SECTION 5 ---
    story.append(Paragraph("5. Conclusions", s_h1))
    story.append(Paragraph(
        "Martian regolith perchlorates represent Mars's most thermodynamically favorable, globally accessible oxygen reservoir when decoupled from basaltic "
        "thermal dilution via Mars-native <b>Three-Phase Fractional Eutectic Freeze Concentration</b>. Removing 97.4% of closed-loop wash water at 270.6 K "
        "average while precipitating co-leached sulfates as meridianiite fertilizer cuts concentration energy 43&times;, enabling Ca-stabilized exothermic "
        "thermolysis (P2: 7.3&ndash;14.4 MJ<sub>e</sub>/kg) and zero-chlorine whole-cell bio-electrochemical reduction (P3b: 10.0&ndash;17.7 MJ<sub>e</sub>/kg). "
        "Beyond <i>N</i>* = 15.9 crew standalone (<i>N</i>* = 2&ndash;5 crew dual-use), cryo-concentrated cascades cut ESM by 30&ndash;60% vs. optimized MOXIE "
        "(92.9&ndash;100% Monte Carlo win probability), cut full 0.60-bar dome pressurization energy by 43&ndash;52%, and self-pressurize a 5.91 m tall "
        "breathable greenhouse directly above every remediated agricultural bed.", s_body
    ))

    # --- APPENDIX TABLE 3 ---
    story.append(Paragraph("Appendix A. Baseline Model Parameters and Monte Carlo Distributions", s_h1))
    t3_data = [
        [Paragraph("<b>Parameter</b>", s_tbl_hdr), Paragraph("<b>Symbol</b>", s_tbl_hdr),
         Paragraph("<b>Baseline</b>", s_tbl_hdr), Paragraph("<b>MC Distribution</b>", s_tbl_hdr),
         Paragraph("<b>Primary Source / Basis</b>", s_tbl_hdr)],
        [Paragraph("Regolith perchlorate grade", s_tbl_left), Paragraph("w<sub>ClO4</sub>", s_tbl_cell), Paragraph("0.60 wt%", s_tbl_cell), Paragraph("Tri(0.35, 0.60, 1.10)%", s_tbl_cell), Paragraph("Phoenix [1,4] &amp; SAM [3,7]", s_tbl_left)],
        [Paragraph("Soluble soil sulfate", s_tbl_left), Paragraph("w<sub>SO4</sub>", s_tbl_cell), Paragraph("1.30 wt%", s_tbl_cell), Paragraph("Fixed fractional cut", s_tbl_cell), Paragraph("Phoenix WCL [25]", s_tbl_left)],
        [Paragraph("Incoming regolith temp.", s_tbl_left), Paragraph("T<sub>reg</sub>", s_tbl_cell), Paragraph("215 K", s_tbl_cell), Paragraph("U(195, 245) K", s_tbl_cell), Paragraph("Mars mid/eq. diurnal mean", s_tbl_left)],
        [Paragraph("Excavation specific energy", s_tbl_left), Paragraph("e<sub>excav</sub>", s_tbl_cell), Paragraph("5.4 kJ/kg", s_tbl_cell), Paragraph("Tri(1.0, 5.4, 14.0)", s_tbl_cell), Paragraph("NASA RASSOR/IPEx (1.5 Wh/kg)", s_tbl_left)],
        [Paragraph("Counter-current wash ratio", s_tbl_left), Paragraph("L/S", s_tbl_cell), Paragraph("0.40 kg/kg", s_tbl_cell), Paragraph("U(0.25, 0.65)", s_tbl_cell), Paragraph("2-stage basalt pore-vol. wash", s_tbl_left)],
        [Paragraph("EFC 2nd-law HP efficiency", s_tbl_left), Paragraph("&eta;<sub>II</sub>", s_tbl_cell), Paragraph("0.42", s_tbl_cell), Paragraph("U(0.32, 0.52)", s_tbl_cell), Paragraph("Industrial SSHE (&Delta;T<sub>pinch</sub>=14 K)", s_tbl_left)],
        [Paragraph("Residual wet soil moisture", s_tbl_left), Paragraph("w<sub>res</sub>", s_tbl_cell), Paragraph("6.0 wt%", s_tbl_cell), Paragraph("U(4.0, 10.0)%", s_tbl_cell), Paragraph("Centrifuge-dewatered sand", s_tbl_left)],
        [Paragraph("MVR drying specific work", s_tbl_left), Paragraph("e<sub>MVR</sub>", s_tbl_cell), Paragraph("0.45 MJ<sub>e</sub>/kg", s_tbl_cell), Paragraph("U(0.30, 0.75)", s_tbl_cell), Paragraph("Mechanical vapor recompression", s_tbl_left)],
        [Paragraph("Direct Bio-EC cell voltage", s_tbl_left), Paragraph("V<sub>BioEC</sub>", s_tbl_cell), Paragraph("0.85 V", s_tbl_cell), Paragraph("Tri(0.55, 0.85, 1.30) V", s_tbl_cell), Paragraph("E&deg;<sub>cell</sub>=&minus;0.066 V + overpot.", s_tbl_left)],
        [Paragraph("Optimized MOXIE energy", s_tbl_left), Paragraph("e<sub>MOXIE</sub>", s_tbl_cell), Paragraph("12.5 kWh/kg", s_tbl_cell), Paragraph("Tri(10.0, 12.5, 18.0)", s_tbl_cell), Paragraph("200&times; MAV-scale [11,12]", s_tbl_left)],
        [Paragraph("Subsurface ice mining work", s_tbl_left), Paragraph("e<sub>ice</sub>", s_tbl_cell), Paragraph("3.2 MJ<sub>e</sub>/kg", s_tbl_cell), Paragraph("Tri(1.8, 3.2, 6.5)", s_tbl_cell), Paragraph("1&ndash;3 m ice extraction [13,14]", s_tbl_left)],
        [Paragraph("Surface power mass penalty", s_tbl_left), Paragraph("P<sub>eq</sub>", s_tbl_cell), Paragraph("175 kg/kW<sub>e</sub>", s_tbl_cell), Paragraph("Tri(130, 175, 350)", s_tbl_cell), Paragraph("NASA FSP / Solar BVAD [21]", s_tbl_left)],
    ]
    t3 = Table(t3_data, colWidths=[1.65 * inch, 0.65 * inch, 0.85 * inch, 1.50 * inch, 2.25 * inch])
    t3.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), C_NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, C_BG_BOX]),
        ("LINEBELOW", (0, -1), (-1, -1), 1.0, C_NAVY),
        ("GRID", (0, 0), (-1, -1), 0.25, C_LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(KeepTogether([
        Paragraph("Table 3. Complete baseline parameters and Monte Carlo sampling distributions (<i>N</i> = 10,000 trials).", s_tbl_cap),
        t3, Spacer(1, 5)
    ]))

    # --- ELSEVIER MANDATORY STATEMENTS ---
    story.append(Paragraph("<b>CRediT Authorship Contribution Statement:</b> <b>Joshua Wu:</b> Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Writing &ndash; original draft, Writing &ndash; review &amp; editing, Visualization.", s_decl))
    story.append(Paragraph("<b>Declaration of Competing Interest:</b> The author declares no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper. <b>Funding:</b> This research received no specific grant from public, commercial, or not-for-profit funding agencies.", s_decl))
    story.append(Paragraph("<b>Data and Code Availability:</b> All verification scripts (<font face='Courier' size='7.8'>code/thermodynamics_verify.py</font>, <font face='Courier' size='7.8'>code/hardening_analysis.py</font>), the coupled ESM/Monte Carlo engine (<font face='Courier' size='7.8'>code/mars_perchlorate_model.py</font>), datasets (<font face='Courier' size='7.8'>data/</font>), and figure generators (<font face='Courier' size='7.8'>code/generate_figures.py</font>) are openly archived at https://github.com/joshuawu-mdphd/mars-perchlorate-o2-cascade and permanently preserved on Zenodo (https://doi.org/10.5281/zenodo.25085499).", s_decl))
    story.append(Paragraph("<b>Declaration of generative AI and AI-assisted technologies in the manuscript preparation process:</b> During the preparation of this work the author used Google Antigravity (Gemini-based AI coding and research assistant) in order to assist with Python simulation scripting, thermodynamic cross-checking, figure generation, and manuscript language refinement. After using this tool/service, the author reviewed and edited the content as needed and takes full responsibility for the content of the published article.", s_decl))

    # --- REFERENCES (27 Verified DOIs) ---
    story.append(Paragraph("References", s_h1))
    with open(os.path.join(MS_DIR, "references_verified.json")) as f:
        refs = json.load(f)
    for idx, r in enumerate(refs, 1):
        doi_str = f" https://doi.org/{r['doi']}" if r.get("doi") else ""
        auth = r["authors"]
        if auth.count(".,") >= 5:
            parts = auth.split("., ")
            auth = "., ".join(parts[:3]) + "., et al."
        vol_str = f", {r['volume']}" if r.get("volume") and r["volume"] not in r["journal"] else ""
        line = f"[{idx}] {auth} ({r['year']}). {r['title']}. <i>{r['journal']}</i>{vol_str}, {r['pages']}.{doi_str}"
        story.append(Paragraph(line, s_ref))

    doc.build(story, onFirstPage=draw_header_footer, onLaterPages=draw_header_footer)
    print(f"Built Hardened Elsevier PDF: {PDF_OUT}")

    # Clear old preview PNGs & render fresh ones
    for fn in os.listdir(PAGE_PREVIEW_DIR):
        if fn.endswith(".png"):
            os.remove(os.path.join(PAGE_PREVIEW_DIR, fn))
    pdf = pdfium.PdfDocument(PDF_OUT)
    n_pages = len(pdf)
    print(f"Total PDF pages: {n_pages}")
    for i in range(n_pages):
        bmp = pdf[i].render(scale=2.0)
        bmp.to_pil().save(os.path.join(PAGE_PREVIEW_DIR, f"page_{i+1:02d}.png"))
    pdf.close()


if __name__ == "__main__":
    build_pdf()
