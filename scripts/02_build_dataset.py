"""Build the analytical datasets from the unmodified raw files in data/raw/.

Outputs (data/processed/):
  grz_yields_weekly.csv    BoZ "Govt Securities Yield Rates" table, tidy, 2000-2026
  grz_monthly_panel.csv    month-end yields by tenor + policy rate, inflation,
                           K/USD, US 1-year yield, outstanding bonds by tenor
  bond_auctions.csv        one row per tenor per GRZ bond auction, 2017-2026,
                           parsed from BoZ results PDFs (amounts, price, coupon, yield)
  grz_fixed_income.sqlite  SQLite database of the above, used by sql/*.sql

Run from the repository root:  python scripts/02_build_dataset.py
"""
import datetime as dt
import json
import pathlib
import re
import sqlite3
import subprocess

import numpy as np
import openpyxl
import pandas as pd

RAW = pathlib.Path("data/raw")
OUT = pathlib.Path("data/processed")
XLSX = RAW / "boz_fortnightly_timeseries_2026-11-13.xlsx"

TENOR_COLS = ["28d", "91d", "182d", "273d", "364d", "tbill_wavg",
              "12m", "18m", "2y", "3y", "5y", "7y", "10y", "15y", "bond_wavg"]
KEEP = ["91d", "182d", "273d", "364d", "2y", "3y", "5y", "7y", "10y", "15y"]


def num(x):
    """Excel cell -> float; 'N/A', blanks and text become NaN."""
    if isinstance(x, (int, float)) and not isinstance(x, bool):
        return float(x)
    return np.nan


def rows(ws):
    return [r for r in ws.iter_rows(values_only=True)]


def weekly_yields(wb):
    out = []
    for r in rows(wb["Govt Securities Yield Rates"]):
        if isinstance(r[0], dt.datetime):
            out.append([r[0].date()] + [num(v) for v in r[1:16]])
    df = pd.DataFrame(out, columns=["date"] + TENOR_COLS)
    df["date"] = pd.to_datetime(df["date"])
    return df


def policy_rate(wb):
    """BoZ Policy Rate (introduced 3 April 2012). Old template to Feb 2023, new after."""
    pr = []
    for r in rows(wb["Old Templat Bank Interest Rates"]):
        if isinstance(r[0], dt.datetime) and r[0] >= dt.datetime(2012, 5, 1) and num(r[15]) == num(r[15]):
            pr.append((r[0], num(r[15])))
    for r in rows(wb["New Templat BankInterest Rates "]):
        if isinstance(r[1], dt.datetime) and num(r[3]) == num(r[3]):
            pr.append((r[1], num(r[3])))
    s = pd.DataFrame(pr, columns=["date", "policy_rate"]).drop_duplicates("date", keep="last")
    s["date"] = pd.to_datetime(s["date"])
    m = s.set_index("date")["policy_rate"].resample("ME").last()
    # BoZ MPR decisions (JSON, Nov 2020 onward) are used to cross-check in DATA_SOURCES.md
    return m


def inflation(wb):
    out = []
    for r in rows(wb["Inflation"]):
        if isinstance(r[1], dt.datetime):
            out.append((r[1], num(r[2]), num(r[6]), num(r[7]), num(r[8])))
    df = pd.DataFrame(out, columns=["date", "cpi", "infl_yoy", "infl_food_yoy", "infl_nonfood_yoy"])
    # BoZ stamps some months on the 2nd-7th day; every row is one calendar month
    df["date"] = pd.to_datetime(df["date"]).dt.to_period("M").dt.to_timestamp("M")
    return df.groupby("date").last()


def kusd(wb):
    out = []
    for r in wb["BoZ Mid Rates "].iter_rows(max_col=3, values_only=True):
        if isinstance(r[0], dt.datetime) and num(r[1]) == num(r[1]):
            out.append((r[0], num(r[1])))
    s = pd.DataFrame(out, columns=["date", "kusd"]).set_index("date")["kusd"]
    return pd.DataFrame({"kusd_eop": s.resample("ME").last(), "kusd_avg": s.resample("ME").mean()})


def outstanding(wb):
    out = []
    for r in rows(wb["Government Bond Transactions"]):
        if isinstance(r[0], dt.datetime):
            out.append([r[0]] + [num(v) for v in r[13:20]])
    df = pd.DataFrame(out, columns=["date", "out_2y", "out_3y", "out_5y", "out_7y",
                                    "out_10y", "out_15y", "out_total"]).set_index("date")
    return df.resample("ME").last()


def bank_claims(wb):
    out = []
    for r in rows(wb["Banking system claims on GRZ"]):
        if isinstance(r[1], dt.datetime):
            out.append((r[1], num(r[8]), num(r[9])))
    df = pd.DataFrame(out, columns=["date", "cb_tbills", "cb_grz_securities"]).set_index("date")
    return df.resample("ME").last()


