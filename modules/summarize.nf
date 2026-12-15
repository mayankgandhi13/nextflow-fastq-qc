process SUMMARIZE {
    publishDir "${params.outdir}/summary", mode: 'copy'

    input:
    path stats

    output:
    path "qc_summary.tsv",  emit: table
    path "qc_report.html",  emit: html

    script:
    """
    summarize.py --out-tsv qc_summary.tsv --out-html qc_report.html ${stats}
    """
}
