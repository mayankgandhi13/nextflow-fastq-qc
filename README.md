# nextflow-fastq-qc

A small, quick [Nextflow](https://www.nextflow.io/) DSL2 pipeline for FASTQ quality control.

```
samplesheet.csv ──► SEQ_STATS (per sample) ──► SUMMARIZE ──► qc_summary.tsv + qc_report.html
                └─► FASTQC (optional) ───────► MULTIQC ───► multiqc_report.html
```

The core path needs only Nextflow and Python 3: no containers or extra tools.
For each sample it reports read count, total bases, min/max/mean read length, GC %,
mean Phred quality and the % of bases at or above a quality threshold.

## Quick start

```bash
# run on the bundled test data
nextflow run main.nf -profile test

# run on your own data
nextflow run main.nf --samplesheet samples.csv --outdir results

# also run FastQC + MultiQC (needs Docker or Conda)
nextflow run main.nf --samplesheet samples.csv --run_fastqc -profile docker
```

## Samplesheet

A CSV with a `sample` and a `fastq` column. Plain or gzipped FASTQ both work. A relative path
is resolved against the samplesheet's own folder.

```csv
sample,fastq
sampleA,data/sampleA.fastq.gz
sampleB,/abs/path/sampleB.fastq
```

## Parameters

| Parameter       | Default   | Description                                  |
|-----------------|-----------|----------------------------------------------|
| `--samplesheet` | required  | CSV of samples                               |
| `--outdir`      | `results` | Output directory                             |
| `--min_qual`    | `30`      | Phred threshold for the `pct_qN` column      |
| `--run_fastqc`  | `false`   | Also run FastQC and MultiQC                  |

## Outputs

```
results/
├── per_sample/<sample>.stats.tsv
├── summary/qc_summary.tsv
├── summary/qc_report.html
├── fastqc/            (with --run_fastqc)
├── multiqc/           (with --run_fastqc)
└── pipeline_info/     (Nextflow report + timeline)
```

## Layout

```
main.nf              workflow
nextflow.config      params, profiles (test, docker, conda)
modules/             one process per file
bin/                 helper scripts (auto-added to PATH by Nextflow)
assets/              test samplesheet + synthetic test FASTQs
```
