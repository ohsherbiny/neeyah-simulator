#!/usr/bin/env python
"""Neeyah payment simulator. Year 1, month to month.

Scope of this iteration:
  * Year 1 only (months 1-12).
  * Rent decreases month to month as you buy out Neeyah's share (continuous
    monthly recompute, not an annual step).
  * Contract + planned buyout = rent + buyout + your share of tax and insurance.
  * Planning total adds a resident-only routine-upkeep reserve.
  * Major repairs are a separate lump-sum exposure, not a monthly cost.
    Routine maintenance is excluded entirely.
  * Flat home value and a fixed rent rate. No appreciation or annual rent review yet.
  * Linear buyout pace (funding / term).
"""
import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Neeyah Payment Simulator, Year 1", layout="wide")

# Series names used across KPIs, charts, and the table.
#   NEEYAH = rent + your share of tax/insurance (builds no equity)
#   CONTRACT = NEEYAH + planned buyout
#   PLANNING = CONTRACT + resident-only routine-upkeep reserve
NEEYAH = "No equity"
CONTRACT = "Contract + buyout"
PLANNING = "Planning total"
NAVY, AMBER, GREEN = "#1F3864", "#9C6500", "#2E7D32"


# ----------------------------------------------------------------------------- inputs
st.sidebar.caption("Unofficial test tool. Not affiliated with Neeyah.")
st.sidebar.header("Inputs")
st.sidebar.caption("Edit anything; everything recomputes live.")

price = st.sidebar.number_input(
    "Home price ($)", min_value=100_000, max_value=600_000, value=300_000, step=5_000,
    help="The home purchase price.")
down = st.sidebar.slider(
    "Down payment / starting ownership (%)", min_value=10.0, max_value=40.0, value=20.0,
    step=1.0, help="Your share at closing.") / 100
rent_rate = st.sidebar.slider(
    "Rent rate (% of value / month)", min_value=0.55, max_value=0.85, value=0.73,
    step=0.01, help="Monthly rent as a percent of home value.") / 100
tax_rate = st.sidebar.slider(
    "Property tax (% / year)", min_value=1.0, max_value=2.25, value=1.75,
    step=0.05, help="Set this to your local effective property-tax rate.") / 100
insurance = st.sidebar.number_input(
    "Insurance ($ / year)", min_value=800, max_value=3_000, value=1_750, step=50,
    help="Annual homeowners insurance. Split by ownership %.")
upkeep_rate = st.sidebar.slider(
    "Routine upkeep reserve (% of value / year)", min_value=0.0, max_value=1.5, value=0.5,
    step=0.1, help="Resident-only planning reserve for ordinary upkeep and small fixes. "
                   "Major repairs are separate.") / 100
term = st.sidebar.number_input(
    "Term (months, for buyout pace)", min_value=120, max_value=360, value=180, step=12,
    help="Neeyah's term is 180 (15 yrs). Sets the linear buyout pace = Neeyah's share / term.")

# ----------------------------------------------------------------------------- model
def build_year1(price, down, rent_rate, tax_rate, insurance, upkeep_rate, term):
    """Month-by-month for year 1. Rent is charged on Neeyah's share at the start
    of each month; that month's buyout then shrinks their share for the next."""
    full_market_rent = price * rent_rate           # rent on the whole house
    buyout = price * (1 - down) / term             # level $ (flat value, linear pace)
    step = (1 - down) / term                       # ownership gained per month
    upkeep = price * upkeep_rate / 12              # resident-only planning reserve

    rows = []
    for m in range(1, 13):
        ownership = down + (m - 1) * step          # your share entering month m
        neeyah_share = 1 - ownership
        rent = full_market_rent * neeyah_share     # you pay rent only on their share
        tax = price * tax_rate / 12 * ownership    # your share of carry costs
        ins = insurance / 12 * ownership
        rows.append(dict(
            Month=m, Ownership=ownership, **{"Neeyah share": neeyah_share},
            Rent=rent, Buyout=buyout, Tax=tax, Insurance=ins,
            **{"Routine upkeep": upkeep, NEEYAH: rent + tax + ins,
               CONTRACT: rent + tax + ins + buyout,
               PLANNING: rent + tax + ins + buyout + upkeep}))
    return pd.DataFrame(rows)


df = build_year1(price, down, rent_rate, tax_rate, insurance, upkeep_rate, term)


# ----------------------------------------------------------------------------- header + KPIs
st.warning(
    "**Unofficial test tool.** This is an independent experiment and is **not "
    "affiliated with, endorsed by, or produced by Neeyah**. The numbers are rough "
    "estimates, not financial, legal, or religious advice. Confirm all figures and "
    "contract terms directly with the provider.",
    icon="⚠️")
st.title("Neeyah Payment Simulator, Year 1")
st.caption(
    "Diminishing musharaka, month to month. Rent falls as you buy out Neeyah's share. "
    "Flat home value, fixed rent rate, linear buyout, year 1 only.")

