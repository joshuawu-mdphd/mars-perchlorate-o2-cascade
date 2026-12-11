"""
Thermodynamic, Electrochemical, and Stoichiometric Verification Script
for the Mars Perchlorate-to-Oxygen Cascade Study.

All standard-state (298.15 K, 1 bar) values sourced from NIST/NBS (Wagman et al., 1982;
Chase, 1998 NIST-JANAF) and evaluated aqueous chlorine oxo-anion compilations.
"""
import numpy as np

# Fundamental constants
R = 8.314462618      # J/(mol K)
F = 96485.33212      # C/mol
T0 = 298.15          # K

# Molar masses (g/mol)
M = {
    "O2": 31.9988,
    "H2O": 18.01528,
    "CO2": 44.0095,
    "CO": 28.0101,
    "ClO4-": 99.451,
    "Ca(ClO4)2": 238.98,
    "Mg(ClO4)2": 223.206,
    "CaCl2": 110.984,
    "MgCl2": 95.211,
    "MgO": 40.3044,
    "HCl": 36.4609,
    "Cl2": 70.906,
}

# Standard enthalpies of formation dHf0 (kJ/mol, 298.15 K)
dHf = {
    "O2(g)": 0.0,
    "H2(g)": 0.0,
    "Cl2(g)": 0.0,
    "H2O(l)": -285.83,
    "H2O(g)": -241.826,
    "CO2(g)": -393.509,
    "CO(g)": -110.525,
    "CaCl2(s)": -795.8,
    "MgCl2(s)": -641.62,
    "MgO(s)": -601.6,
    "HCl(g)": -92.31,
    "Ca(ClO4)2(s)": -736.8,   # Wagman / NBS evaluated
    "Mg(ClO4)2(s)": -568.9,   # Wagman / NBS 1982: -568.90 kJ/mol! Let's check both -568.9 and -685 sensitivity!
}

# Standard Gibbs free energies of formation dGf0 (kJ/mol, 298.15 K)
dGf = {
    "O2(g)": 0.0,
    "H2(g)": 0.0,
    "H+(aq)": 0.0,
    "H2O(l)": -237.129,
    "CO2(g)": -394.359,
    "CO(g)": -137.168,
    "ClO4-(aq)": -8.09,       # NIST/NBS: -8.52 to -7.9 kJ/mol
    "ClO3-(aq)": -7.95,       # NIST/NBS: -7.95 kJ/mol
    "ClO2-(aq)_NBS": -10.25,  # NBS Wagman 1982 (actually +17.2 in some modern refs, +26.1 in others)
    "ClO2-(aq)_modern": 17.2, # Standard CRC/Bard/Latimer value (+17.2 kJ/mol)
    "Cl-(aq)": -131.228,      # CODATA
}

print("=== 1. STANDARD REACTION ENTHALPIES PER KG O2 ===")
# Water splitting: H2O(l) -> H2 + 0.5 O2
dH_H2O = (0.0 - dHf["H2O(l)"]) / (0.5 * M["O2"] / 1000.0) / 1000.0  # MJ/kg O2
dG_H2O = (0.0 - dGf["H2O(l)"]) / (0.5 * M["O2"] / 1000.0) / 1000.0
print(f"Water splitting (H2O -> H2 + 0.5 O2):     dH = {dH_H2O:+.2f} MJ/kg O2, dG = {dG_H2O:+.2f} MJ/kg O2")

# CO2 -> CO + 0.5 O2 (MOXIE)
dH_CO2_CO = (dHf["CO(g)"] - dHf["CO2(g)"]) / (0.5 * M["O2"] / 1000.0) / 1000.0
dG_CO2_CO = (dGf["CO(g)"] - dGf["CO2(g)"]) / (0.5 * M["O2"] / 1000.0) / 1000.0
print(f"CO2 SOXE (CO2 -> CO + 0.5 O2):            dH = {dH_CO2_CO:+.2f} MJ/kg O2, dG = {dG_CO2_CO:+.2f} MJ/kg O2")

# Ca(ClO4)2(s) -> CaCl2(s) + 4 O2(g)
dH_Ca = (dHf["CaCl2(s)"] - dHf["Ca(ClO4)2(s)"])  # kJ/mol salt
dH_Ca_kg = dH_Ca / (4 * M["O2"] / 1000.0) / 1000.0
print(f"Ca(ClO4)2 -> CaCl2 + 4 O2:                dH = {dH_Ca:+.1f} kJ/mol = {dH_Ca_kg:+.2f} MJ/kg O2 (EXOTHERMIC)")

# Mg(ClO4)2(s) -> MgCl2(s) + 4 O2(g)
dH_Mg = (dHf["MgCl2(s)"] - dHf["Mg(ClO4)2(s)"])
dH_Mg_kg = dH_Mg / (4 * M["O2"] / 1000.0) / 1000.0
print(f"Mg(ClO4)2 -> MgCl2 + 4 O2 (NBS -568.9):   dH = {dH_Mg:+.1f} kJ/mol = {dH_Mg_kg:+.2f} MJ/kg O2 (EXOTHERMIC)")

