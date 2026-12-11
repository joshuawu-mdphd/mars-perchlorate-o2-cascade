"""
Coupled Thermodynamic, Eutectic Freeze-Concentration (EFC), and NASA BVAD
Equivalent System Mass (ESM) Model for the Martian Perchlorate-to-Oxygen Cascade.

v2.0 - Audited & refined with:
  1. Realistic minimum fixed-mass floors for solid-handling robotics & process skids
     (capturing authentic early-mission MOXIE advantage vs. settlement-scale crossover).
  2. Optimal thermal dispatch: FSP low-grade waste heat (<=400 K) serves regolith warming
     and EFC ice melting first; any residual EFC melt load uses a vapor-compression heat
     pump (realistic dT_pinch = 14 K + SSHE scraper/centrifuge aux work -> COP_eff ~ 6.4),
     never suboptimal 1:1 resistive heating.
  3. Clean distinction between:
     - Standalone Bulk O2 Production (no agricultural cost sharing; residual soil dried via MVR)
     - Dual-Use Agricultural Dome Integration (marginal ESM of adding EFC + O2 recovery onto
       a mandatory Martian greenhouse soil-washing plant, plus Soil-to-Sky pressurization metrics).
  4. Fast exact Gauss-Legendre quadrature for EFC freezing-point depression integration
     enabling 10,000-trial Monte Carlo uncertainty & Spearman sensitivity analysis.
"""

import json
import os
from dataclasses import dataclass
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

# =============================================================================
# 1. PHYSICAL & THERMODYNAMIC CONSTANTS (NIST / CODATA / NASA BVAD)
# =============================================================================
R_GAS = 8.314462618        # J/(mol K)
F_FARADAY = 96485.33212    # C/mol
M_O2 = 31.9988e-3          # kg/mol
M_H2O = 18.01528e-3        # kg/mol
M_CLO4 = 99.451e-3         # kg/mol
M_CA_CLO4_2 = 238.98e-3    # kg/mol
M_MG_CLO4_2 = 223.206e-3   # kg/mol
M_CL2 = 70.906e-3          # kg/mol
M_CAO = 56.0774e-3         # kg/mol

# Stoichiometric O2 mass per kg of ClO4- ion: ClO4- -> Cl- + 2 O2
O2_PER_CLO4 = (2.0 * M_O2) / M_CLO4  # 0.64351 kg O2 / kg ClO4-

# Mars 3:2 Ca(ClO4)2 : Mg(ClO4)2 parent-salt mixture (Kounaves et al., 2014)
F_CA_SALT = 0.60
F_MG_SALT = 0.40
M_SALT_PER_CLO4 = (
    F_CA_SALT * (M_CA_CLO4_2 / (2.0 * M_CLO4))
    + F_MG_SALT * (M_MG_CLO4_2 / (2.0 * M_CLO4))
)  # 1.1698 kg anhydrous salt / kg ClO4-

# Latent heats & specific heats (MJ/kg and MJ/(kg K))
L_FUS_H2O = 0.3335         # MJ/kg
L_VAP_H2O = 2.257          # MJ/kg
CP_REG = 0.78e-3           # MJ/(kg K) Martian basaltic regolith
CP_SALT = 1.05e-3          # MJ/(kg K) perchlorate salt
RHO_REG = 1500.0           # kg/m3 bulk Martian regolith density
SIGMA_SB = 5.670374419e-8  # W/(m2 K4)

# Standard reaction enthalpies (MJ/kg O2, NIST/NBS)
DH_CA_DECOMP = -0.461      # Ca(ClO4)2 -> CaCl2 + 4 O2 (-59.0 kJ/mol)
DH_MG_DECOMP = -0.568      # Mg(ClO4)2 -> MgCl2 + 4 O2 (-72.7 kJ/mol)
DH_THERMOLYSIS_MIX = F_CA_SALT * DH_CA_DECOMP + F_MG_SALT * DH_MG_DECOMP  # -0.504 MJ/kg O2

# Human & agricultural baselines (Ewert et al., 2022 NASA BVAD; Wheeler, 2017)
O2_PER_CM_DAY = 0.835      # kg O2 / (CM * day)
O2_LEAK_FACTOR = 1.15      # 15% habitat leakage / EVA margin
CROP_AREA_PER_CM = 50.0    # m2 / CM for 100% caloric food supply (Wheeler, 2017)
ROOT_DEPTH = 0.30          # m agricultural soil bed depth
DAYS_PER_YEAR = 365.25
MJ_PER_KWH = 3.6

# Precompute 24-point Gauss-Legendre nodes/weights on [0, 1]
_GL_X, _GL_W = np.polynomial.legendre.leggauss(24)
_GL_U = 0.5 * (_GL_X + 1.0)
_GL_WT = 0.5 * _GL_W


# =============================================================================
# 2. EUTECTIC FREEZE-CONCENTRATION PHASE EQUILIBRIUM (Toner et al., 2014)
# =============================================================================
def freezing_point_perchlorate_mix(w_salt):
    """
    Liquidus freezing temperature T_f(w_salt) in Kelvin for 3:2 Ca(ClO4)2:Mg(ClO4)2
    aqueous brine vs. total salt mass fraction w_salt in [0, 0.48].
    Calibrated to Pestova et al. / Toner et al. (2014) phase equilibria:
      w = 0.00 -> 273.15 K | w = 0.10 -> 269.4 K | w = 0.20 -> 261.2 K
      w = 0.30 -> 246.2 K  | w = 0.40 -> 222.3 K | w = 0.47 -> 199.0 K (near eutectic)
    """
    w = np.clip(w_salt, 0.0, 0.48)
    dT = 22.0 * w + 115.0 * (w ** 2) + 370.0 * (w ** 3)
    return 273.15 - dT


