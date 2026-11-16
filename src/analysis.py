"""
Toronto Student Cost of Living — rent + groceries for university students.

What this does
--------------
Loads the sourced figures in data/raw (all CAD, all cited in SOURCES.md),
builds monthly student budgets for eight realistic scenarios, and draws
five charts into visuals/.

How to run
----------
    python src/analysis.py

The same analysis is also in notebooks/toronto_student_costs.ipynb.

Key facts (see SOURCES.md for the full citations)
-------------------------------------------------
* Sitting tenants vs asking rents are different numbers. CMHC's Rental
  Market Survey (Oct 2025) records what current tenants pay in
  purpose-built rentals; Rentals.ca / Urbanation and Statistics Canada's
  asking-rent series record what a new lease costs. Students signing a
  new lease pay the asking rent, not the sitting average.
* Residence fees are quoted per 8-month academic year (Sept-Apr) unless
  noted as 12 months. Monthly figures here divide the annual fee by 8
  (or by 12 where the residence is a 12-month lease).
* Groceries use a cook-at-home student figure of CAD 310-400/month,
  from Statistics Canada's Survey of Household Spending (2023, one-person
  household: $383/month) price-updated to 2025-26 ($309-320/month) and
  Toronto student guides ($297-400/month). Numbeo's Toronto estimates
  run higher ($287-502/month) and are shown separately because Numbeo
  is crowdsourced and its basket differs.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
VISUALS = ROOT / "visuals"

# --- Palette: bright, clean, consistent across every chart -------------------
NAVY = "#14213D"
TEAL = "#0E9594"
CORAL = "#F2545B"
AMBER = "#F2A541"
PURPLE = "#7B61FF"
GREEN = "#2FA84F"
SKY = "#4EA8DE"
GREY = "#6C757D"
LIGHT_GREY = "#E9ECEF"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.edgecolor": GREY,
        "axes.labelcolor": NAVY,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.titlecolor": NAVY,
        "xtick.color": NAVY,
        "ytick.color": NAVY,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    }
)


def cad(axis, decimals=0):
    """Format an axis as Canadian dollars."""
    fmt = f"${{x:,.{decimals}f}}" if decimals else "$ {x:,.0f}"
    axis.set_major_formatter(mticker.FuncFormatter(lambda x, _: fmt.format(x=x)))


def style(ax, title, xlabel):
    ax.set_title(title, loc="left", pad=14)
    ax.set_xlabel(xlabel, fontsize=10)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.tick_params(length=0)
    ax.grid(axis="x", color=LIGHT_GREY, linewidth=0.8)
    ax.set_axisbelow(True)


def footnote(fig, text):
    fig.text(0.01, 0.01, text, fontsize=8, color=GREY, ha="left", va="bottom")


def save(fig, name):
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(VISUALS / name, dpi=200)
    plt.close(fig)
    print(f"saved visuals/{name}")


# --- Load the sourced data ----------------------------------------------------
cmhc = pd.read_csv(RAW / "cmhc_toronto_rents_oct2025.csv")
asking = pd.read_csv(RAW / "asking_rents_toronto.csv")
shared = pd.read_csv(RAW / "shared_room_rent_estimates.csv")
residence = pd.read_csv(RAW / "residence_fees_2025_26.csv")
groceries = pd.read_csv(RAW / "grocery_spending_estimates.csv")
basket = pd.read_csv(RAW / "statcan_grocery_basket_jan2025_jan2026.csv")
movers = pd.read_csv(RAW / "grocery_price_movers_jan2025_jan2026.csv")

# Student grocery figure: cook-at-home range, StatCan-based ($310-400/month).
GROCERY_LOW, GROCERY_MID, GROCERY_HIGH = 310, 355, 400


def main():
    VISUALS.mkdir(parents=True, exist_ok=True)

    # --- 1. Rents -------------------------------------------------------------
    one_bed_sitting = int(cmhc.loc[cmhc.unit_type == "1 bedroom", "avg_rent_cad_oct2025"].iloc[0])
    one_bed_2024 = int(cmhc.loc[cmhc.unit_type == "1 bedroom", "avg_rent_cad_oct2024"].iloc[0])
    one_bed_change = (one_bed_sitting - one_bed_2024) / one_bed_2024 * 100
    print(f"CMHC 1-bed sitting rent: ${one_bed_sitting:,} (Oct 2025), "
          f"up {one_bed_change:.1f}% from ${one_bed_2024:,} (Oct 2024)")

    rent_bars = [
        ("Room in a shared unit\n(asking, Q2 2026)", 840, "Asking rent"),
        ("Studio — sitting tenant\n(CMHC, Oct 2025)", 1491, "Sitting tenant"),
        ("1 bed — sitting tenant\n(CMHC, Oct 2025)", 1761, "Sitting tenant"),
        ("2 bed — sitting tenant\n(CMHC, Oct 2025)", 2045, "Sitting tenant"),
        ("1 bed — new lease (asking)\n(StatCan, Q2 2026)", 2090, "Asking rent"),
        ("2 bed — new lease (asking)\n(Rentals.ca, Oct 2025)", 2890, "Asking rent"),
    ]
    rent_df = pd.DataFrame(rent_bars, columns=["housing", "rent_cad", "kind"]).sort_values("rent_cad")
    colours = {"Asking rent": CORAL, "Sitting tenant": TEAL}
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.barh(rent_df.housing, rent_df.rent_cad,
            color=[colours[k] for k in rent_df.kind], height=0.62)
    for i, v in enumerate(rent_df.rent_cad):
        ax.text(v + 45, i, f"${v:,}", va="center", fontsize=11, fontweight="bold", color=NAVY)
    ax.set_xlim(0, 3350)
    cad(ax.xaxis)
    style(ax, "Monthly rent in Toronto — what students actually pay", "CAD per month")
    ax.legend(handles=[
        plt.Rectangle((0, 0), 1, 1, color=TEAL, label="Sitting tenant (CMHC, Oct 2025)"),
        plt.Rectangle((0, 0), 1, 1, color=CORAL, label="Asking rent — a new lease costs more"),
    ], loc="lower right", frameon=False, fontsize=9)
    footnote(fig, "Sources: CMHC Rental Market Survey Oct 2025; Statistics Canada table 46-10-0092-01 (Q2 2026); "
                  "Rentals.ca / Urbanation National Rent Report Oct 2025.")
    save(fig, "rent_by_housing_type.png")

    # --- 2. Grocery basket, Jan 2026 ------------------------------------------
    basket["total_jan2025"] = basket.price_jan2025_cad.sum()
    basket["total_jan2026"] = basket.price_jan2026_cad.sum()
    basket_total_25 = basket.price_jan2025_cad.sum()
    basket_total_26 = basket.price_jan2026_cad.sum()
    basket_change = (basket_total_26 - basket_total_25) / basket_total_25 * 100
    print(f"15-staple basket: ${basket_total_25:.2f} (Jan 2025) -> ${basket_total_26:.2f} "
          f"(Jan 2026), +{basket_change:.1f}%")

    b = basket.sort_values("price_jan2026_cad")
    fig, ax = plt.subplots(figsize=(10, 6.2))
    ax.barh(b["item"], b.price_jan2026_cad, color=TEAL, height=0.62)
    for i, v in enumerate(b.price_jan2026_cad):
        ax.text(v + 0.25, i, f"${v:.2f}", va="center", fontsize=10, fontweight="bold", color=NAVY)
    ax.set_xlim(0, 17.5)
    cad(ax.xaxis, decimals=0)
    style(ax, "A student's grocery basket — 15 staples, January 2026 prices",
          "CAD per item (national median price)")
    ax.text(0.99, 0.04,
            f"Whole basket: CAD {basket_total_26:.2f}  (was CAD {basket_total_25:.2f} in Jan 2025, +{basket_change:.1f}%)",
            transform=ax.transAxes, ha="right", fontsize=10, fontweight="bold", color=NAVY)
    footnote(fig, "Source: Statistics Canada table 18-10-0002-01 (average retail prices for food), "
                  "national medians, via Renardo Cuisine (Jan 2025 - Jan 2026).")
    save(fig, "grocery_basket_jan2026.png")

    # --- 3. Biggest grocery price movers --------------------------------------
    movers["pct_change"] = (movers.price_jan2026_cad / movers.price_jan2025_cad - 1) * 100
    m = movers.sort_values("pct_change")
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.barh(m["item"], m["pct_change"],
            color=[CORAL if v > 0 else GREEN for v in m["pct_change"]], height=0.62)
    for i, v in enumerate(m["pct_change"]):
        ax.text(v + (1.5 if v > 0 else -1.5), i, f"{v:+.0f}%",
                va="center", ha="left" if v > 0 else "right",
                fontsize=11, fontweight="bold", color=NAVY)
    ax.axvline(0, color=NAVY, linewidth=1)
    ax.set_xlim(-48, 55)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}%"))
    style(ax, "Grocery prices that moved most — January 2025 to January 2026",
          "Price change (%)")
    footnote(fig, "Source: Statistics Canada table 18-10-0002-01, national median prices, via Renardo Cuisine. "
                  "Across all 92 tracked items the average change was +4.2%.")
    save(fig, "grocery_price_changes.png")

    # --- 4. Monthly budgets by scenario ---------------------------------------
    scenarios = pd.DataFrame([
        # scenario, rent, food (0 = included in rent)
        ("Shared room — outer boroughs", 850, GROCERY_MID),
        ("Shared room — downtown / near campus", 1100, GROCERY_MID),
        ("Solo 1-bed — sitting tenant", 1761, GROCERY_MID),
        ("Solo 1-bed — new lease (asking)", 2156, GROCERY_MID),
        ("U of T residence — Innis (no meal plan)", 1706, GROCERY_MID),
        ("U of T residence — Chestnut (food incl.)", 3275, 0),
        ("TMU residence (room + meal plan)", 1469, 785),
        ("York residence (room + dining)", 1429, 672),
    ], columns=["scenario", "rent_cad", "food_cad"])
    scenarios["total_cad"] = scenarios.rent_cad + scenarios.food_cad
    scenarios = scenarios.sort_values("total_cad")

    fig, ax = plt.subplots(figsize=(10, 6.0))
    ax.barh(scenarios.scenario, scenarios.rent_cad, color=NAVY, height=0.6, label="Rent / residence")
    ax.barh(scenarios.scenario, scenarios.food_cad, left=scenarios.rent_cad,
            color=AMBER, height=0.6, label="Groceries / meal plan")
    for i, row in enumerate(scenarios.itertuples()):
        ax.text(row.total_cad + 60, i, f"${row.total_cad:,.0f}", va="center",
                fontsize=11, fontweight="bold", color=NAVY)
    ax.set_xlim(0, 3850)
    cad(ax.xaxis)
    style(ax, "A student's month in Toronto — rent + food by scenario", "CAD per month")
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    footnote(fig, "Rent: CMHC Oct 2025; StatCan Q2 2026; Rentals.ca Oct 2025; U of T / TMU / York residence fees 2025-26.\n"
                  "Groceries: CAD $355/month (midpoint of the $310-400 StatCan-based range). Residences are 8-month terms.")
    save(fig, "monthly_budget_scenarios.png")

    # --- 5. Residence cost by university (room + food, monthly) ---------------
    residence_monthly = pd.DataFrame([
        ("U of T — Innis\n(room only + groceries)", 1706 + GROCERY_LOW, 1706 + GROCERY_HIGH),
        ("U of T — Chestnut\n(room + meal plan)", 26202 / 8, 26202 / 8),
        ("U of T — Trinity\n(room + meal plan)", 19714 / 8, 22405 / 8),
        ("TMU — residence\n(room + meal plan)", 8731 / 8 + 5320 / 8, 14769 / 8 + 7239 / 8),
        ("York — traditional single\n(room + dining)", 10090 / 8 + 3800 / 8, 11310 / 8 + 6950 / 8),
        ("York — suite single\n(room + dining)", 10554 / 8 + 3800 / 8, 12776 / 8 + 6950 / 8),
    ], columns=["option", "low_cad", "high_cad"])
    residence_monthly["mid_cad"] = (residence_monthly.low_cad + residence_monthly.high_cad) / 2
    residence_monthly = residence_monthly.sort_values("mid_cad")

    fig, ax = plt.subplots(figsize=(10, 5.6))
    y = range(len(residence_monthly))
    ax.barh(y, residence_monthly.high_cad - residence_monthly.low_cad,
            left=residence_monthly.low_cad, color=SKY, height=0.55, alpha=0.55)
    ax.scatter(residence_monthly.mid_cad, y, color=PURPLE, s=70, zorder=3)
    for i, row in enumerate(residence_monthly.itertuples()):
        label = (f"CAD {row.low_cad:,.0f} – CAD {row.high_cad:,.0f}" if row.high_cad > row.low_cad
                 else f"CAD {row.low_cad:,.0f}")
        ax.text(row.high_cad + 60, i, label, va="center", fontsize=10,
                fontweight="bold", color=NAVY)
    ax.set_yticks(list(y))
    ax.set_yticklabels(residence_monthly.option, fontsize=10)
    ax.set_xlim(0, 3900)
    cad(ax.xaxis)
    style(ax, "On-campus living — monthly cost (room + food) by university",
          "CAD per month, 8-month academic year")
    footnote(fig, "Sources: U of T residence fees 2025-26; TMU International Overview 2026; "
                  "York University 2026-27 Handbook. Dots mark the midpoint of each range.")
    save(fig, "residence_by_university.png")

    # --- Headline numbers -------------------------------------------------------
    print("\nHEADLINE (monthly, CAD)")
    print(f"  Shared room:            ${840:,} - ${1100:,}  (StatCan Q2 2026 asking; student guides)")
    print(f"  1-bed, sitting tenant:  ${one_bed_sitting:,}  (CMHC, Oct 2025)")
    print(f"  1-bed, new lease:       $2,090 - $2,222  (StatCan Q2 2026 / Rentals.ca Nov 2025)")
    print(f"  Groceries (cook at home): ${GROCERY_LOW} - ${GROCERY_HIGH}  (StatCan-based)")
    print(f"  Groceries (Numbeo Toronto): $287 - $502  (crowdsourced, wide range)")
    print(f"  Cheapest realistic month: ${850 + GROCERY_LOW:,}  (shared room + groceries)")
    print(f"  Solo 1-bed month:       ${1761 + GROCERY_MID:,} - ${2156 + GROCERY_MID:,}")
    scenarios.to_csv(ROOT / "outputs" / "scenario_budgets.csv", index=False)
    print("saved outputs/scenario_budgets.csv")


if __name__ == "__main__":
    main()
