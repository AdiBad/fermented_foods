## Fermented foods analysis

This repo contains python based workflows to analyze gut bacterial profiles affiliated with different fermented foods.


**Pipeline, in a nut-shell**
```mermaid
flowchart LR
    A["Raw reads: PRJNA603575<br/>16 yoghurt and supplement metagenomes"] --> T["fastp<br/>adapter and quality trimming, QC"]
    T --> C["MultiQC<br/>combined QC report"]
    T -. "optional" .-> B["FastQC<br/>check trimmed reads"]
    B -.-> C
    T --> D["sylph sketch + profile<br/>species detection and abundance"]
    DB[("GTDB r220<br/>bacteria + archaea")] --> D
    C -. "QC check before profiling" .-> D
    D --> E["sylph-tax<br/>GTDB taxonomy, merged table"]
    E --> F["Downstream tasks"]
```

### Data setup

Fetching data from PRJNA603575 accession.

1. Fetch FTP links of 32 FASTQ files using EBI API
> `bash /modules/downloads/fetch_fastq_files.sh`

This leaves us with 15GB FASTQ data of 16 samples (32 paired read files).

### Database setup

1. Sylph sketches of GTDB R220 Bacteria-Archaea references

> `wget -c https://box.ywyu.net/sylph-stuff/gtdb-r220-c200-dbv1.syldb`

2. Add available Sylph taxonomy tables
> `bash modules/downloads/fetch_gtdb_taxonomies.sh <database_path>`

### Environment setup

```
conda create -n sylph -c conda-forge -c bioconda sylph sylph-tax fastqc fastp multiqc
conda activate sylph
```
For future usage, only call `conda activate sylph`

### Workflow setup

#### Quality control
1. Quality statistics + trimming performed by `FASTP`
> `python /modules/quality_control/call_fastp.py <input_path> <output_path>`
2. (Optional) To get additional insights about trimmed reads by `FASTQC`  
> `python /modules/quality_control/call_fastqc.py <input_path> <output_path>`

   - _Includes stats about GC content, Phred scores across each base position, validate FASTP_
3. Summarize FASTQC/FASTP's read-quality reports as HTML
> `python /modules/quality_control/multiqc.py <input_path> <output_path>`

#### Reads classification

1. Reads sketch generation
2. Reads classification against GTDB R220 sketch database
3. Assigning taxonomy from downloaded sylph taxonomy tables
4. Concatentate all classified samples results as one summary table
5. Alpha diversity in terms of richness and shannon diversity
6. Beta diversity in terms of PCoA based on jaccard/bray-curtis dissimilarity distance
7. Differential taxa abundance analysis
8. Metabolite analysis for detected metabolites vs expected from literature on fermented foods

## Code cleanup and tips

1. Always run ` isort --multi-line=4 * --line-length 79 --float-to-top --force-sort-within-sections --combine-as` before commiting changes for maintained order of code quality
2. Commit with scope for all files
3. Keep output data outisde of repo to retain only code skeleton. Minimal representative data can be moved in scope.