# Mg(ClO4)2(s) -> MgO(s) + Cl2(g) + 3.5 O2(g) (undesired Cl2 side-pathway)
dH_Mg_Cl2 = (dHf["MgO(s)"] - dHf["Mg(ClO4)2(s)"])
dH_Mg_Cl2_kg = dH_Mg_Cl2 / (3.5 * M["O2"] / 1000.0) / 1000.0
print(f"Mg(ClO4)2 -> MgO + Cl2 + 3.5 O2:          dH = {dH_Mg_Cl2:+.1f} kJ/mol = {dH_Mg_Cl2_kg:+.2f} MJ/kg O2")

# Aqueous overall perchlorate decomposition: ClO4-(aq) -> Cl-(aq) + 2 O2(g)
dG_aq_overall = dGf["Cl-(aq)"] - dGf["ClO4-(aq)"]
dG_aq_kg = dG_aq_overall / (2 * M["O2"] / 1000.0) / 1000.0
print(f"Aqueous ClO4- -> Cl- + 2 O2:              dG = {dG_aq_overall:+.2f} kJ/mol = {dG_aq_kg:+.2f} MJ/kg O2 (SPONTANEOUS!)")

print("\n=== 2. BIO-ELECTROCHEMICAL CELL THERMODYNAMICS (PcrAB/Mo + Cld) ===")
# Anode: 2 H2O(l) -> O2(g) + 4 H+(aq) + 4 e-
dG_anode = -2 * dGf["H2O(l)"]  # +474.26 kJ/mol
E0_O2_H2O = dG_anode * 1000.0 / (4 * F)
print(f"Anode O2/H2O standard potential E0:       {E0_O2_H2O:+.4f} V vs SHE")

for label, dGf_ClO2 in [("CRC/Bard (+17.2 kJ/mol)", dGf["ClO2-(aq)_modern"]),
                        ("NBS Wagman (-10.25 kJ/mol)", dGf["ClO2-(aq)_NBS"]),
                        ("Upper bound (+26.1 kJ/mol)", 26.1)]:
    # Cathode: ClO4-(aq) + 4 H+ + 4 e- -> ClO2-(aq) + 2 H2O(l)
    dG_cathode = dGf_ClO2 + 2 * dGf["H2O(l)"] - dGf["ClO4-(aq)"]
    E0_cathode = -dG_cathode * 1000.0 / (4 * F)
    # Cell: ClO4-(aq) -> ClO2-(aq) + O2(g) (4 e-)
    E0_cell = E0_cathode - E0_O2_H2O
    # Cld step: ClO2-(aq) -> Cl-(aq) + O2(g)
    dG_cld = dGf["Cl-(aq)"] - dGf_ClO2
    # Check sum: dG_cell + dG_cld == dG_aq_overall
    dG_cell = dGf_ClO2 - dGf["ClO4-(aq)"]
    print(f"  [{label}]")
    print(f"    Cathode ClO4-/ClO2- E0 = {E0_cathode:+.4f} V | Reversible E_cell0 = {E0_cell:+.4f} V")
    print(f"    dG_cell = {dG_cell:+.2f} kJ/mol | dG_Cld = {dG_cld:+.2f} kJ/mol | Sum = {dG_cell+dG_cld:+.2f} kJ/mol")

print("\n=== 3. SOIL-TO-SKY SELF-PRESSURIZING GREENHOUSE THEOREM ===")
# Phoenix/Curiosity baseline: 0.6 wt% ClO4- in regolith
rho_reg = 1500.0  # kg/m3
d_root = 0.30     # m (agricultural rooting depth)
eta_ext = 0.95    # extraction + conversion efficiency
# O2 density at 21.278 kPa (0.21 atm), 293.15 K
P_O2 = 21278.0
T_hab = 293.15
rho_O2 = (P_O2 * (M["O2"] / 1000.0)) / (R * T_hab)
print(f"Breathable O2 density (0.21 atm, 20 C):   {rho_O2:.4f} kg/m3")

for w_pct in [0.4, 0.6, 0.8, 1.0]:
    w = w_pct / 100.0
    o2_per_kg_reg = w * (2 * M["O2"] / M["ClO4-"]) * eta_ext
    reg_per_kg_o2 = 1.0 / o2_per_kg_reg
    o2_per_m2 = rho_reg * d_root * o2_per_kg_reg
    h_air = o2_per_m2 / rho_O2
    o2_50m2 = o2_per_m2 * 50.0  # 50 m2 crop area per astronaut (Wheeler)
    days_crew = o2_50m2 / 0.835
    print(f"  w(ClO4-) = {w_pct:.1f} wt%: {reg_per_kg_o2:5.1f} kg reg/kg O2 | h_air(0.3m) = {h_air:4.2f} m | 50m2 yields {o2_50m2:5.1f} kg O2 ({days_crew:5.1f} CM-days)")
