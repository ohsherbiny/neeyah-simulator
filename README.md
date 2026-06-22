# Neeyah Payment Simulator

An interactive calculator for estimating the monthly cost of a Neeyah
diminishing-musharaka home purchase during the first year.

**Live app: https://neeyah-simulator.streamlit.app**

In a diminishing-musharaka arrangement you and Neeyah co-own the home. You pay
rent on the share Neeyah still owns and gradually buy that share out over the
term, so the rent portion falls month by month as your ownership grows. This tool
makes that month-by-month picture concrete.

## What it shows

You enter the home price, your starting ownership, the rent rate, property tax,
insurance, an upkeep reserve, and the term. The app then breaks each month's cost
into three layers:

- **No equity**: rent on Neeyah's share plus your ownership share of property tax
  and insurance. This builds no equity.
- **Contract + buyout**: the above plus a planned monthly buyout of Neeyah's
  share.
- **Planning total**: the above plus a resident-only routine-upkeep reserve.

It also charts where the payment goes each month and shows major repairs as a
separate lump-sum exposure (sized to your ownership share), since those are lumpy
capital events rather than a monthly bill.

## Assumptions and limitations

This is a deliberately simple first-year model. It assumes a flat home value, a
fixed rent rate, and a linear buyout pace, and it covers months 1 through 12 only.
It does not yet model appreciation, the annual revaluation of the buyout, the
annual rent review, or years 2 through 15. Every assumption is editable in the
sidebar so you can substitute your own numbers.

## Run locally

```
pip install -r requirements.txt
python -m streamlit run neeyah_payment_simulator.py
```

## Disclaimer

This is an independent, unofficial tool for rough estimation. It is not
affiliated with, endorsed by, or produced by Neeyah, and it is not financial,
legal, or religious advice. Confirm all figures and contract terms directly with
the provider before relying on them.
