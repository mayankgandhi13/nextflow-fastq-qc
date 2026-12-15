#!/usr/bin/env python3
"""Merge per-sample stats TSVs into one table and a small HTML report."""
import argparse
import csv
import html


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stats", nargs="+")
    ap.add_argument("--out-tsv", required=True)
    ap.add_argument("--out-html", required=True)
    a = ap.parse_args()

    rows = []
    for f in a.stats:
        with open(f) as fh:
            rows.extend(csv.DictReader(fh, delimiter="\t"))
    rows.sort(key=lambda r: r["sample"])
    header = list(rows[0].keys())

    with open(a.out_tsv, "w", newline="") as out:
        w = csv.DictWriter(out, fieldnames=header, delimiter="\t")
        w.writeheader()
        w.writerows(rows)

    th = "".join(f"<th>{html.escape(h)}</th>" for h in header)
    trs = "\n".join(
        "<tr>" + "".join(f"<td>{html.escape(r[h])}</td>" for h in header) + "</tr>"
        for r in rows
    )
    with open(a.out_html, "w") as out:
        out.write(f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>FASTQ QC report</title>
<style>
body {{ font-family: sans-serif; margin: 2rem; }}
table {{ border-collapse: collapse; }}
th, td {{ border: 1px solid #ccc; padding: 4px 10px; text-align: right; }}
th {{ background: #f0f0f0; }} td:first-child {{ text-align: left; }}
</style></head><body>
<h1>FASTQ QC report</h1>
<p>{len(rows)} samples</p>
<table><tr>{th}</tr>
{trs}
</table></body></html>
""")


if __name__ == "__main__":
    main()
