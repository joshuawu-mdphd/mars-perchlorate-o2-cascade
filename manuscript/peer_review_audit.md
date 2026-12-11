# Pre-Submission Adversarial Peer Review & Resolution Audit Log

This document records six high-scrutiny critiques raised during pre-submission review for *Acta Astronautica* (Elsevier) and documents the exact quantitative resolutions implemented in v2.0 of the model, figures, and manuscript.

---

### Critique 1 — Co-Leached Martian Sulfates (MgSO₄ / CaSO₄) During Aqueous Washing
- **Reviewer Concern:** Phoenix WCL detected 1.3 ± 0.5 wt% soluble SO₄²⁻ (Kounaves et al., 2010)—over double the perchlorate concentration. Washing regolith in Stage 1 will inevitably co-leach ~4 kg MgSO₄ per kg O₂, potentially fouling the MVR evaporator or competing in bioreactors.
- **Resolution (Implemented in v2.0 Model & Text):** Modeled three-phase **Fractional Eutectic Freeze Concentration** exploiting the large eutectic separation between MgSO₄·11H₂O (meridianiite, $T_e = 269.3\text{ K}$, $\rho = 1.51\text{ g/cm}^3$) and 3:2 Ca/Mg(ClO₄)₂ ($T_e \approx 199\text{--}206\text{ K}$, liquid brine $\rho \approx 1.32\text{ g/cm}^3$) alongside floating pure ice ($\rho = 0.917\text{ g/cm}^3$). Gravitational stratification precipitates 9.64 kg meridianiite/kg O₂ (essential Mg/S greenhouse fertilizer + 6.00 kg crystal H₂O) prior to deep perchlorate concentration. Explicitly added fractional separation work (+0.35 MJₑ/kg AgDualUse; +0.85 MJₑ/kg Standalone) directly into `mars_perchlorate_model.py`. Result: 100-crew standalone `P2` shifts minimally from 8.90 t to 9.11 t (−29.7% vs. MOXIE; 92.9% MC win rate).

### Critique 2 — Liquidus Fit Validation Against Experimental Eutectic Data
- **Reviewer Concern:** Eq. (5) presents a cubic freezing-point depression polynomial without reporting goodness-of-fit against experimental phase-diagram data.
- **Resolution (Implemented in `hardening_analysis.py` & Section 2.3):** Validated Eq. (5) against weighted 3:2 Ca(ClO₄)₂:Mg(ClO₄)₂ experimental phase points from Pestova et al. (2005) and Toner et al. (2014) across 0–47 wt%: **$R^2 = 0.99992$, $\text{RMSE} = 0.22\text{ K}$, $\max |\text{error}| = 0.41\text{ K}$**. Experimental data markers added to Figure 2a.

### Critique 3 — Chlorite Dismutase (Cld) Enzyme Lifetime & First-Principles Bioreactor Sizing
- **Reviewer Concern:** Purified heme-dependent Cld irreversibly inactivates after ~17,000 turnovers (Streit & DuBois, 2008). Does enzyme replacement ruin `P3a`/`P3b` ESM? And is the assumed pressurized volume physically derived from kinetics?
- **Resolution (Implemented in `hardening_analysis.py` & Section 2.2/4.1):** Explicitly calculated that an Earth-resupplied **cell-free** Cld cartridge would consume 51.5 g protein/kg O₂ (9.03 t over 5 yr at 100 crew), proving cell-free cartridges unviable and demonstrating why Martian biocatalytic systems MUST deploy **in-situ self-regenerating immobilized whole-cell / recombinant bioreactors**. At $k_{\text{cat}} = 7{,}500\text{ s}^{-1}$ (5% $V_{\max}$), steady-state active Cld inventory at 2.5 kg O₂/h is just 0.81 g protein, and conservative whole-cell volumetric productivity ($0.5\text{--}1.8\text{ g O}_2/(\text{L}\cdot\text{h})$) yields reactor liquid volumes of 0.69–2.50 m³ (mid 1.25 m³), independently validating our BVAD volume allocation.

### Critique 4 — Overstated Full-Atmosphere Habitat Pressurization Savings
- **Reviewer Concern:** v1.0 stated in Section 4.2 that pairing perchlorate O₂ with atmospheric N₂/Ar cryoseparation cuts total habitat-pressurization power by ">65%," without showing the N₂/Ar energy budget.
- **Resolution (Corrected in `hardening_analysis.py` & Section 4.2):** Performed full mass-energy balance for a fire-safe 0.60-bar shirt-sleeve atmosphere (0.21 bar O₂ + 0.39 bar N₂/Ar at 293 K; $\rho_{\text{O}_2} = 0.2757\text{ kg/m}^3$, $\rho_{\text{buf}} = 0.5296\text{ kg/m}^3$; N₂/Ar cryoseparation from 6 mbar Mars air $\approx 14.5\text{ MJ}_e/\text{kg} = 7.68\text{ MJ}_e/\text{m}^3$). Exact total energy drops from **20.09 MJₑ/m³** (MOXIE Opt. + N₂/Ar) to **11.48 MJₑ/m³** (`P2` St., **−42.9%**) and **9.62 MJₑ/m³** (`P2` AgDualUse, **−52.1%**). Updated text to exact 43–52% range and highlighted that N₂/Ar harvesting becomes the remaining bottleneck once O₂ is solved.

### Critique 5 — Salt Purge & Closed Water Loop Mass Closure
- **Reviewer Concern:** Explicitly state the fate of chloride end-products and net water make-up.
- **Resolution (Added to Section 2.3 & 4.2):** Per 1.0 kg O₂, `P2` yields 0.82 kg anhydrous CaCl₂/MgCl₂ (usable as Martian road dust-suppressant / concrete desiccant) plus 9.64 kg meridianiite Mg/S fertilizer; in `AgDualUse`, residual 6 wt% soil moisture and meridianiite crystal water return directly to closed-loop greenhouse transpiration/dehumidification (<0.5% net water make-up).

### Critique 6 — Elsevier (*Acta Astronautica*) Authorship, Highlights & `elsarticle` Compliance
- **Reviewer Concern:** Elsevier prohibits listing AI tools as co-authors, requires a standardized Generative AI Declaration immediately before References, enforces a strict **85-character-per-bullet** limit on Highlights (uploaded as a separate file), and expects `elsarticle` LaTeX formatting.
- **Resolution (Implemented in v2.0 Submission Bundle):**
  - Sole author listed as **Joshua Wu** (Independent Researcher); AI removed from author byline.
  - Added exact Elsevier-templated **Declaration of generative AI and AI-assisted technologies in the manuscript preparation process** before References.
  - Reformatted `manuscript.tex` to official Elsevier `\documentclass[preprint,12pt]{elsarticle}` (with `elsarticle-num` bibliography).
  - Verified all 5 Highlights bullets in `Highlights.txt` are strictly **≤85 characters** (programmatically asserted!).
  - Generated standalone **Graphical Abstract** (`graphical_abstract.pdf/.png`), **Cover Letter** (`cover_letter.md`), and **Zenodo/GitHub `README.md` + `LICENSE`**.
