## Fermented foods analysis

This repo contains python based workflows to analyze gut bacterial profiles affiliated with different fermented foods.


**Pipeline, in a nut-shell**
```mermaid
flowchart LR
    A["Raw reads: PRJNA603575<br/>16 yoghurt and supplement metagenomes"] --> B["FastQC<br/>per-file read quality"]
    B --> C["MultiQC<br/>combined QC report"]
    A --> D["sylph sketch + profile<br/>species detection and abundance"]
    DB[("GTDB r220<br/>bacteria + archaea")] --> D
    C -. "QC check before profiling" .-> D
    D --> E["sylph-tax<br/>GTDB taxonomy, merged table"]
    E --> F["Downstream tasks"]
```

### Data setup

Fetching data from PRJNA603575 accession.

1. Fetch FTP links of FASTQ files using EBI API
> `API="https://www.ebi.ac.uk/ena/portal/api/filereport?accession=PRJNA603575&result=read_run&format=tsv"`<br>
`wget -O metadata/PRJNA603575_metadata.tsv "$API&fields=run_accession,sample_accession,sample_title,library_strategy,library_layout,fastq_ftp,fastq_md5"`<br>
`wget -qO- "$API&fields=fastq_bytes" | tr ';\t' '\n\n' | awk '{s+=$1} END {print s/1e9 " GB"}'`

This leaves us with 15GB FASTQ data.

2. Download FASTQ files 
> `grep -oE 'ftp\.sra[^;[:space:]]+' metadata/PRJNA603575_metadata.tsv | sed 's|^|https://|' | wget -c --retry-connrefused --waitretry=30 --tries=20 -P fastq -i -`

This downloads a total of 16 samples (32 paired read files).

### Database setup

GTDB R220 Bacteria-Archaea references

> `wget -c https://box.ywyu.net/sylph-stuff/gtdb-r220-c200-dbv1.syldb`

### Environment setup

```
conda create -n sylph -c conda-forge -c bioconda sylph sylph-tax fastqc multiqc
conda activate sylph
```

### Workflow setup

Quality control
1. `fastqc * -o fastqc/`
2. `multiqc fastqc/ -o multiqc/`

