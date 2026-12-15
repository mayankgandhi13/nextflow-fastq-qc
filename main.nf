#!/usr/bin/env nextflow
nextflow.enable.dsl = 2

/*
 * nextflow-fastq-qc
 * Simple FASTQ quality-control pipeline:
 *   1. SEQ_STATS   - per-sample read count, length, GC%, mean Phred quality
 *   2. SUMMARIZE   - merge per-sample stats into one table + HTML report
 *   3. FASTQC / MULTIQC (optional, --run_fastqc, needs docker/conda)
 */

include { SEQ_STATS } from './modules/seq_stats'
include { SUMMARIZE } from './modules/summarize'
include { FASTQC    } from './modules/fastqc'
include { MULTIQC   } from './modules/multiqc'

def helpMessage() {
    log.info """
    nextflow-fastq-qc
    =================
    Usage:
      nextflow run main.nf --samplesheet samples.csv [options]
      nextflow run main.nf -profile test

    Required:
      --samplesheet   CSV with columns: sample,fastq

    Options:
      --outdir        Output directory            [${params.outdir}]
      --min_qual      Q-score threshold for %>=Q   [${params.min_qual}]
      --run_fastqc    Also run FastQC + MultiQC   [${params.run_fastqc}]
    """.stripIndent()
}

workflow {
    if (params.help) { helpMessage(); exit 0 }
    if (!params.samplesheet) { helpMessage(); error "Please provide --samplesheet" }

    def sheet = file(params.samplesheet, checkIfExists: true)
    reads_ch = Channel
        .fromPath(sheet)
        .splitCsv(header: true)
        .map { row ->
            // relative paths are resolved against the samplesheet's folder
            def fq = row.fastq.contains('://') || row.fastq.startsWith('/')
                ? file(row.fastq, checkIfExists: true)
                : file("${sheet.parent}/${row.fastq}", checkIfExists: true)
            tuple(row.sample, fq)
        }

    SEQ_STATS(reads_ch)
    SUMMARIZE(SEQ_STATS.out.stats.collect())

    if (params.run_fastqc) {
        FASTQC(reads_ch)
        MULTIQC(FASTQC.out.zip.collect())
    }
}

workflow.onComplete {
    log.info(workflow.success
        ? "Done! Results in: ${params.outdir}"
        : "Pipeline failed: ${workflow.errorMessage}")
}
