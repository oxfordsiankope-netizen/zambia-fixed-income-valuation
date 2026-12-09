"""Download every raw input and log provenance (URL, UTC time, bytes, SHA-256).

Run from the repository root:  python scripts/01_download_data.py [--force]
Files already present are skipped unless --force is given. All sources are
public and need no login. See docs/DATA_SOURCES.md for what each file holds.
"""
import csv
import datetime as dt
import hashlib
import json
import os
import pathlib
import sys
import urllib.parse
import urllib.request

RAW = pathlib.Path("data/raw")
BOZ = "https://www.boz.zm"
STATIC = {
    # BoZ Fortnightly Statistics time-series workbook (period ending 13 Nov 2026);
    # sheet "Govt Securities Yield Rates" is the core yield dataset
    "boz_fortnightly_timeseries_2026-11-13.xlsx":
        f"{BOZ}/sites/default/files/2026-11/FORTNIGHTLYTIMESERIESending13November2026.xlsx",
    # BoZ Monetary Policy Rate decisions (site JSON view), Nov 2020 onward
    "boz_monetary_policy_rates.json": f"{BOZ}/api/v1/views/monetary_policy_rates",
    # Prospectus (terms) for GRZ bond auction 08/2026/BA
    "prospectus/Bond-Prospectus-Issue-No-08-2026-BA.pdf":
        f"{BOZ}/sites/default/files/2026-11/Bond-Prospectus-Issue-No-08-2026-BA.pdf",
    # FRED: 1-Year Treasury Constant Maturity Rate, monthly (GS1)
    "fred_GS1.csv": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=GS1",
}
JSONAPI = {
    # Drupal JSON:API endpoints behind the BoZ website (public, read-only)
    "boz_bond_auctions_jsonapi.json": ("bond_auction", "field_auction_results,field_results_file"),
    "boz_tbill_auctions_jsonapi.json": ("tbills_auction_results",
                                        "field_tbills_auction_results,field_tbills_results_page"),
}
UA = {"User-Agent": "research-download/1.0"}


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def save(name, body, url, log, force):
    path = RAW / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(body)
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log.writerow([name, url, ts, len(body), hashlib.sha256(body).hexdigest()])
    print(f"{name}: {len(body):,} bytes")


def jsonapi_all(node, include):
    url = f"{BOZ}/jsonapi/node/{node}?page%5Blimit%5D=50&sort=created&include={include}"
    pages = []
    while url:
        d = json.loads(fetch(url))
        pages.append(d)
        url = d["links"].get("next", {}).get("href")
    return pages, f"{BOZ}/jsonapi/node/{node}"


def main(force=False):
    RAW.mkdir(parents=True, exist_ok=True)
    logp = RAW / "retrieval_log.csv"
    new = not logp.exists()
    with logp.open("a", newline="") as f:
        log = csv.writer(f)
        if new:
            log.writerow(["file", "url", "retrieved_utc", "bytes", "sha256"])
        for name, url in STATIC.items():
            if force or not (RAW / name).exists():
                save(name, fetch(url), url, log, force)
        for name, (node, inc) in JSONAPI.items():
            if force or not (RAW / name).exists():
                pages, url = jsonapi_all(node, inc)
                save(name, json.dumps(pages).encode(), url, log, force)
        # Every bond auction results file linked from the JSON:API records
        pages = json.loads((RAW / "boz_bond_auctions_jsonapi.json").read_text())
        files = {x["id"]: x["attributes"] for p in pages for x in p.get("included", [])
                 if x["type"] == "file--file"}
        for p in pages:
            for node in p["data"]:
                a = node["attributes"]
                rel = node["relationships"]["field_results_file"]["data"]
                if not rel or rel["id"] not in files:
                    continue
                fa = files[rel["id"]]
                ext = os.path.splitext(fa["filename"])[1]
                name = f"bond_results/{a['field_bond_auction_date'][:10]}_{a['title'].replace('/', '-')}{ext}"
                url = BOZ + urllib.parse.quote(urllib.parse.unquote(fa["uri"]["url"]))
                if force or not (RAW / name).exists():
                    save(name, fetch(url), url, log, force)


if __name__ == "__main__":
    main(force="--force" in sys.argv)