def compute_efc_stage_thermodynamics(
    w_init: float,
    w_target: float,
    m_salt_per_kg_o2: float,
    eta_second_law: float = 0.42,
    dT_pinch: float = 14.0,
    T_mars_sky: float = 200.0,
    e_sshe_aux_per_kg_ice: float = 0.006,  # 6 kJ/kg ice scraped-surface crystallizer & wash-column work
):
    """
    Exact Gauss-Legendre integration of incremental freeze-concentration from w_init -> w_target.
    """
    m_w0 = m_salt_per_kg_o2 * (1.0 - w_init) / w_init
    m_wf = m_salt_per_kg_o2 * (1.0 - w_target) / w_target
    m_ice = max(0.0, m_w0 - m_wf)
    if m_ice <= 1e-9:
        return {
            "m_w0": m_w0, "m_wf": m_wf, "m_ice": 0.0,
            "T_f_avg": 273.15, "T_f_min": 273.15,
            "Q_freeze_MJ": 0.0, "W_hp_MJ": 0.0, "W_aux_MJ": 0.0, "COP_eff": 10.0,
            "water_removed_frac": 0.0, "rad_area_m2_per_kgh": 0.0,
        }

    m_frozen = _GL_U * m_ice
    m_w_rem = m_w0 - m_frozen
    w_arr = m_salt_per_kg_o2 / (m_salt_per_kg_o2 + m_w_rem)
    Tf_arr = freezing_point_perchlorate_mix(w_arr)

    T_melt = 273.15
    dT_lift = (T_melt - Tf_arr) + dT_pinch
    cop_arr = eta_second_law * (T_melt / dT_lift)
    dW_dm = L_FUS_H2O / cop_arr

    W_hp_MJ = float(np.sum(_GL_WT * dW_dm) * m_ice)
    W_aux_MJ = float(m_ice * e_sshe_aux_per_kg_ice)
    T_f_avg = float(np.sum(_GL_WT * Tf_arr))
    T_f_min = float(freezing_point_perchlorate_mix(w_target))
    Q_freeze_MJ = float(m_ice * L_FUS_H2O)
    COP_eff = Q_freeze_MJ / (W_hp_MJ + W_aux_MJ)

    # Passive radiative rejection flux at T_rad = T_f_avg - 7 K (emissivity 0.90)
    T_rad = T_f_avg - 7.0
    q_rad_W_m2 = 0.90 * SIGMA_SB * (T_rad**4 - T_mars_sky**4) + 0.8 * max(0.0, T_rad - 210.0)
    rad_area_m2_per_kgh = (Q_freeze_MJ * 1e6 / 3600.0) / max(q_rad_W_m2, 20.0)

    return {
        "m_w0": float(m_w0),
        "m_wf": float(m_wf),
        "m_ice": float(m_ice),
        "T_f_avg": T_f_avg,
        "T_f_min": T_f_min,
        "Q_freeze_MJ": Q_freeze_MJ,
        "W_hp_MJ": W_hp_MJ,
        "W_aux_MJ": W_aux_MJ,
        "COP_eff": float(COP_eff),
        "water_removed_frac": float(m_ice / m_w0),
        "rad_area_m2_per_kgh": float(rad_area_m2_per_kgh),
    }


# =============================================================================
# 3. SYSTEM MODEL PARAMETERS
# =============================================================================
@dataclass
class SystemParams:
    # Martian geochemistry & environment
    w_clo4: float = 0.006          # 0.6 wt% ClO4- baseline (Phoenix 0.4-0.6%, Curiosity 0.5-1.05%)
    T_mars_reg: float = 215.0      # K incoming regolith temperature
    T_mars_sky: float = 200.0      # K effective Martian sky radiative sink temperature

    # Excavation & mechanical handling
    e_excav_MJ_kg: float = 0.0054  # 1.5 Wh/kg regolith (NASA RASSOR/IPEx range 0.25-3.5 Wh/kg)
    e_pump_MJ_kg_sol: float = 0.0022 # slurry pumping & centrifuge filtration work

    # Leaching & EFC parameters
    ls_ratio: float = 0.40         # kg wash water / kg regolith (2-stage counter-current)
    eta_leach: float = 0.96        # 96% perchlorate extraction
    w_efc_target: float = 0.40     # 40 wt% salt target after EFC (T_f = 222.3 K)
    eta_hp_II: float = 0.42        # heat pump 2nd-law efficiency
    dT_pinch: float = 14.0         # total evaporator + condenser pinch (K)
    eta_reg_rec: float = 0.50      # counter-current slurry/soil sensible heat recuperation
    w_res_soil: float = 0.06       # 6 wt% residual moisture in centrifuged soil
    mvr_evap_MJ_kg_w: float = 0.45 # Mechanical Vapor Recompression electrical energy (MJ_e/kg H2O)

    # Thermal decomposition (P1 & P2)
    T_roast_P1: float = 723.15     # 450 C direct bulk regolith roasting
    eta_solid_rec_P1: float = 0.65 # 65% solid-solid heat recovery in kiln
    f_cl2_P1: float = 0.45         # fraction of Mg(ClO4)2 yielding Cl2/HCl in bulk soil
    T_decomp_P2: float = 743.15    # 470 C Ca-stabilized salt decomposition
    f_cl2_P2: float = 0.03         # <3% Cl2 side reaction after Ca-exchange stabilization
    eta_heater_th: float = 0.88    # electric heater efficiency

    # Biocatalytic & Bio-electrochemical parameters (P3a & P3b)
    V_pem_H2: float = 1.85         # V operating PEM voltage
    eta_faraday_H2: float = 0.96   # PEM Faradaic efficiency
    eta_bio_conv: float = 0.97     # PcrAB + Cld conversion efficiency
    V_bioec: float = 0.85          # V operating voltage for Direct Bio-EC / Mo-catalyst cell
    eta_faraday_bioec: float = 0.92 # Faradaic efficiency of Bio-EC cell
    e_bioreactor_aux_MJ: float = 0.60 # mixing, O2 membrane stripping, instrumentation

    # Baselines B1 (MOXIE) & B2 (Subsurface Ice + PEM)
    e_moxie_cons_kWh: float = 28.0 # kWh/kg O2 conservative scaled MOXIE (Rapp / near-term)
    e_moxie_opt_kWh: float = 12.5  # kWh/kg O2 optimized 200x MAV-scale MOXIE (Hoffman/Hecht 2022)
    e_ice_mining_MJ_kg_w: float = 3.2 # MJ_e/kg H2O mined & melted from 1-3 m subsurface ice

    # NASA BVAD Mars Surface ESM Equivalency Factors (Ewert et al., 2022; Mason/Gibson FSP)
    P_eq: float = 175.0            # kg/kWe (40 kWe FSP baseline; Solar+storage = 350 kg/kWe)
    C_eq: float = 100.0            # kg/kWth (active thermal rejection radiator mass)
    V_eq: float = 35.0             # kg/m3 pressurized habitat volume penalty
    fsp_waste_heat_avail: bool = True  # whether FSP waste heat (2.5 kWth/kWe) is integrated
    ag_credit_mode: bool = False       # True = dual-use agricultural soil remediation synergy


