process MULTIQC {
    publishDir "${params.outdir}/multiqc", mode: 'copy'

    input:
    path fastqc_zips

    output:
    path "multiqc_report.html"

    script:
    """
    multiqc --force .
    """
}
