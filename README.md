# The Cryo-Concentrated Perchlorate-to-Oxygen Cascade on Mars

**Coupled Thermodynamics, Equivalent System Mass Crossover Regimes, and Dual-Use Agricultural Remediation**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25085499.svg)](https://doi.org/10.5281/zenodo.25085499)
[![License: MIT](https://img.shields.io/badge/Code_License-MIT-blue.svg)](LICENSE)
[![Data License: CC BY 4.0](https://img.shields.io/badge/Data_%26_Figures-CC_BY_4.0-green.svg)](LICENSE)

This repository contains the complete reproducible thermodynamic verification code, Three-Phase Fractional Eutectic Freeze Concentration (EFC) phase-equilibrium solver, NASA BVAD Equivalent System Mass (ESM) trade-study model, 10,000-trial Monte Carlo & Spearman sensitivity engine, vector figure generators, and *Acta Astronautica* (`elsarticle`) manuscript source.

---

## Key Quantitative Findings
- **Thermal Dilution Trap (`P1`):** Naive direct bulk Martian regolith roasting requires **50.9 MJₑ/kg O₂**, co-evolves **102 g Cl₂/HCl per kg O₂**, and yields **38.0 t ESM** at 100 crew (5 yr, FSP)—2.9× worse than optimized MOXIE.
- **Mars-Native Three-Phase Fractional EFC:** Freezes out **97.4% of wash water** as floating pure ice ($\rho = 0.917\text{ g/cm}^3$) at $\bar{T}_f = 270.6\text{ K}$ ($\text{COP}_{\text{eff}} = 6.17$; liquidus fit $R^2 = 0.99992$, $\text{RMSE} = 0.22\text{ K}$ vs. Pestova 2005 / Toner 2014) while precipitating co-leached Martian sulfates (1.3 wt% $\text{SO}_4^{2-}$) as dense meridianiite ($\text{MgSO}_4 \cdot 11\text{H}_2\text{O}$, $9.64\text{ kg/kg O}_2$, $\rho = 1.51\text{ g/cm}^3$) near 269 K—cutting brine concentration energy **43×** vs. naive evaporation.
- **Sub-Water-Electrolysis Energy & Zero-Chlorine Bio-EC:** Ca-stabilized exothermic thermolysis (`P2`) requires **7.3–14.4 MJₑ/kg O₂**; ambient self-regenerating whole-cell PcrAB/Cld bio-electrochemical reduction (`P3b`, $E^\circ_{\text{cell}} = -0.066\text{ V}$) requires **10.0–17.7 MJₑ/kg O₂** with **zero Cl₂/HCl evolution**.
- **Exact ESM Crossovers & Monte Carlo Robustness:** Optimized MOXIE wins early 4–12 crew sorties; standalone `P2` beats Ice+PEM at **$N^* = 8.5$ crew** and optimized MOXIE at **$N^* = 15.9$ crew** ($N^* = 36.8$ for zero-chlorine `P3b`), cutting 100-crew ESM by **29.7% standalone** (9.11 t vs. 12.96 t; **92.9%** MC win rate) and **59.6%** (5.23 t; **100.0%** MC win rate) under dual-use agricultural remediation.
- **Soil-to-Sky Self-Pressurizing Greenhouses:** Detoxifying a 0.30 m agricultural rooting bed at Mars's 0.6 wt% $\text{ClO}_4^-$ baseline releases enough $\text{O}_2$ to fill a **5.91 m tall breathable 0.21-atm $\text{O}_2$ dome** overhead (82.5 kg $\text{O}_2$ per 50 m² farm) and cuts full 0.60-bar ($\text{O}_2 + \text{N}_2/\text{Ar}$) dome pressurization energy by **43–52%**.

---

## Repository Structure
```text
mars-perchlorate-o2/
├── code/
│   ├── thermodynamics_verify.py   # NIST/NBS reaction enthalpies, dG, E0_cell & Soil-to-Sky check
│   ├── hardening_analysis.py      # Liquidus R^2/RMSE, sulfate EFC, Cld kinetics & 0.60-bar buffer gas
│   ├── mars_perchlorate_model.py  # Coupled 7-architecture EFC/ESM model + 10,000-trial Monte Carlo
│   ├── generate_figures.py        # Publication vector PDF + 300-DPI PNG figures (Fig 1-5 + Graphical Abstract)
│   └── build_manuscript_pdf.py    # Typeset 10-page Elsevier-compliant PDF compiler
├── data/                          # Exported CSV, JSON, and compressed NPZ simulation outputs
├── figures/                       # Vector PDF & 300-DPI PNG figures + Graphical Abstract
├── manuscript/
│   ├── manuscript.tex             # Official Elsevier Acta Astronautica (elsarticle) LaTeX source
│   ├── references.bib             # 27 verified peer-reviewed BibTeX entries with DOIs
│   ├── Mars_Perchlorate_O2_Cascade_Manuscript.pdf  # Compiled 10-page preprint PDF
│   ├── manuscript.md              # Synchronized Markdown draft
│   └── peer_review_audit.md       # Pre-submission adversarial peer review & resolution log
├── submission_acta_astronautica/
│   ├── Highlights.txt             # Verified <=85-char Elsevier Highlights
│   ├── Cover_Letter_Acta_Astronautica.md
│   └── SUBMISSION_CHECKLIST.md
├── CITATION.cff
└── LICENSE
```

---

## One-Command Reproduction
Requires Python 3.10+ (or `uv`):
```bash
uv run --with numpy --with scipy --with pandas python code/thermodynamics_verify.py
uv run --with numpy python code/hardening_analysis.py
uv run --with numpy --with scipy --with pandas python code/mars_perchlorate_model.py
uv run --with numpy --with pandas --with reportlab --with pillow --with pypdfium2 python code/generate_figures.py
uv run --with reportlab --with pillow --with pypdfium2 python code/build_manuscript_pdf.py
```

## Citation
If you use this model or dataset, please cite `CITATION.cff` (and update with the Zenodo / *Acta Astronautica* DOI upon release).