m1, m12 = df.iloc[0], df.iloc[-1]
year_total = df[PLANNING].sum()
avg = df[PLANNING].mean()
gap = m1[CONTRACT] - m1[NEEYAH]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Month 1 planning total", f"${m1[PLANNING]:,.0f}")
c2.metric("Month 12 planning total", f"${m12[PLANNING]:,.0f}",
          delta=f"-${m1[PLANNING] - m12[PLANNING]:,.0f} over the year", delta_color="inverse")
c3.metric("Year-1 average / mo", f"${avg:,.0f}")
c4.metric("Year-1 total paid", f"${year_total:,.0f}")

st.markdown(
    f"No equity (rent + your tax/insurance, no buyout): **\\${m1[NEEYAH]:,.0f}/mo**.  "
    f"Contract + planned buyout: **\\${m1[CONTRACT]:,.0f}/mo**.  "
    f"Planning total with routine upkeep: **\\${m1[PLANNING]:,.0f}/mo**.  "
    f"The buyout component is **\\${gap:,.0f}/mo**.")


# ----------------------------------------------------------------------------- chart 1: the two lines
st.subheader("Monthly layers")
yaxis = st.radio(
    "Y-axis", ["Shared axis", "Split axes"], horizontal=True, label_visibility="collapsed",
    help="Shared puts both lines on one scale so the gap is readable. "
         "Split gives each line its own axis to show its slope.")

if yaxis.startswith("Shared"):
    line_df = df.melt(id_vars="Month", value_vars=[PLANNING, CONTRACT, NEEYAH],
                      var_name="Measure", value_name="Monthly $")
    chart = (alt.Chart(line_df)
             .mark_line(point=True)
             .encode(
                 x=alt.X("Month:O", title="Month (year 1)"),
                 y=alt.Y("Monthly $:Q", title="$ / month", scale=alt.Scale(zero=False)),
                 color=alt.Color("Measure:N", title=None,
                                 scale=alt.Scale(domain=[PLANNING, CONTRACT, NEEYAH],
                                                 range=[GREEN, NAVY, AMBER])),
                 tooltip=["Month", alt.Tooltip("Monthly $:Q", format="$,.0f"), "Measure"])
             .properties(height=340))
else:
    # Two stacked panels, each auto-scaled to its own y-axis. Overlaying them on a
    # single dual-axis plot makes them coincide (same declining shape), so they are
    # split into separate panels sharing the x-axis. Each slope is then readable.
    #
    # Vega-Lite parses encoding field names as access paths, so a special character
    # in a field name can break the parser at render time. Plot against simple field
    # names and put the display labels in the axis titles.
    sdf = df[["Month", PLANNING, CONTRACT, NEEYAH]].rename(
        columns={PLANNING: "plan", CONTRACT: "contract", NEEYAH: "noeq"})
    p_plan = (alt.Chart(sdf).mark_line(point=True, color=GREEN)
              .encode(x=alt.X("Month:O", title=None),
                      y=alt.Y("plan:Q", scale=alt.Scale(zero=False),
                              axis=alt.Axis(title=f"{PLANNING}  ($/mo)", titleColor=GREEN)),
                      tooltip=["Month", alt.Tooltip("plan:Q", title=PLANNING, format="$,.0f")])
              .properties(height=140))
    p_contract = (alt.Chart(sdf).mark_line(point=True, color=NAVY)
              .encode(x=alt.X("Month:O", title=None),
                      y=alt.Y("contract:Q", scale=alt.Scale(zero=False),
                              axis=alt.Axis(title=f"{CONTRACT}  ($/mo)", titleColor=NAVY)),
                      tooltip=["Month", alt.Tooltip("contract:Q", title=CONTRACT, format="$,.0f")])
              .properties(height=140))
    p_noeq = (alt.Chart(sdf).mark_line(point=True, color=AMBER, strokeDash=[4, 3])
              .encode(x=alt.X("Month:O", title="Month (year 1)"),
                      y=alt.Y("noeq:Q", scale=alt.Scale(zero=False),
                              axis=alt.Axis(title=f"{NEEYAH}  ($/mo)", titleColor=AMBER)),
                      tooltip=["Month", alt.Tooltip("noeq:Q", title=NEEYAH, format="$,.0f")])
              .properties(height=140))
    chart = alt.vconcat(p_plan, p_contract, p_noeq).resolve_scale(y="independent")

st.altair_chart(chart, width="stretch")
st.caption(
    f"{PLANNING} (green) adds resident-only routine upkeep to {CONTRACT.lower()} (navy). "
    f"{NEEYAH} (amber) excludes the buyout. Major repairs are separate exposure below.")


# ----------------------------------------------------------------------------- chart 2: stacked components
st.subheader("Where the planning total goes, month by month")
comp_df = df.melt(id_vars="Month",
                  value_vars=["Rent", "Buyout", "Tax", "Insurance", "Routine upkeep"],
                  var_name="Component", value_name="Monthly $")
