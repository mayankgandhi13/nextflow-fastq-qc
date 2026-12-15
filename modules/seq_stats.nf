process SEQ_STATS {
    tag "$sample"
    publishDir "${params.outdir}/per_sample", mode: 'copy'

    input:
    tuple val(sample), path(fastq)

    output:
    path "${sample}.stats.tsv", emit: stats

    script:
    """
    fastq_stats.py --sample ${sample} --min-qual ${params.min_qual} ${fastq} > ${sample}.stats.tsv
    """
}
