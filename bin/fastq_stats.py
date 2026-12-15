#!/usr/bin/env python3
"""Compute basic QC statistics for a (optionally gzipped) FASTQ file."""
import argparse
import gzip


def open_fastq(path):
    return gzip.open(path, "rt") if path.endswith(".gz") else open(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("fastq")
    ap.add_argument("--sample", required=True)
    ap.add_argument("--min-qual", type=int, default=30)
    ap.add_argument("--phred-offset", type=int, default=33)
    a = ap.parse_args()

    n_reads = n_bases = gc = qual_sum = q_pass = 0
    min_len, max_len = float("inf"), 0
    with open_fastq(a.fastq) as fh:
        while True:
            header = fh.readline()
            if not header:
                break
            seq = fh.readline().strip().upper()
            fh.readline()
            qual = fh.readline().strip()
            if not header.startswith("@") or len(seq) != len(qual):
                raise SystemExit(f"Malformed FASTQ record near read {n_reads + 1}")
            n_reads += 1
            L = len(seq)
            n_bases += L
            min_len, max_len = min(min_len, L), max(max_len, L)
            gc += seq.count("G") + seq.count("C")
            for c in qual:
                q = ord(c) - a.phred_offset
                qual_sum += q
                q_pass += q >= a.min_qual

    def pct(x):
        return round(100 * x / n_bases, 2) if n_bases else 0

    cols = {
        "sample": a.sample,
        "reads": n_reads,
        "bases": n_bases,
        "min_len": min_len if n_reads else 0,
        "max_len": max_len,
        "mean_len": round(n_bases / n_reads, 2) if n_reads else 0,
        "gc_pct": pct(gc),
        "mean_qual": round(qual_sum / n_bases, 2) if n_bases else 0,
        f"pct_q{a.min_qual}": pct(q_pass),
    }
    print("\t".join(cols))
    print("\t".join(str(v) for v in cols.values()))


if __name__ == "__main__":
    main()
