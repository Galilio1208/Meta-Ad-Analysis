"""Validate the rounded source tables and refresh the format comparison."""
import argparse
import csv
import json
from decimal import Decimal as D

from analysis import ROOT, bridge, rates

PAGE = ROOT / "dashboard.html"
FORMATS = ("Carousel", "Image", "Stories", "Video")
PLATFORMS = ("Facebook", "Instagram")


def read(name):
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def format_rates(rows):
    seen = set()
    for r in rows:
        key = (r["platform"], r["format"])
        if key in seen:
            raise ValueError("Duplicate platform and format")
        seen.add(key)
        ctr, conversion, purchase = (D(r[f]) for f in [
            "ctr_pct", "purchases_per_click_pct", "purchases_per_impression_pct"])
        # Format CTR and conversion use one decimal, purchase rate uses two.
        low = (ctr - D(".05")) * (conversion - D(".05")) / 100
        high = (ctr + D(".05")) * (conversion + D(".05")) / 100
        if purchase <= D(".005") or not low - D(".005") <= purchase <= high + D(".005"):
            raise ValueError("Displayed rates cannot agree under rounding")
    if seen != {(p, f) for p in PLATFORMS for f in FORMATS}:
        raise ValueError("Expected all four formats from both saved views")
    return rows


def payload():
    formats = format_rates(read("saved_formats.csv"))
    cards = read("saved_views.csv")
    start, _, _, end, (low, center, high) = bridge(rates())
    groups = [{"name": "All formats", "views": cards, "events": [float(start), float(end)],
               "discount": list(map(float, [low, center, high]))}]
    for fmt in FORMATS:
        rows = [next(r for r in formats if r["platform"] == p and r["format"] == fmt)
                for p in PLATFORMS]
        f, i = [D(r["purchases_per_impression_pct"]) for r in rows]
        bound = [float(1 - (i + e) / (f - e)) for e in [D(".005"), D(0), D("-.005")]]
        groups.append({"name": fmt, "views": rows,
                       "events": [float(f * 1000), float(i * 1000)], "discount": bound})
    return groups


def rendered(payload):
    """Replace only the data island in the self-contained HTML report."""
    start = '<script type="application/json" id="data">'
    source = PAGE.read_text(encoding="utf-8")
    if source.count(start) != 1:
        raise ValueError("Missing data element")
    before, rest = source.split(start)
    _, after = rest.split("</script>", 1)
    data = json.dumps(payload, allow_nan=False, separators=(",", ":")).replace("<", r"\u003c")
    return before + start + data + "</script>" + after


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify without rewriting HTML")
    options = parser.parse_args()
    result = rendered(payload())
    if options.check:
        if result != PAGE.read_text(encoding="utf-8"):
            raise SystemExit("Stale dashboard. Run python refresh_dashboard.py")
        print("Verified embedded dashboard data")
    else:
        PAGE.write_text(result, encoding="utf-8")
        print("Refreshed dashboard.html")
