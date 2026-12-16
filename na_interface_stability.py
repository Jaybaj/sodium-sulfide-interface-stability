"""
Interface stability of sulfide solid electrolytes against sodium metal
John Olamilekan Adebajo

What this script does
---------------------
1. Downloads DFT-computed energies for every known compound in the Na-Sb-S
   and Na-P-S systems from the Materials Project.
2. Builds the phase diagram for each system with pymatgen.
3. Checks how stable Na3SbS4 and Na3PS4 are (energy above hull).
4. Adds sodium to each electrolyte step by step, as happens at a sodium
   anode, and lists which products form at which voltage vs Na/Na+.
5. Looks up the band gap of each product that forms at the sodium anode,
   to judge whether the interphase would block electrons or conduct them.
6. Saves a plot of the voltage profile (voltage_profile.png) and a text
   copy of all results (results.txt) in the same folder.

Data: Materials Project (Jain et al., APL Materials 2013)
Analysis: pymatgen (Ong et al., Comput. Mater. Sci. 2013)

Run it with:   python na_interface_stability.py
Your API key is asked for when the script starts. It is not saved anywhere.
"""

import os
from getpass import getpass

import matplotlib

matplotlib.use("Agg")  # save the plot to a file without opening a window
import matplotlib.pyplot as plt

from pymatgen.analysis.phase_diagram import PhaseDiagram
from pymatgen.core import Composition, Element
from pymatgen.ext.matproj import MPRester

# Electrolytes to study, with the chemical system each one belongs to
ELECTROLYTES = {
    "Na3SbS4": ["Na", "Sb", "S"],
    "Na3PS4": ["Na", "P", "S"],
}

NA = Element("Na")
OUTPUT_LINES = []


def say(text=""):
    """Print a line and keep a copy for results.txt."""
    print(text)
    OUTPUT_LINES.append(text)


def get_api_key():
    key = os.environ.get("MP_API_KEY") or os.environ.get("PMG_MAPI_KEY")
    if not key:
        key = getpass("Paste your Materials Project API key (it will not be shown): ")
    return key.strip()


def stability(pd, formula):
    """Energy above hull (meV/atom) of the most stable entry with this formula."""
    target = Composition(formula).reduced_formula
    candidates = [e for e in pd.all_entries if e.composition.reduced_formula == target]
    if not candidates:
        return None, None
    best = min(candidates, key=lambda e: pd.get_e_above_hull(e))
    return best, pd.get_e_above_hull(best) * 1000


def sodium_profile(pd, formula):
    """
    Add Na to the electrolyte step by step.

    Returns a list of dicts from low to high voltage. Each row holds from its
    voltage up to the next row's voltage:
      voltage   - V vs Na/Na+ (one electron per Na)
      products  - phases in equilibrium in that range
      reaction  - balanced reaction per formula unit of electrolyte
      na_uptake - Na taken up per formula unit (negative = Na released)
    """
    na_ref = pd.el_refs[NA].energy_per_atom
    rows = []
    for step in pd.get_element_profile(NA, Composition(formula)):
        rows.append({
            "voltage": max(0.0, -(step["chempot"] - na_ref)),
            "products": sorted(e.composition.reduced_formula for e in step["entries"]),
            "reaction": str(step["reaction"]),
            "na_uptake": round(float(step["evolution"]), 3),
        })
    return rows


def band_gap(mpr, formula):
    """Band gap (eV) of the most stable Materials Project entry with this formula."""
    docs = mpr.get_summary(
        {"formula": formula},
        fields=["material_id", "formula_pretty", "band_gap", "energy_above_hull"],
    )
    docs = [d for d in docs if d.get("band_gap") is not None]
    if not docs:
        return None, None
    best = min(docs, key=lambda d: d.get("energy_above_hull") or 0.0)
    return best["band_gap"], best["material_id"]


def describe_gap(gap):
    if gap is None:
        return "no data"
    if gap < 0.1:
        return "metallic: conducts electrons"
    if gap < 1.0:
        return "small gap: likely to conduct electrons"
    if gap < 2.5:
        return "moderate gap"
    return "wide gap: blocks electrons"


def plot_profiles(profiles, path="voltage_profile.png"):
    fig, ax = plt.subplots(figsize=(8, 5))
    for formula, rows in profiles.items():
        volts = [r["voltage"] for r in rows] + [3.2]
        uptake = [r["na_uptake"] for r in rows]
        uptake = uptake + [uptake[-1]]
        (line,) = ax.step(volts, uptake, where="post", linewidth=2, label=formula)
        # mark the range where the electrolyte itself is stable, if it has one
        for i, r in enumerate(rows):
            if r["products"] == [Composition(formula).reduced_formula]:
                ax.axvspan(r["voltage"], volts[i + 1], alpha=0.15, color=line.get_color(),
                           label=f"{formula} stable range")
    ax.axhline(0, color="grey", linewidth=0.8)
    ax.set_xlim(0, 3.2)
    ax.set_xlabel("Voltage vs Na/Na$^+$ (V)")
    ax.set_ylabel("Na taken up per formula unit\n(negative = Na released)")
    ax.set_title("Reduction and oxidation of sulfide electrolytes (Materials Project, GGA)")
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    return path


def main():
    api_key = get_api_key()
    profiles = {}

    with MPRester(api_key) as mpr:
        for formula, chemsys in ELECTROLYTES.items():
            say("\n" + "=" * 70)
            say(f"{formula}   (system: {'-'.join(chemsys)})")
            say("=" * 70)

            entries = mpr.get_entries_in_chemsys(chemsys)
            pd = PhaseDiagram(entries)
            say(f"Downloaded {len(entries)} entries; {len(pd.stable_entries)} are stable.")

            entry, e_hull = stability(pd, formula)
            if entry is None:
                say(f"{formula} not found in the Materials Project data.")
                continue
            say(f"Most stable {formula}: {getattr(entry, "entry_id", "?")}, "
                f"energy above hull = {e_hull:.1f} meV/atom "
                f"({'stable' if e_hull < 1 else 'metastable'})")

            rows = sodium_profile(pd, formula)
            profiles[formula] = rows

            say("\nProducts in each voltage range vs Na/Na+ (low voltage = sodium-rich, like a Na anode):")
            for i, r in enumerate(rows):
                upper = f"{rows[i + 1]['voltage']:.2f}" if i + 1 < len(rows) else "..."
                say(f"  {r['voltage']:.2f} - {upper} V   {', '.join(r['products'])}")
                say(f"{'':>18}reaction: {r['reaction']}")

            anode_products = [p for p in rows[0]["products"]]
            say(f"\nBand gaps of the products formed at the sodium anode (0 V):")
            for product in anode_products:
                gap, mid = band_gap(mpr, product)
                gap_text = f"{gap:.2f} eV" if gap is not None else "n/a"
                say(f"  {product:<8} {gap_text:>8}  ({mid})  {describe_gap(gap)}")

    if profiles:
        path = plot_profiles(profiles)
        say(f"\nPlot saved as {path}")

    say("\nNotes")
    say("- Compare the Na3SbS4 reactions with Supplementary Table 1 of Yuan et al.,")
    say("  Energy Environ. Sci. 2025, 18, 4288 (DOI 10.1039/D4EE06171C). That table")
    say("  gives voltages vs Na15Sn4/Na+, about 0.1 V above Na/Na+.")
    say("- These are 0 K DFT (GGA) predictions: they show which products can form,")
    say("  not how fast. GGA band gaps are usually lower than measured ones.")

    with open("results.txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(OUTPUT_LINES) + "\n")
    print("Results saved as results.txt")


if __name__ == "__main__":
    main()
