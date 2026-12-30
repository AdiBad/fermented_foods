"""
Calculate MD5 sum from FASTQ files to ensure data integrity of FTP downloads.
"""
import argparse
import hashlib
import logging
import os
from pathlib import Path

import pandas as pd

logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=logging.INFO,
                    datefmt='%Y-%m-%d %H:%M:%S')


def calculate_md5sum(fastq_filepath: str) -> str:
    """Fetch MD5 sum value for contents in given file path."""
    digest = None
    with open(fastq_filepath, 'rb') as f:
        digest = hashlib.file_digest(f, 'md5').hexdigest()
    return digest


def quality_state(expected_hash: str, actual_hash: str) -> str:
    """
    Fetch appropriate label for data quality.

    :param expected_hash: expected hex digest string
    :param actual_hash: actual hex digest string
    :return: label to represent data quality of download
    """
    if actual_hash:
        if expected_hash == actual_hash:
            return 'EQUAL'
        else:
            return 'CORRUPTED'
    return 'EMPTY_FILE'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Launch FASTP on all files of selected folder.')
    parser.add_argument(
        'input_path', type=str, help='Insert path to FASTQ files.')
    parser.add_argument(
        'md5_metadata', type=str,
        help='Insert path to file with expected MD5-sum values.')
    parser.add_argument(
        'output_path', type=str, help='Insert path to output folder.')

    args = parser.parse_args()
    logging.info('Starting MD5sum validation process...')
    md5_expected = {}
    md5_actual = {}

    # fetch actual hashsum values
    md5_metadata = pd.read_csv(args.md5_metadata, sep='\t')
    md5_metadata[['r1_md5', 'r2_md5']] = md5_metadata[
        'fastq_md5'].str.split(';', expand=True)
    r1_files = md5_metadata['run_accession'] + '_1.fastq.gz'
    r2_files = md5_metadata['run_accession'] + '_2.fastq.gz'
    md5_expected = dict(zip(r1_files, md5_metadata['r1_md5'])) | dict(
        zip(r2_files, md5_metadata['r2_md5']))

    # fetch each file path as a separate glob item
    fastq_files = Path(args.input_path).glob(r'*.fastq.gz')
    for file in fastq_files:
        logging.info(f'Calculating MD5sum for {file.name}')
        md5_actual[file.name] = calculate_md5sum(file)

    # validate each FASTQ record and quality state
    validated_records = []
    for file, hash_value in md5_expected.items():
        validated_records.append({
            'file': file,
            'expected_hash': hash_value,
            'actual_hash': md5_actual.get(file),
            'quality_state': quality_state(hash_value,  md5_actual.get(file))
        })
    md5sum_output = os.path.join(args.output_path, 'quality_control', 'md5sum')
    os.makedirs(md5sum_output, exist_ok=True)
    pd.DataFrame(validated_records).sort_values(by='file').to_csv(
        os.path.join(md5sum_output, 'validated_states.csv'), index=False)

    logging.info('Analysis completed.')