def us_1y():
    s = pd.read_csv(RAW / "fred_GS1.csv", parse_dates=["observation_date"])
    s["date"] = s["observation_date"].dt.to_period("M").dt.to_timestamp("M")
    return s.set_index("date")["GS1"].rename("us_1y")


def latest_auction_from_jsonapi():
    """Structured fields of the newest auction (08/2026/BA, 20 Nov 2026), which is
    after the 13 Nov 2026 end of the xlsx. Adds the first 20-year observation."""
    pages = json.load(open(RAW / "boz_bond_auctions_jsonapi.json"))
    inc = [x for p in pages for x in p.get("included", [])]
    res = {}
    for x in inc:
        if not x["type"].startswith("paragraph--") or x["attributes"].get("parent_id") != "115773":
            continue
        a = x["attributes"]
        tenor = next(v for k, v in a.items() if k.endswith("tenor"))
        yld = next(v for k, v in a.items() if k.endswith("yield_rate"))
        key = {"2_years": "2y", "3_years": "3y", "7_years": "7y", "10_years": "10y",
               "15_years": "15y", "20_year": "20y"}[tenor]
        res[key] = float(yld)
    return res


# ---------------------------------------------------------------------------
# Auction results PDFs
# ---------------------------------------------------------------------------
AMT = re.compile(r"K\s?([\d,]+\.?\d*)\s?Mn")
RANGE = re.compile(r"(\d+\.\d+)\s*[-–]\s*(\d+\.\d+)")
ROW = re.compile(r"^\s*(\d+)\s+(Years?|Months)?\s*(ZM\d{10})(.*)$")  # "Years" can wrap to next line
DATE = re.compile(r"held on\s+(?:\w+day,\s+)?(.+?\d{4})", re.I)


def parse_pdf(path):
    txt = subprocess.run(["pdftotext", "-layout", str(path), "-"],
                         capture_output=True, text=True).stdout
    m = DATE.search(txt)
    held = None
    if m:
        s = re.sub(r"(\d+)(st|nd|rd|th)", r"\1", m.group(1)).replace(",", " ")
        s = re.sub(r"\s+", " ", s).strip()
        for fmt in ("%B %d %Y", "%d %B %Y"):
            try:
                held = dt.datetime.strptime(s, fmt).date()
            except ValueError:
                pass
    header = txt.upper()
    fmt = ("dirty_price" if "DIRTY" in header else
           "price_first" if "PRICE" in header else "coupon_first")
    out = []
    for line in txt.splitlines():
        r = ROW.match(line)
        if not r:
            continue
        n, unit, isin, rest = r.groups()
        years = int(n) / (12 if (unit or "").startswith("Month") else 1)
        amts = [float(a.replace(",", "")) for a in AMT.findall(rest)]
        tail = AMT.split(rest)[-1] if amts else rest
        rngs = RANGE.findall(tail)
        singles = [float(x) for x in re.findall(r"(?<![\d.\-–])(\d+\.\d+)(?![\d]*\s*[-–]\s*\d)",
                                               RANGE.sub(" ", tail))]
        rec = {"file": path.name, "auction_date": held, "tenor_years": years, "isin": isin,
               "format": fmt, "n_amounts": len(amts)}
        rec["offered_mn"] = amts[0] if amts else np.nan
        if len(amts) == 5:      # offered, bid face, bid cost, alloc face, alloc cost
            rec.update(bid_face_mn=amts[1], bid_cost_mn=amts[2], alloc_face_mn=amts[3], alloc_cost_mn=amts[4])
        elif len(amts) == 4:    # offered, bid face, alloc face, alloc cost
            rec.update(bid_face_mn=amts[1], bid_cost_mn=np.nan, alloc_face_mn=amts[2], alloc_cost_mn=amts[3])
        elif len(amts) == 3:    # offered, bid face, alloc face (par issues)
            rec.update(bid_face_mn=amts[1], bid_cost_mn=np.nan, alloc_face_mn=amts[2], alloc_cost_mn=np.nan)
        rec["succ_low"], rec["succ_high"] = (float(rngs[0][0]), float(rngs[0][1])) if rngs else (np.nan, np.nan)
        rec["price"] = rec["coupon"] = rec["cutoff_yield"] = np.nan
        if fmt == "price_first" and len(singles) >= 3:     # price, yield, [ranges], coupon
            rec["price"], rec["cutoff_yield"], rec["coupon"] = singles[0], singles[1], singles[-1]
        elif fmt == "dirty_price" and len(singles) >= 3:   # dirty price, coupon, yield
            rec["price"], rec["coupon"], rec["cutoff_yield"] = singles[:3]
        elif fmt == "coupon_first" and len(singles) >= 2:  # coupon, yield (par issues)
            rec["coupon"], rec["cutoff_yield"] = singles[:2]
            rec["price"] = 100.0 if singles[0] == singles[1] else np.nan
        if np.isnan(rec["cutoff_yield"]):                 # Feb 2026 format: blank columns
            rec["cutoff_yield"] = rec["succ_high"]
        out.append(rec)
    return out


