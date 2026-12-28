#!/usr/bin/env bash
set -euo pipefail

mkdir -p metadata fastq

API="https://www.ebi.ac.uk/ena/portal/api/filereport?accession=PRJNA603575&result=read_run&format=tsv"

# run metadata, including download links and expected MD5 values
wget -O metadata/PRJNA603575_metadata.tsv "$API&fields=run_accession,sample_accession,sample_title,library_strategy,library_layout,fastq_ftp,fastq_md5"

# total download size
wget -qO- "$API&fields=fastq_bytes" | tr ';\t' '\n\n' | awk '{s+=$1} END {print s/1e9 " GB"}'

# download all FASTQ files, resuming partial ones
grep -oE 'ftp\.sra[^;[:space:]]+' metadata/PRJNA603575_metadata.tsv | sed 's|^|https://|' | wget -c --retry-connrefused --waitretry=30 --tries=20 -P fastq -i -