# =============================================================================
# 4. CORE ARCHITECTURE EVALUATOR
# =============================================================================
def evaluate_architectures(
    crew_size: float = 20.0,
    mission_years: float = 5.0,
    params: SystemParams = SystemParams(),
) -> dict:
    o2_day_kg = crew_size * O2_PER_CM_DAY * O2_LEAK_FACTOR
    o2_year_kg = o2_day_kg * DAYS_PER_YEAR
    o2_total_kg = o2_year_kg * mission_years
    o2_rate_kgh = o2_day_kg / 24.0
    avail = 0.90
    design_rate_kgh = o2_rate_kgh / avail
    design_rate_kgs = design_rate_kgh / 3600.0

    # Utility for optimal FSP waste heat + heat-pump dispatch for P2, P3a, P3b
    def resolve_cascade_power(e_core_elec_MJ, q_reg_warm_MJ, efc_dict):
        """
        Optimally allocates low-grade thermal loads:
          - If FSP waste heat is available (2.5 kWth/kWe from plant + shared base thermal bus,
            conservatively capped at 2.5 * e_core_elec_MJ + shared_base_credit):
            wait: to stay strictly self-contained (zero free lunch from other subsystems!),
            we ONLY credit waste heat from the ISRU plant's OWN FSP power draw:
            Q_wh_own = 2.5 * E_elec_total!
          - Regolith warming (215 -> 276 K) uses waste heat first, else electric heating.
          - EFC freeze-melt: fraction f_wh covered by remaining waste heat uses passive Mars
            sky radiator (zero HP compressor work); residual (1 - f_wh) uses the closed-loop
            vapor-compression heat pump (W_hp_MJ).
          - Solve cleanly in closed form / 3 fixed-point iterations so Q_wh <= 2.5 * E_elec_total!
        """
        if not (params.fsp_waste_heat_avail and params.P_eq <= 220.0):
            e_reg_el = q_reg_warm_MJ / params.eta_heater_th
            e_efc_el = efc_dict["W_hp_MJ"] + efc_dict["W_aux_MJ"]
            return e_core_elec_MJ + e_reg_el + e_efc_el, e_reg_el, e_efc_el, 0.0

        # Self-consistent waste-heat loop (strictly bounded by 2.5 * E_elec_total of ISRU's own FSP share)
        e_tot = e_core_elec_MJ + efc_dict["W_aux_MJ"]
        f_wh_efc = 0.0
        e_reg_el = 0.0
        e_efc_el = efc_dict["W_hp_MJ"] + efc_dict["W_aux_MJ"]
        for _ in range(12):
            q_wh_avail = 2.5 * e_tot
            # Step 1: satisfy regolith warming from waste heat
            q_reg_used = min(q_reg_warm_MJ, q_wh_avail)
            q_reg_rem = max(0.0, q_reg_warm_MJ - q_reg_used)
            e_reg_el = q_reg_rem / params.eta_heater_th
            # Step 2: satisfy EFC ice melting from remaining waste heat
            q_wh_rem = max(0.0, q_wh_avail - q_reg_used)
            if efc_dict["Q_freeze_MJ"] > 1e-9:
                f_wh_efc = min(1.0, q_wh_rem / efc_dict["Q_freeze_MJ"])
            else:
                f_wh_efc = 0.0
            e_efc_el = (1.0 - f_wh_efc) * efc_dict["W_hp_MJ"] + efc_dict["W_aux_MJ"]
            e_tot = e_core_elec_MJ + e_reg_el + e_efc_el
        return e_tot, e_reg_el, e_efc_el, f_wh_efc

    def pack_result(
        name, e_elec_total_MJ, m_hw_kg, m_cons_kg, vol_press_m3,
        q_reject_frac=0.50, reg_per_kg_o2=0.0, arable_m2_yr=0.0,
        cl2_g_per_kg_o2=0.0, breakdown=None, extra=None
    ):
        P_total_kW = (e_elec_total_MJ * design_rate_kgs) * 1e3
        C_kW = P_total_kW * q_reject_frac
        esm_hw = m_hw_kg
        esm_cons = m_cons_kg
        esm_power = P_total_kW * params.P_eq
        esm_cool = C_kW * params.C_eq
        esm_vol = vol_press_m3 * params.V_eq
        esm_total = esm_hw + esm_cons + esm_power + esm_cool + esm_vol

        out = {
            "name": name,
            "e_elec_total_MJ": e_elec_total_MJ,
            "e_elec_total_kWh": e_elec_total_MJ / MJ_PER_KWH,
            "P_total_kW": P_total_kW,
            "m_hw_kg": m_hw_kg,
            "m_cons_kg": m_cons_kg,
            "esm_hw": esm_hw,
            "esm_cons": esm_cons,
            "esm_power": esm_power,
            "esm_cool": esm_cool,
            "esm_vol": esm_vol,
            "esm_total_kg": esm_total,
            "esm_per_kg_o2": esm_total / o2_total_kg,
            "esm_per_cm": esm_total / crew_size,
            "reg_per_kg_o2": reg_per_kg_o2,
            "arable_m2_yr": arable_m2_yr,
            "cl2_g_per_kg_o2": cl2_g_per_kg_o2,
            "breakdown": breakdown or {},
        }
        if extra:
            out.update(extra)
        return out

    results = {}

    # -------------------------------------------------------------------------
    # B1a & B1b: Scaled MOXIE (CO2 SOXE)
    # Minimal fixed-mass floor (~45 kg) -> dominates small early missions!
    # -------------------------------------------------------------------------
    m_hw_moxie = 45.0 + 960.0 * (design_rate_kgh / 2.5) ** 0.74
    m_cons_moxie = m_hw_moxie * 0.10 * (mission_years / 2.5)
    vol_moxie = 0.20 + 0.50 * (design_rate_kgh / 2.5) ** 0.65

    results["B1a"] = pack_result(
        "MOXIE (Conservative)",
        e_elec_total_MJ=params.e_moxie_cons_kWh * MJ_PER_KWH,
        m_hw_kg=m_hw_moxie * 1.15,
        m_cons_kg=m_cons_moxie,
        vol_press_m3=vol_moxie,
        q_reject_frac=0.25,
        breakdown={"SOXE + Compression": params.e_moxie_cons_kWh * MJ_PER_KWH},
    )
    results["B1b"] = pack_result(
        "MOXIE (Optimized)",
        e_elec_total_MJ=params.e_moxie_opt_kWh * MJ_PER_KWH,
        m_hw_kg=m_hw_moxie,
        m_cons_kg=m_cons_moxie,
        vol_press_m3=vol_moxie,
        q_reject_frac=0.25,
        breakdown={"SOXE + Compression": params.e_moxie_opt_kWh * MJ_PER_KWH},
    )

    # -------------------------------------------------------------------------
    # B2: Subsurface Water-Ice Mining + PEM Water Electrolysis
    # -------------------------------------------------------------------------
    h2o_per_o2 = (2.0 * M_H2O) / M_O2
    e_pem_MJ = (4.0 * F_FARADAY * params.V_pem_H2) / (params.eta_faraday_H2 * M_O2) / 1e6
    e_ice_mine_MJ = h2o_per_o2 * params.e_ice_mining_MJ_kg_w
    e_water_purif_MJ = h2o_per_o2 * 0.65
    e_b2_total = e_pem_MJ + e_ice_mine_MJ + e_water_purif_MJ

    # Fixed drilling/Rodriguez-well skid floor (~320 kg) + scaled mining & PEM stack
    m_hw_b2 = 320.0 + 750.0 * (design_rate_kgh / 2.5) ** 0.65 + 480.0 * (design_rate_kgh / 2.5) ** 0.78
    m_cons_b2 = 0.015 * o2_total_kg + m_hw_b2 * 0.08 * (mission_years / 3.0)
    vol_b2 = 0.50 + 1.10 * (design_rate_kgh / 2.5) ** 0.65

    results["B2"] = pack_result(
        "Ice Mining + PEM",
        e_elec_total_MJ=e_b2_total,
        m_hw_kg=m_hw_b2,
        m_cons_kg=m_cons_b2,
        vol_press_m3=vol_b2,
        q_reject_frac=0.45,
        breakdown={
            "Ice Mining & Melting": e_ice_mine_MJ,
            "Water Purification": e_water_purif_MJ,
            "PEM Electrolysis": e_pem_MJ,
        },
    )

    # -------------------------------------------------------------------------
    # PERCHLORATE FEEDSTOCK & AGRICULTURAL SYNERGY ALLOCATION
    # -------------------------------------------------------------------------
    o2_yield_P1 = 1.0 - F_MG_SALT * params.f_cl2_P1 * (0.5 / 4.0)
    m_reg_P1 = 1.0 / (params.w_clo4 * O2_PER_CLO4 * 0.94 * o2_yield_P1)

    o2_yield_P2 = 1.0 - F_MG_SALT * params.f_cl2_P2 * (0.5 / 4.0)
    m_reg_P2 = 1.0 / (params.w_clo4 * O2_PER_CLO4 * params.eta_leach * o2_yield_P2)

    m_reg_P3 = 1.0 / (params.w_clo4 * O2_PER_CLO4 * params.eta_leach * params.eta_bio_conv)

    soil_mass_per_m2 = RHO_REG * ROOT_DEPTH  # 450 kg/m2
    arable_P2_yr = (o2_year_kg * m_reg_P2) / soil_mass_per_m2
    arable_P3_yr = (o2_year_kg * m_reg_P3) / soil_mass_per_m2

    # In Agricultural Dual-Use Mode (ag_credit_mode=True):
    # We evaluate a settlement actively remediating regolith for greenhouse food & biosphere
    # expansion (marginal accounting: front-end excavation, soil washing, and soil moisture
    # retention are shared with/credited to agricultural infrastructure; here ag_credit=1.0
    # represents dedicated agricultural-remediation-coupled O2 harvesting, i.e., Soil-to-Sky mode,
    # whereas ag_credit=False is 100% standalone O2-only with zero agricultural cost sharing!).
    ag_f = 1.0 if params.ag_credit_mode else 0.0

    # -------------------------------------------------------------------------
    # P1: Direct Bulk Regolith Roasting (Thermal Dilution Trap)
    # -------------------------------------------------------------------------
    e_excav_P1 = m_reg_P1 * params.e_excav_MJ_kg
    q_sens_gross_P1 = m_reg_P1 * CP_REG * (params.T_roast_P1 - params.T_mars_reg)
    q_moisture_P1 = m_reg_P1 * 0.015 * L_VAP_H2O
    q_net_kiln_P1 = q_sens_gross_P1 * (1.0 - params.eta_solid_rec_P1) + q_moisture_P1 * 0.40 + DH_THERMOLYSIS_MIX
    e_kiln_P1 = max(0.0, q_net_kiln_P1) / params.eta_heater_th
    e_aux_P1 = 1.2
    e_P1_total = e_excav_P1 + e_kiln_P1 + e_aux_P1

    mol_clo4_P1 = 1.0 / (2.0 * M_O2 * o2_yield_P1)
    mol_cl2_P1 = 0.5 * mol_clo4_P1 * F_MG_SALT * params.f_cl2_P1
    cl2_g_P1 = mol_cl2_P1 * M_CL2 * 1000.0
    m_scrub_P1 = 1.5 * mol_cl2_P1 * M_CAO * o2_total_kg

    reg_rate_P1 = design_rate_kgh * m_reg_P1
    m_hw_P1 = 550.0 + 180.0 * (reg_rate_P1 / 500.0) ** 0.78 + 1250.0 * (reg_rate_P1 / 500.0) ** 0.65
    m_cons_P1 = m_scrub_P1 + m_hw_P1 * 0.12 * (mission_years / 3.0)
    vol_P1 = 0.30 + 0.60 * (design_rate_kgh / 2.5) ** 0.65

    results["P1"] = pack_result(
        "Direct Regolith Roasting",
        e_elec_total_MJ=e_P1_total,
        m_hw_kg=m_hw_P1,
        m_cons_kg=m_cons_P1,
        vol_press_m3=vol_P1,
        q_reject_frac=0.30,
        reg_per_kg_o2=m_reg_P1,
        arable_m2_yr=0.0,
        cl2_g_per_kg_o2=cl2_g_P1,
        breakdown={
            "Excavation": e_excav_P1,
            "Kiln Sensible + Moisture": e_kiln_P1,
            "Gas Scrubbing & Filtration": e_aux_P1,
        },
    )

    # -------------------------------------------------------------------------
    # P2: Eutectic Freeze-Concentration + Ca-Stabilized Thermolysis Cascade
    # -------------------------------------------------------------------------
    m_salt_P2 = (1.0 / (O2_PER_CLO4 * o2_yield_P2)) * M_SALT_PER_CLO4
    m_wash_water_P2 = m_reg_P2 * params.ls_ratio
    w_init_P2 = m_salt_P2 / (m_salt_P2 + m_wash_water_P2)

    efc_P2 = compute_efc_stage_thermodynamics(
        w_init=w_init_P2,
        w_target=params.w_efc_target,
        m_salt_per_kg_o2=m_salt_P2,
        eta_second_law=params.eta_hp_II,
        dT_pinch=params.dT_pinch,
        T_mars_sky=params.T_mars_sky,
    )

    e_excav_P2 = (1.0 - 0.85 * ag_f) * m_reg_P2 * params.e_excav_MJ_kg
    e_slurry_P2 = (1.0 - 0.70 * ag_f) * (m_reg_P2 + m_wash_water_P2) * params.e_pump_MJ_kg_sol
    q_reg_warm_P2 = (1.0 - 0.85 * ag_f) * m_reg_P2 * CP_REG * (276.0 - params.T_mars_reg) * (1.0 - params.eta_reg_rec)
    m_res_water_P2 = (1.0 - 0.90 * ag_f) * m_reg_P2 * params.w_res_soil
    e_soil_dry_P2 = m_res_water_P2 * params.mvr_evap_MJ_kg_w
    e_brine_evap_P2 = efc_P2["m_wf"] * params.mvr_evap_MJ_kg_w

    # Salt thermolysis (only ~1.82 kg salt/kg O2! Dehydration + sensible - exothermic dH)
    q_salt_heat_P2 = m_salt_P2 * CP_SALT * (params.T_decomp_P2 - 276.0) + 0.75 + DH_THERMOLYSIS_MIX
    e_decomp_P2 = max(0.35, q_salt_heat_P2) / params.eta_heater_th
    # Fractional 3-phase EFC sulfate (meridianiite, MgSO4*11H2O) separation & handling work
    # (Kounaves et al., 2010: 1.3 wt% soluble SO4^2- co-leached -> 0.35 MJ_e Ag / 0.85 MJ_e Standalone)
    e_sulf_sep_P2 = 0.35 if params.ag_credit_mode else 0.85

    e_core_P2 = e_excav_P2 + e_slurry_P2 + e_soil_dry_P2 + e_brine_evap_P2 + e_decomp_P2 + e_sulf_sep_P2
    e_P2_total, e_reg_el_P2, e_efc_el_P2, f_wh_P2 = resolve_cascade_power(e_core_P2, q_reg_warm_P2, efc_P2)

    mol_clo4_P2 = 1.0 / (2.0 * M_O2 * o2_yield_P2)
    mol_cl2_P2 = 0.5 * mol_clo4_P2 * F_MG_SALT * params.f_cl2_P2
    cl2_g_P2 = mol_cl2_P2 * M_CL2 * 1000.0
    m_scrub_P2 = 1.5 * mol_cl2_P2 * M_CAO * o2_total_kg

    reg_rate_P2 = design_rate_kgh * m_reg_P2
    # Fixed floor mass: 580 kg standalone (excavator+washer+EFC+MVR+decomposer), 240 kg marginal in Ag mode
    m_floor_P2 = 240.0 if params.ag_credit_mode else 580.0
    m_excav_P2 = (1.0 - 0.85 * ag_f) * 180.0 * (reg_rate_P2 / 500.0) ** 0.78
    m_wash_P2 = (1.0 - 0.75 * ag_f) * 380.0 * (reg_rate_P2 / 500.0) ** 0.65
    m_efc_hw_P2 = 210.0 * (design_rate_kgh / 2.5) ** 0.66 + f_wh_P2 * 4.5 * (efc_P2["rad_area_m2_per_kgh"] * design_rate_kgh)
    m_decomp_hw_P2 = 160.0 * (design_rate_kgh / 2.5) ** 0.62
    m_water_inv_P2 = (1.0 - 0.65 * ag_f) * (reg_rate_P2 * params.ls_ratio) * 0.85
    m_hw_P2 = m_floor_P2 + m_excav_P2 + m_wash_P2 + m_efc_hw_P2 + m_decomp_hw_P2 + m_water_inv_P2
    m_cons_P2 = m_scrub_P2 + m_hw_P2 * 0.08 * (mission_years / 3.0)
    vol_P2 = (0.70 if params.ag_credit_mode else 1.20) + 1.50 * (design_rate_kgh / 2.5) ** 0.65

    results["P2"] = pack_result(
        "EFC-Thermolysis Cascade",
        e_elec_total_MJ=e_P2_total,
        m_hw_kg=m_hw_P2,
        m_cons_kg=m_cons_P2,
        vol_press_m3=vol_P2,
        q_reject_frac=0.40,
        reg_per_kg_o2=m_reg_P2,
        arable_m2_yr=arable_P2_yr,
        cl2_g_per_kg_o2=cl2_g_P2,
        breakdown={
            "Excavation & Slurry": e_excav_P2 + e_slurry_P2,
            "Regolith Warming (net)": e_reg_el_P2,
            "EFC Freeze-Melt": e_efc_el_P2 + e_sulf_sep_P2,
            "Soil Moisture Recovery": e_soil_dry_P2,
            "Brine MVR + Thermolysis": e_brine_evap_P2 + e_decomp_P2,
        },
        extra={"efc_cop": efc_P2["COP_eff"], "f_wh_efc": f_wh_P2},
    )

    # -------------------------------------------------------------------------
    # P3a & P3b: EFC + Biocatalytic / Bio-Electrochemical Cascades (ZERO Cl2!)
    # -------------------------------------------------------------------------
    m_salt_P3 = (1.0 / (O2_PER_CLO4 * params.eta_bio_conv)) * M_SALT_PER_CLO4
    m_wash_water_P3 = m_reg_P3 * params.ls_ratio
    w_init_P3 = m_salt_P3 / (m_salt_P3 + m_wash_water_P3)
    # EFC targets 22 wt% brine for P3 (removes ~93% of water at T_f_avg ~ 271 K; no brine evaporation!)
    efc_P3 = compute_efc_stage_thermodynamics(
        w_init=w_init_P3,
        w_target=0.22,
        m_salt_per_kg_o2=m_salt_P3,
        eta_second_law=params.eta_hp_II,
        dT_pinch=params.dT_pinch,
        T_mars_sky=params.T_mars_sky,
    )

    e_excav_P3 = (1.0 - 0.85 * ag_f) * m_reg_P3 * params.e_excav_MJ_kg
    e_slurry_P3 = (1.0 - 0.70 * ag_f) * (m_reg_P3 + m_wash_water_P3) * params.e_pump_MJ_kg_sol
    q_reg_warm_P3 = (1.0 - 0.85 * ag_f) * m_reg_P3 * CP_REG * (276.0 - params.T_mars_reg) * (1.0 - params.eta_reg_rec)
    m_res_water_P3 = (1.0 - 0.90 * ag_f) * m_reg_P3 * params.w_res_soil
    e_soil_dry_P3 = m_res_water_P3 * params.mvr_evap_MJ_kg_w

    # Fractional sulfate (meridianiite) separation before bioreactor feed
    e_sulf_sep_P3 = 0.35 if params.ag_credit_mode else 0.85

    # P3a: Half-PEM H2 + PcrAB/Cld (4e- -> 2 mol O2 at V_pem_H2)
    e_h2bio_cell = (4.0 * F_FARADAY * params.V_pem_H2) / (
        params.eta_faraday_H2 * params.eta_bio_conv * 2.0 * M_O2
    ) / 1e6
    e_core_P3a = e_excav_P3 + e_slurry_P3 + e_soil_dry_P3 + e_h2bio_cell + params.e_bioreactor_aux_MJ + e_sulf_sep_P3
    e_P3a_total, e_reg_el_P3a, e_efc_el_P3a, f_wh_P3a = resolve_cascade_power(e_core_P3a, q_reg_warm_P3, efc_P3)

    # P3b: Direct Bio-EC (Mo/PcrAB cathode + O2 anode + Cld; 4e- -> 2 mol O2 at V_bioec)
    e_bioec_cell = (4.0 * F_FARADAY * params.V_bioec) / (
        params.eta_faraday_bioec * params.eta_bio_conv * 2.0 * M_O2
    ) / 1e6
    e_core_P3b = e_excav_P3 + e_slurry_P3 + e_soil_dry_P3 + e_bioec_cell + params.e_bioreactor_aux_MJ + e_sulf_sep_P3
    e_P3b_total, e_reg_el_P3b, e_efc_el_P3b, f_wh_P3b = resolve_cascade_power(e_core_P3b, q_reg_warm_P3, efc_P3)

    reg_rate_P3 = design_rate_kgh * m_reg_P3
    m_floor_P3 = 280.0 if params.ag_credit_mode else 620.0
    m_excav_P3 = (1.0 - 0.85 * ag_f) * 180.0 * (reg_rate_P3 / 500.0) ** 0.78
    m_wash_P3 = (1.0 - 0.75 * ag_f) * 380.0 * (reg_rate_P3 / 500.0) ** 0.65
    m_water_inv_P3 = (1.0 - 0.65 * ag_f) * (reg_rate_P3 * params.ls_ratio) * 0.85

    m_efc_hw_P3a = 190.0 * (design_rate_kgh / 2.5) ** 0.66 + f_wh_P3a * 4.5 * (efc_P3["rad_area_m2_per_kgh"] * design_rate_kgh)
    m_reactor_P3a = 240.0 * (design_rate_kgh / 2.5) ** 0.75 + 260.0 * (design_rate_kgh / 2.5) ** 0.65
    m_hw_P3a = m_floor_P3 + m_excav_P3 + m_wash_P3 + m_efc_hw_P3a + m_reactor_P3a + m_water_inv_P3
    m_cons_P3a = 0.008 * o2_total_kg + m_hw_P3a * 0.08 * (mission_years / 3.0)
    vol_P3a = (1.10 if params.ag_credit_mode else 1.60) + 2.00 * (design_rate_kgh / 2.5) ** 0.68

    results["P3a"] = pack_result(
        "EFC-H2-Biocatalytic",
        e_elec_total_MJ=e_P3a_total,
        m_hw_kg=m_hw_P3a,
        m_cons_kg=m_cons_P3a,
        vol_press_m3=vol_P3a,
        q_reject_frac=0.55,
        reg_per_kg_o2=m_reg_P3,
        arable_m2_yr=arable_P3_yr,
        cl2_g_per_kg_o2=0.0,
        breakdown={
            "Excavation & Slurry": e_excav_P3 + e_slurry_P3,
            "Regolith Warming (net)": e_reg_el_P3a,
            "EFC Freeze-Melt": e_efc_el_P3a + e_sulf_sep_P3,
            "Soil Moisture Recovery": e_soil_dry_P3,
            "Half-PEM + PcrAB/Cld": e_h2bio_cell + params.e_bioreactor_aux_MJ,
        },
        extra={"efc_cop": efc_P3["COP_eff"], "f_wh_efc": f_wh_P3a},
    )

    m_efc_hw_P3b = 190.0 * (design_rate_kgh / 2.5) ** 0.66 + f_wh_P3b * 4.5 * (efc_P3["rad_area_m2_per_kgh"] * design_rate_kgh)
    m_reactor_P3b = 430.0 * (design_rate_kgh / 2.5) ** 0.72
    m_hw_P3b = m_floor_P3 + m_excav_P3 + m_wash_P3 + m_efc_hw_P3b + m_reactor_P3b + m_water_inv_P3
    m_cons_P3b = 0.010 * o2_total_kg + m_hw_P3b * 0.09 * (mission_years / 3.0)
    vol_P3b = (1.00 if params.ag_credit_mode else 1.50) + 1.85 * (design_rate_kgh / 2.5) ** 0.68

    results["P3b"] = pack_result(
        "EFC-Direct Bio-EC",
        e_elec_total_MJ=e_P3b_total,
        m_hw_kg=m_hw_P3b,
        m_cons_kg=m_cons_P3b,
        vol_press_m3=vol_P3b,
        q_reject_frac=0.55,
        reg_per_kg_o2=m_reg_P3,
        arable_m2_yr=arable_P3_yr,
        cl2_g_per_kg_o2=0.0,
        breakdown={
            "Excavation & Slurry": e_excav_P3 + e_slurry_P3,
            "Regolith Warming (net)": e_reg_el_P3b,
            "EFC Freeze-Melt": e_efc_el_P3b + e_sulf_sep_P3,
            "Soil Moisture Recovery": e_soil_dry_P3,
            "Direct Bio-EC + Cld": e_bioec_cell + params.e_bioreactor_aux_MJ,
        },
        extra={"efc_cop": efc_P3["COP_eff"], "f_wh_efc": f_wh_P3b},
    )

    return results