# Pin the stack order: buyout on the bottom, rent on top.
stack_bottom_to_top = ["Buyout", "Tax", "Insurance", "Routine upkeep", "Rent"]
colors = {"Rent": "#2E75B6", "Buyout": NAVY, "Tax": AMBER,
          "Insurance": "#C6A700", "Routine upkeep": GREEN}
comp_df["stack_order"] = comp_df["Component"].map(
    {c: i for i, c in enumerate(stack_bottom_to_top)})
legend_order = list(reversed(stack_bottom_to_top))  # top-to-bottom to match the stack
bars = (alt.Chart(comp_df)
        .mark_bar()
        .encode(
            x=alt.X("Month:O", title="Month (year 1)"),
            y=alt.Y("Monthly $:Q", title="$ / month"),
            color=alt.Color("Component:N", sort=legend_order,
                            scale=alt.Scale(domain=legend_order,
                                            range=[colors[c] for c in legend_order])),
            order=alt.Order("stack_order:Q"),
            tooltip=["Month", "Component", alt.Tooltip("Monthly $:Q", format="$,.0f")]))
# Total label above each bar (the stack height = planning total that month).
totals = df[["Month", PLANNING]].rename(columns={PLANNING: "total"})
labels = (alt.Chart(totals).mark_text(dy=-6, fontWeight="bold", color=NAVY)
          .encode(x=alt.X("Month:O"), y=alt.Y("total:Q"),
                  text=alt.Text("total:Q", format="$,.0f")))
stack = alt.layer(bars, labels).properties(height=340)
st.altair_chart(stack, width="stretch")
st.caption("Total above each bar is the monthly planning total. Routine upkeep is resident-only; "
           "major repairs remain outside the monthly stack.")


# ----------------------------------------------------------------------------- major-repair exposure
st.subheader("Major-repair exposure (not a monthly cost)")
repair_cost = st.number_input(
    "Representative major repair ($)", min_value=2_000, max_value=40_000, value=15_000, step=1_000,
    help="A lumpy capital event, not a monthly bill (roof ~$15K, HVAC ~$8-12K). "
         "Your cash hit = your ownership %; Neeyah covers the rest.")
own1, own12 = m1["Ownership"], m12["Ownership"]
e1, e2, e3 = st.columns(3)
e1.metric(f"Your share now ({own1:.0%})", f"${repair_cost * own1:,.0f}")
e2.metric(f"Your share by month 12 ({own12:.1%})", f"${repair_cost * own12:,.0f}")
e3.metric("Neeyah covers (now)", f"${repair_cost * (1 - own1):,.0f}")
st.caption(
    "If this repair happens you pay your ownership share and Neeyah pays the rest; your share rises "
    "as you buy in. Routine maintenance (filters, lawn, small fixes) is on you and is not modeled here. "
    "The threshold between occupant-only and shared-with-Neeyah repairs is not yet confirmed.")


# ----------------------------------------------------------------------------- table
with st.expander("Month-by-month table"):
    show = df.copy()
    show["Ownership"] = (show["Ownership"] * 100).map("{:.2f}%".format)
    show["Neeyah share"] = (show["Neeyah share"] * 100).map("{:.2f}%".format)
    for col in ["Rent", "Buyout", "Tax", "Insurance", "Routine upkeep",
                NEEYAH, CONTRACT, PLANNING]:
        show[col] = show[col].map("${:,.0f}".format)
    st.dataframe(show, hide_index=True, width="stretch")


# ----------------------------------------------------------------------------- assumptions
with st.expander("Assumptions and limits"):
    st.markdown(
        f"""
This iteration (year 1):
- Rent recomputed monthly on Neeyah's current share: `full market rent x (1 - ownership)`.
  Full market rent = `price x {rent_rate:.2%}`.
- Buyout is linear at a flat home value: `price x (1 - {down:.0%}) / {term}` =
  **\\${price * (1 - down) / term:,.0f}/mo**, level all year.
- Taxes and insurance split by ownership % (grows from {down:.0%} as you buy in).
- Routine upkeep is a resident-only planning reserve: `price x {upkeep_rate:.2%} / 12` =
  **\\${price * upkeep_rate / 12:,.0f}/mo**. It is not a payment to Neeyah.
- Planning total = contract rent + planned buyout + your tax/insurance share + routine upkeep.
- Major repairs are NOT in the monthly planning total. They are lumpy capital events shown as a
  separate exposure: your cash hit = ownership % of the repair, Neeyah covers the rest.
- Routine maintenance (filters, lawn, small fixes) is on you and is not modeled. The threshold
  between occupant-only and shared-with-Neeyah repairs is not yet confirmed.

Not modeled yet (later iterations):
- Home appreciation/depreciation and the annual revaluation of the buyout (increases capped +5%/yr).
- The annual rent review (rate reset from public data, capped +5%/yr).
- Years 2-15 (the full declining curve to free-and-clear ownership).
Open question: whether rent steps down monthly (assumed here) or is held and
reset at the annual review. Same downward trend either way; smooth vs. stepped.
""")