def auctions():
    recs = []
    for p in sorted((RAW / "bond_results").glob("*.pdf")):
        recs += parse_pdf(p)
    df = pd.DataFrame(recs).drop_duplicates(["auction_date", "isin", "tenor_years"])
    df["qc_flag"] = "ok"
    df.loc[(df["cutoff_yield"] - df["succ_high"]).abs() > 0.01, "qc_flag"] = "yield_range_mismatch"
    df.loc[df["alloc_face_mn"] == 0, "qc_flag"] = "zero_allocation"
    df.loc[df["n_amounts"] < 3, "qc_flag"] = "layout_unparsed"
    bad = df["qc_flag"].isin(["zero_allocation", "layout_unparsed"]) | (
        (df["qc_flag"] == "yield_range_mismatch") & ((df["cutoff_yield"] - df["succ_high"]).abs() > 1))
    df.loc[bad, ["cutoff_yield", "price"]] = np.nan
    df["bid_to_offer"] = df["bid_face_mn"] / df["offered_mn"]
    df["alloc_to_offer"] = df["alloc_face_mn"] / df["offered_mn"]
    return df.sort_values(["auction_date", "tenor_years"])


THIN_MN = 1.0  # allocations below K1 million are treated as uninformative prices


def drop_thin_auctions(panel, auc):
    """Blank month-end bond yields that come from an auction in which less than
    K1 million (face) was allotted for that tenor, e.g. 15-year in June 2019
    (K0.003 million). Such cut-off yields are not market-clearing prices. The
    original values are kept in raw_<tenor> columns and listed in
    data/processed/thin_auction_months.csv."""
    a = auc.copy()
    a["month"] = pd.to_datetime(a["auction_date"]).dt.to_period("M").dt.to_timestamp("M")
    a["alloc"] = a["alloc_face_mn"].fillna(0)
    thin = a[a["alloc"] < THIN_MN][["month", "tenor_years", "isin", "alloc_face_mn", "cutoff_yield"]]
    thin.to_csv(OUT / "thin_auction_months.csv", index=False, float_format="%.4f")
    tmap = {2: "2y", 3: "3y", 5: "5y", 7: "7y", 10: "10y", 15: "15y"}
    for col in tmap.values():
        panel[f"raw_{col}"] = panel[col]
    for _, r in thin.iterrows():
        col = tmap.get(int(r["tenor_years"]))
        if col and r["month"] in panel.index:
            panel.loc[r["month"], col] = np.nan
    # Before mid-2022 BoZ repeats the last auction yield in later weeks, so a thin
    # yield can persist; blank the repeats too until a new value appears.
    for col in tmap.values():
        stale = None
        for m in panel.index:
            raw = panel.at[m, f"raw_{col}"]
            if np.isnan(panel.at[m, col]) and not np.isnan(raw):
                stale = raw
            elif stale is not None and raw == stale:
                panel.at[m, col] = np.nan
            else:
                stale = None
    return panel


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    wk = weekly_yields(wb)
    wk.to_csv(OUT / "grz_yields_weekly.csv", index=False, float_format="%.4f")

    # Month-end panel: last observation in each month for each tenor
    mo = wk.set_index("date")[KEEP].resample("ME").last()
    extra = latest_auction_from_jsonapi()
    nov = pd.Timestamp("2026-11-30")
    for k, v in extra.items():
        if k not in mo.columns:
            mo[k] = np.nan
        mo.loc[nov, k] = v
    panel = (mo.join(policy_rate(wb).rename("policy_rate"))
               .join(inflation(wb)).join(kusd(wb)).join(us_1y())
               .join(outstanding(wb)).join(bank_claims(wb)))
    panel = panel.loc["2005-01-31":]
    panel.index.name = "month"
    panel.to_csv(OUT / "grz_monthly_panel.csv", float_format="%.4f")

    auc = auctions()
    auc.to_csv(OUT / "bond_auctions.csv", index=False, float_format="%.4f")
    panel = drop_thin_auctions(panel, auc)
    panel.to_csv(OUT / "grz_monthly_panel.csv", float_format="%.4f")

    con = sqlite3.connect(OUT / "grz_fixed_income.sqlite")
    wk.assign(date=wk["date"].dt.date.astype(str)).to_sql("yields_weekly", con, if_exists="replace", index=False)
    panel.reset_index().assign(month=lambda d: d["month"].dt.date.astype(str)).to_sql(
        "monthly_panel", con, if_exists="replace", index=False)
    auc.assign(auction_date=auc["auction_date"].astype(str)).to_sql("bond_auctions", con, if_exists="replace", index=False)
    con.close()
    print(f"weekly rows {len(wk)}, monthly rows {len(panel)}, auction rows {len(auc)}")


if __name__ == "__main__":
    main()