# =============================================================================
# 5. RUN ALL SWEEPS, CROSSOVER FINDERS & 10,000-TRIAL MONTE CARLO
# =============================================================================
def run_all_analyses(out_dir: str):
    os.makedirs(out_dir, exist_ok=True)

    print("=== 1. AUDITED EFC PHASE-EQUILIBRIUM CHECK (1.7 wt% -> 40 wt%) ===")
    efc_demo = compute_efc_stage_thermodynamics(w_init=0.017, w_target=0.40, m_salt_per_kg_o2=1.82)
    for k, v in efc_demo.items():
        print(f"  {k:22s}: {v:.3f}")

    # Export EFC freezing curve & cumulative energy curve for Figure 2
    w_grid = np.linspace(0.017, 0.45, 80)
    efc_curve_rows = []
    for wt in w_grid:
        d = compute_efc_stage_thermodynamics(0.017, float(wt), 1.82)
        e_mvr_rem = d["m_wf"] * 0.45
        e_evap_naive = d["m_w0"] * 2.257
        efc_curve_rows.append({
            "w_target_pct": wt * 100.0,
            "T_f_min_K": d["T_f_min"],
            "T_f_avg_K": d["T_f_avg"],
            "water_removed_pct": d["water_removed_frac"] * 100.0,
            "W_hp_MJ": d["W_hp_MJ"],
            "W_aux_MJ": d["W_aux_MJ"],
            "e_mvr_rem_MJ": e_mvr_rem,
            "e_total_conc_MJ": d["W_hp_MJ"] + d["W_aux_MJ"] + e_mvr_rem,
            "e_naive_evap_MJ": e_evap_naive,
            "COP_eff": d["COP_eff"],
        })
    pd.DataFrame(efc_curve_rows).to_csv(os.path.join(out_dir, "efc_curve.csv"), index=False)

    # Benchmark scenarios
    scenarios = {
        "S1_Early_6CM_2yr_FSP_Standalone": (6, 2.0, SystemParams(P_eq=175.0, fsp_waste_heat_avail=True, ag_credit_mode=False)),
        "S2_Outpost_20CM_5yr_FSP_Standalone": (20, 5.0, SystemParams(P_eq=175.0, fsp_waste_heat_avail=True, ag_credit_mode=False)),
        "S3_Outpost_20CM_5yr_FSP_AgDualUse": (20, 5.0, SystemParams(P_eq=175.0, fsp_waste_heat_avail=True, ag_credit_mode=True)),
        "S4_Colony_100CM_5yr_FSP_Standalone": (100, 5.0, SystemParams(P_eq=175.0, fsp_waste_heat_avail=True, ag_credit_mode=False)),
        "S5_Colony_100CM_5yr_FSP_AgDualUse": (100, 5.0, SystemParams(P_eq=175.0, fsp_waste_heat_avail=True, ag_credit_mode=True)),
        "S6_Outpost_20CM_5yr_Solar_Standalone": (20, 5.0, SystemParams(P_eq=350.0, fsp_waste_heat_avail=False, ag_credit_mode=False)),
        "S7_Colony_100CM_5yr_Solar_AgDualUse": (100, 5.0, SystemParams(P_eq=350.0, fsp_waste_heat_avail=False, ag_credit_mode=True)),
        "S8_Settlement_500CM_5yr_FSP_AgDualUse": (500, 5.0, SystemParams(P_eq=175.0, fsp_waste_heat_avail=True, ag_credit_mode=True)),
    }

    summary_rows = []
    breakdowns_out = {}
    for sc_name, (crew, yrs, par) in scenarios.items():
        res = evaluate_architectures(crew, yrs, par)
        breakdowns_out[sc_name] = {k: v["breakdown"] for k, v in res.items()}
        print(f"\n--- {sc_name} (Crew={crew}, {yrs} yr, P_eq={par.P_eq}, Ag={par.ag_credit_mode}) ---")
        for arch_id, d in res.items():
            print(
                f"  {arch_id:4s} {d['name']:24s} | "
                f"E_el={d['e_elec_total_MJ']:6.2f} MJ/kg ({d['e_elec_total_kWh']:5.2f} kWh/kg) | "
                f"P={d['P_total_kW']:6.2f} kW | HW={d['m_hw_kg']:6.0f} kg | "
                f"ESM={d['esm_total_kg']:8.0f} kg ({d['esm_per_kg_o2']:5.3f} kg/kg)"
            )
            summary_rows.append({
                "scenario": sc_name, "crew": crew, "years": yrs,
                "P_eq": par.P_eq, "ag_credit": par.ag_credit_mode,
                "arch_id": arch_id, "name": d["name"],
                "e_elec_total_MJ": d["e_elec_total_MJ"],
                "e_elec_total_kWh": d["e_elec_total_kWh"],
                "P_total_kW": d["P_total_kW"],
                "m_hw_kg": d["m_hw_kg"], "m_cons_kg": d["m_cons_kg"],
                "esm_hw": d["esm_hw"], "esm_cons": d["esm_cons"],
                "esm_power": d["esm_power"], "esm_cool": d["esm_cool"],
                "esm_vol": d["esm_vol"], "esm_total_kg": d["esm_total_kg"],
                "esm_per_kg_o2": d["esm_per_kg_o2"], "esm_per_cm": d["esm_per_cm"],
                "reg_per_kg_o2": d["reg_per_kg_o2"], "arable_m2_yr": d["arable_m2_yr"],
                "cl2_g_per_kg_o2": d["cl2_g_per_kg_o2"],
            })
    pd.DataFrame(summary_rows).to_csv(os.path.join(out_dir, "scenario_summary.csv"), index=False)

    # Exact crossover crew sizes N* at baseline 0.6 wt% ClO4-, 5-yr mission
    print("\n=== 2. EXACT CROSSOVER CREW SIZES N* (w_ClO4 = 0.6 wt%, 5-yr) ===")
    crew_scan = np.linspace(2, 300, 600)
    crossovers = {}
    for pwr_lbl, P_eq_val, fsp_wh in [("FSP", 175.0, True), ("Solar", 350.0, False)]:
        for ag_lbl, ag_flag in [("Standalone", False), ("AgDualUse", True)]:
            key = f"{pwr_lbl}_{ag_lbl}"
            crossovers[key] = {}
            for cand in ["P2", "P3a", "P3b"]:
                for ref in ["B1b", "B2"]:
                    n_star = None
                    for c in crew_scan:
                        r = evaluate_architectures(float(c), 5.0, SystemParams(P_eq=P_eq_val, fsp_waste_heat_avail=fsp_wh, ag_credit_mode=ag_flag))
                        if r[cand]["esm_total_kg"] < r[ref]["esm_total_kg"]:
                            n_star = round(float(c), 1)
                            break
                    crossovers[key][f"{cand}_beats_{ref}"] = n_star
            print(f"  {key:18s}: {crossovers[key]}")

    # 1D Scaling sweep for Figure 3 (Crew 4 -> 500)
    crew_1d = np.geomspace(4, 500, 60)
    scale_rows = []
    for ag_flag, ag_lbl in [(False, "Standalone"), (True, "AgDualUse")]:
        for c in crew_1d:
            r = evaluate_architectures(float(c), 5.0, SystemParams(P_eq=175.0, fsp_waste_heat_avail=True, ag_credit_mode=ag_flag))
            row = {"mode": ag_lbl, "crew": float(c)}
            for k in ["B1a", "B1b", "B2", "P1", "P2", "P3a", "P3b"]:
                row[f"esm_{k}"] = r[k]["esm_total_kg"]
                row[f"esm_cm_{k}"] = r[k]["esm_per_cm"]
            scale_rows.append(row)
    pd.DataFrame(scale_rows).to_csv(os.path.join(out_dir, "crew_scaling.csv"), index=False)

    # 2D Phase diagram grid (Crew 4->500 x w_ClO4 0.2->1.5 wt%) for Figure 4
    crews = np.geomspace(4, 500, 45)
    w_grades = np.linspace(0.002, 0.015, 45)
    phase_rows = []
    for ag_flag in [False, True]:
        for P_eq_val, fsp_wh, pwr_lbl in [(175.0, True, "FSP"), (350.0, False, "Solar")]:
            for c in crews:
                for w in w_grades:
                    p = SystemParams(w_clo4=float(w), P_eq=P_eq_val, fsp_waste_heat_avail=fsp_wh, ag_credit_mode=ag_flag)
                    r = evaluate_architectures(float(c), 5.0, p)
                    all_archs = ["B1b", "B2", "P1", "P2", "P3a", "P3b"]
                    eq_archs = ["B1b", "P1", "P2", "P3a", "P3b"]  # Equatorial (no shallow ice)
                    win_all = min(all_archs, key=lambda k: r[k]["esm_total_kg"])
                    win_eq = min(eq_archs, key=lambda k: r[k]["esm_total_kg"])
                    phase_rows.append({
                        "ag_mode": ag_flag, "power": pwr_lbl,
                        "crew": float(c), "w_clo4_pct": float(w * 100.0),
                        "win_all": win_all, "win_eq": win_eq,
                        "ratio_P2_B1b": r["P2"]["esm_total_kg"] / r["B1b"]["esm_total_kg"],
                        "ratio_P3b_B1b": r["P3b"]["esm_total_kg"] / r["B1b"]["esm_total_kg"],
                        "ratio_P2_B2": r["P2"]["esm_total_kg"] / r["B2"]["esm_total_kg"],
                        "ratio_bestP_B1b": min(r["P2"]["esm_total_kg"], r["P3b"]["esm_total_kg"]) / r["B1b"]["esm_total_kg"],
                        "ratio_bestP_B2": min(r["P2"]["esm_total_kg"], r["P3b"]["esm_total_kg"]) / r["B2"]["esm_total_kg"],
                    })
    pd.DataFrame(phase_rows).to_csv(os.path.join(out_dir, "phase_diagram_grid.csv"), index=False)

    # 10,000-trial Monte Carlo Uncertainty & Sensitivity Analysis (100 CM, 5-yr)
    rng = np.random.default_rng(2026)
    N_MC = 10000
    mc_inputs = {
        "w_clo4": rng.triangular(0.0035, 0.0060, 0.0110, N_MC),
        "T_mars_reg": rng.uniform(195.0, 245.0, N_MC),
        "e_excav_MJ_kg": rng.triangular(0.001, 0.0054, 0.014, N_MC),
        "ls_ratio": rng.uniform(0.25, 0.65, N_MC),
        "eta_hp_II": rng.uniform(0.32, 0.52, N_MC),
        "eta_reg_rec": rng.uniform(0.30, 0.70, N_MC),
        "w_res_soil": rng.uniform(0.04, 0.10, N_MC),
        "mvr_evap_MJ_kg_w": rng.uniform(0.30, 0.75, N_MC),
        "V_bioec": rng.triangular(0.55, 0.85, 1.30, N_MC),
        "e_moxie_opt_kWh": rng.triangular(10.0, 12.5, 18.0, N_MC),
        "e_ice_mining_MJ_kg_w": rng.triangular(1.8, 3.2, 6.5, N_MC),
        "P_eq": rng.triangular(130.0, 175.0, 350.0, N_MC),
    }

    mc_esm_st = {k: np.zeros(N_MC) for k in ["B1a", "B1b", "B2", "P1", "P2", "P3a", "P3b"]}
    mc_esm_ag = {k: np.zeros(N_MC) for k in ["B1a", "B1b", "B2", "P1", "P2", "P3a", "P3b"]}

    for i in range(N_MC):
        kw = {k: float(mc_inputs[k][i]) for k in mc_inputs}
        fsp_flag = kw["P_eq"] <= 220.0
        r_s = evaluate_architectures(100.0, 5.0, SystemParams(**kw, fsp_waste_heat_avail=fsp_flag, ag_credit_mode=False))
        r_a = evaluate_architectures(100.0, 5.0, SystemParams(**kw, fsp_waste_heat_avail=fsp_flag, ag_credit_mode=True))
        for k in mc_esm_st:
            mc_esm_st[k][i] = r_s[k]["esm_total_kg"]
            mc_esm_ag[k][i] = r_a[k]["esm_total_kg"]

    mc_stats = {}
    print("\n=== 3. MONTE CARLO RESULTS (100 CM, 5-yr mission, N=10,000) ===")
    for mode_lbl, d_esm in [("Standalone", mc_esm_st), ("AgDualUse", mc_esm_ag)]:
        mc_stats[mode_lbl] = {}
        print(f"\n  [{mode_lbl}]")
        for k in ["B1a", "B1b", "B2", "P1", "P2", "P3a", "P3b"]:
            arr = d_esm[k]
            med = float(np.median(arr))
            p05 = float(np.percentile(arr, 5))
            p95 = float(np.percentile(arr, 95))
            p_b1b = float(np.mean(arr < d_esm["B1b"]))
            p_b2 = float(np.mean(arr < d_esm["B2"]))
            mc_stats[mode_lbl][k] = {
                "median_kg": med, "p05_kg": p05, "p95_kg": p95,
                "prob_beat_B1b": p_b1b, "prob_beat_B2": p_b2,
            }
            print(
                f"    {k:4s}: median={med/1e3:6.2f} t [90% CI: {p05/1e3:5.2f}–{p95/1e3:5.2f} t] "
                f"| P(<B1b)={100*p_b1b:5.1f}% | P(<B2)={100*p_b2:5.1f}%"
            )

    # Spearman rank correlation sensitivity
    sens = {
        "P2_vs_B1b_Standalone": {},
        "P2_vs_B1b_AgDualUse": {},
        "P3b_vs_B1b_AgDualUse": {},
    }
    r_p2_st = mc_esm_st["P2"] / mc_esm_st["B1b"]
    r_p2_ag = mc_esm_ag["P2"] / mc_esm_ag["B1b"]
    r_p3_ag = mc_esm_ag["P3b"] / mc_esm_ag["B1b"]
    for k, arr in mc_inputs.items():
        sens["P2_vs_B1b_Standalone"][k] = float(spearmanr(arr, r_p2_st).statistic)
        sens["P2_vs_B1b_AgDualUse"][k] = float(spearmanr(arr, r_p2_ag).statistic)
        sens["P3b_vs_B1b_AgDualUse"][k] = float(spearmanr(arr, r_p3_ag).statistic)

    print("\n=== 4. TOP SPEARMAN SENSITIVITIES (ESM_P2 / ESM_B1b, Standalone) ===")
    for k, v in sorted(sens["P2_vs_B1b_Standalone"].items(), key=lambda x: -abs(x[1]))[:8]:
        print(f"  {k:22s}: rho = {v:+.3f}")

    np.savez_compressed(
        os.path.join(out_dir, "mc_results.npz"),
        **{f"st_{k}": v for k, v in mc_esm_st.items()},
        **{f"ag_{k}": v for k, v in mc_esm_ag.items()},
        **{f"in_{k}": v for k, v in mc_inputs.items()},
    )
    with open(os.path.join(out_dir, "mc_summary.json"), "w") as f:
        json.dump({
            "efc_demo": efc_demo,
            "crossovers": crossovers,
            "breakdowns": breakdowns_out,
            "mc_stats": mc_stats,
            "sensitivity_spearman": sens,
        }, f, indent=2)

    print("\nALL ANALYSES COMPLETED SUCCESSFULLY.")


if __name__ == "__main__":
    run_all_analyses("/Users/joshuawu1998/.gemini/antigravity/scratch/mars-perchlorate-o2/data")
