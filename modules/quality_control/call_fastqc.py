"""
Call FASTQC tool on input directory.
"""
import os
import subprocess
import argparse
import glob

import logging
logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=logging.INFO,
                    datefmt='%Y-%m-%d %H:%M:%S')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Launch FASTQC on all files of selected folder.')
    parser.add_argument(
        'input_path', type=str, help='Insert path to FASTQ files.')
    parser.add_argument(
        'output_path', type=str, help='Insert path to output folder.')

    args = parser.parse_args()
    logging.info('Starting FASTQC process...')

    # fetch each file path as a separate glob item
    fastqc_output = os.path.join(args.output_path, 'quality_control', 'fastqc')
    os.makedirs(fastqc_output, exist_ok=True)
    fastq_files = glob.glob(f'{args.input_path}/*.fastq.gz')
    cmd = ['fastqc', *fastq_files, '-o', fastqc_output]
    subprocess.call(cmd)

    logging.info('Analysis completed.')
