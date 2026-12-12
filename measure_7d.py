"""Measure the TRUE 7-day survival of one daily snapshot cohort.

Cohort = every pool in that date's GeckoTerminal new_pools snapshot(s)
(deduped by pool address). Birth reserve comes from the snapshot; current
reserve is re-fetched per pool from the GeckoTerminal pool endpoint, because
the new_pools feed only shows newborn pools.

Why this exists: the dashboard's 7/30-day cohorts (data/cohorts.json) are
CoinGecko-listed tokens only -- listing is itself a filter, so 100% survival
there is expected. This script measures ALL launches from a day, no listing
filter, no lag -- the number the dashboard promises for 11/12 Dec.

Method facts established 2026-12-11 (do not re-derive by trial):
- GET /api/v2/networks/solana/pools/{address} works, returns
  attributes.reserve_in_usd (string). One address per call.
- Comma-separated multi-address pool lookup returns HTTP 404 -- do NOT batch.
- Unknown/gone pool address returns HTTP 404 -> counted as dead (reserve 0).
  A pool that still exists but rugged shows a tiny reserve, not a 404.
- Free GeckoTerminal limit is ~30 calls/min: default delay 2.0s between calls.
  323 pools (2026-12-04) take ~11 min; 139 pools (2026-12-05) ~5 min.

Timing (Beijing):
- 2026-12-04 cohort (created 05:01-09:06 UTC) hits 7d at 13:01-17:06 on
  2026-12-11. The 2026-12-11 09:15 snapshot run deliberately did NOT compute
  it yet; the 2026-12-12 09:15 run is the first complete measurement.
- 2026-12-05 cohort (created 01:07-01:14 UTC) hits exactly 7d at
  09:07-09:14 Beijing on 2026-12-12 -- minutes before that run. Use it as the
  headline cohort on 12 Dec; 2026-12-04 (then ~7.8d old) as supporting.

Usage:
  python3 measure_7d.py --date 2026-12-05            # full cohort
  python3 measure_7d.py --date 2026-12-04 --limit 10 # sample / smoke test
Writes data/cohort_7d_true_<date>.json and prints the summary.
After a full run: update index.html + README + submission-draft with the
numbers, commit and push (GitHub Pages serves the live demo from main),
then notify Tim once with the headline rate.
"""
import argparse
import datetime
import glob
import json
import pathlib
import statistics
import time
import urllib.error
import urllib.request

BASE = pathlib.Path(__file__).parent
API = "https://api.geckoterminal.com/api/v2/networks/solana/pools/{}"
HEADERS = {"User-Agent": "long-tail-survival/0.1"}


def load_cohort(date_str):
    """All pools first seen on date_str, deduped by address (earliest wins)."""
    files = sorted(glob.glob(str(BASE / "data" / f"{date_str}T*.json")))
    pools = {}
    for f in files:
        data = json.load(open(f))
        for p in data.get("pools", []):
            addr = p["address"]
            if addr not in pools:
                pools[addr] = {
                    "address": addr,
                    "name": p.get("name"),
                    "dex": p.get("dex"),
                    "created_at": p.get("created_at"),
                    "birth_reserve_usd": p.get("reserve_usd", 0) or 0,
                    "birth_fdv_usd": p.get("fdv_usd", 0) or 0,
                }
    return files, list(pools.values())


def fetch_reserve(address, retries=2):
    """Current reserve_usd for one pool address; None if the pool is gone (404)."""
    url = API.format(address)
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as r:
                attrs = json.load(r)["data"]["attributes"]
            return float(attrs.get("reserve_in_usd") or 0)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None  # pool gone from GeckoTerminal -> dead
            if e.code == 429 and attempt < retries:
                time.sleep(30)
                continue
            raise
        except Exception:
            if attempt < retries:
                time.sleep(5)
                continue
            raise


def median(xs):
    return round(statistics.median(xs), 2) if xs else 0


def summarize(rows, measured_at):
    n = len(rows)
    now = [r["reserve_now_usd"] for r in rows]
    birth = [r["birth_reserve_usd"] for r in rows]
    ratios = [r["reserve_now_usd"] / r["birth_reserve_usd"]
              for r in rows if r["birth_reserve_usd"] > 0]
    by_dex = {}
    for r in rows:
        d = by_dex.setdefault(r["dex"] or "unknown", {"n": 0, "alive_over_100": 0})
        d["n"] += 1
        if r["reserve_now_usd"] > 100:
            d["alive_over_100"] += 1
    for d in by_dex.values():
        d["share_over_100"] = round(d["alive_over_100"] / d["n"], 3)
    ages = sorted(r["created_at"] for r in rows)
    return {
        "cohort_date": rows[0]["cohort_date"] if rows else None,
        "measured_at_utc": measured_at.isoformat(),
        "cohort_created_range_utc": [ages[0], ages[-1]] if ages else [None, None],
        "n": n,
        "gone_404": sum(1 for r in rows if r["status"] == "gone"),
        "share_over_100": round(sum(v > 100 for v in now) / n, 3) if n else 0,
        "share_over_1000": round(sum(v > 1000 for v in now) / n, 3) if n else 0,
        "share_dead_under_1": round(sum(v < 1 for v in now) / n, 3) if n else 0,
        "median_reserve_now_usd": median(now),
        "median_reserve_birth_usd": median(birth),
        "median_reserve_ratio_now_over_birth": round(median(ratios), 3),
        "by_dex": by_dex,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True, help="cohort date, e.g. 2026-12-05")
    ap.add_argument("--limit", type=int, default=0, help="measure only first N pools (smoke test)")
    ap.add_argument("--delay", type=float, default=2.0, help="seconds between API calls")
    args = ap.parse_args()

    files, cohort = load_cohort(args.date)
    if not cohort:
        raise SystemExit(f"no snapshot pools found for {args.date} (looked in {files})")
    if args.limit:
        cohort = cohort[: args.limit]
    print(f"cohort {args.date}: {len(cohort)} pools from {files} "
          f"(sample of {args.limit})" if args.limit else
          f"cohort {args.date}: {len(cohort)} pools from {files}")
    measured_at = datetime.datetime.now(datetime.timezone.utc)
    rows = []
    for i, p in enumerate(cohort, 1):
        reserve = fetch_reserve(p["address"])
        rows.append({
            **p,
            "cohort_date": args.date,
            "reserve_now_usd": reserve if reserve is not None else 0.0,
            "status": "alive" if reserve is not None else "gone",
        })
        if i % 25 == 0 or i == len(cohort):
            print(f"  {i}/{len(cohort)} checked", flush=True)
        time.sleep(args.delay)
    summary = summarize(rows, measured_at)
    out = BASE / "data" / f"cohort_7d_true_{args.date}.json"
    out.write_text(json.dumps({"summary": summary, "pools": rows}, indent=1))
    print(json.dumps(summary, indent=2))
    print("wrote", out)


if __name__ == "__main__":
    main()
