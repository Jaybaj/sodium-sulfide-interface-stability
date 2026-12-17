# Interface stability of sulfide solid electrolytes against sodium

A small computational study of how two sodium sulfide solid electrolytes, Na₃SbS₄ and Na₃PS₄, react with a sodium anode. It uses DFT-computed energies from the Materials Project and phase-diagram analysis in pymatgen.

**Question:** which products form when each electrolyte is reduced at a sodium anode, and would those products block electrons (a protective interphase) or conduct them (a mixed-conducting interphase that keeps reacting)?

## Method

1. Download computed energies for all known compounds in the Na–Sb–S and Na–P–S systems from the Materials Project (GGA/GGA+U, MP2020 corrections).
2. Build the phase diagram of each system with pymatgen.
3. Find each electrolyte's energy above the convex hull.
4. Add sodium step by step (pymatgen `get_element_profile`) to find the equilibrium products in each voltage range vs Na/Na⁺.
5. Look up the band gap of each product formed at 0 V.

## Results

**Stability**

| Electrolyte | Energy above hull | Stable voltage range vs Na/Na⁺ |
|---|---|---|
| Na₃SbS₄ | 6.7 meV/atom (metastable) | none |
| Na₃PS₄ | 0.0 meV/atom (stable) | 1.23 – 2.11 V |

**Reduction of Na₃SbS₄ compared with a published calculation**

| Reaction | This work (vs Na/Na⁺) | Yuan et al. 2025, Supp. Table 1 (vs Na₁₅Sn₄/Na⁺) |
|---|---|---|
| + 8 Na → Na₃Sb + 4 Na₂S | 0 – 0.53 V | 0.10 – 0.63 V |
| + 6 Na → NaSb + 4 Na₂S | 0.53 – 0.84 V | 0.64 – 0.93 V |
| + 5 Na → Sb + 4 Na₂S | 0.84 – 1.17 V | 0.94 – 1.27 V |
| + 2 Na → Na₃SbS₃ + Na₂S | 1.17 – 1.54 V | 1.28 – 1.63 V |
| + Na → Na₃SbS₃ + NaS | 1.54 – 1.56 V | 1.64 – 1.66 V |
| + 0.5 Na → Na₃SbS₃ + 0.5 NaS₂ | 1.56 – 1.65 V | 1.67 – 1.74 V |
| → NaSbS₂ + NaS₂ + Na | 1.65 – 1.81 V | 1.75 – 1.91 V |
| → NaSbS₂ + 0.4 Na₂S₅ + 1.2 Na | 1.81 – 2.18 V | 1.92 – 2.28 V |

The reaction sequence is the same, and every voltage is offset by about 0.10 V. This is consistent with the different reference electrode (a Na₁₅Sn₄ alloy instead of sodium metal).

**Products at the sodium anode (0 V) and their band gaps (GGA)**

| Electrolyte | Products | Band gaps |
|---|---|---|
| Na₃SbS₄ | Na₂S + Na₃Sb | 2.44 eV, 0.39 eV |
| Na₃PS₄ | Na₂S + Na₃P | 2.44 eV, 0.40 eV |

![Voltage profile](voltage_profile.png)

## Interpretation

Na₃PS₄ is stable on its own and Na₃SbS₄ is slightly metastable, but both are thermodynamically unstable in contact with sodium. Each one reduces to wide-gap Na₂S plus a small-gap phase (Na₃Sb or Na₃P). On thermodynamics alone, both would therefore be expected to form a mixed-conducting interphase. Yet Yuan et al. report that Na₃SbS₄ forms a homogeneous protective interlayer against a sodium alloy anode. That suggests factors this calculation does not capture decide whether the interphase protects the cell: the anode chemistry, how the products are arranged, and reaction kinetics. Those are questions for experiment.

## Limitations

- 0 K DFT thermodynamics. It predicts which products can form, not how fast, or whether they form a continuous layer.
- GGA usually underestimates band gaps, so the true gaps are likely larger. The ranking of the products is the useful part.
- Pure sodium metal is used as the anode, not a sodium alloy.

## How to run

```
pip install pymatgen
python na_interface_stability.py
```

You need a free Materials Project API key (materialsproject.org). The script asks for it when it starts and does not save it. It writes `results.txt` and `voltage_profile.png`.

## References

- Jain et al., "The Materials Project: a materials genome approach to accelerating materials innovation", *APL Materials* 1, 011002 (2013).
- Ong et al., "Python Materials Genomics (pymatgen)", *Computational Materials Science* 68, 314 (2013).
- Yuan, Y., Hu, Y., Gan, Y., Dong, Z., Wang, Y., Jin, E., Yang, M., Holness, F. B., Martins, V., Tu, Q., Zhao, Y., "Self-sacrifice of sulfide electrolytes facilitating stable solid-state sodium–sulfur batteries", *Energy & Environmental Science* 18, 4288 (2025). DOI 10.1039/D4EE06171C.

Author: John Olamilekan Adebajo
