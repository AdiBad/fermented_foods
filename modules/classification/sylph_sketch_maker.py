"""
Prepare sylph sketches for sequenced reads in input directory.
"""
from pathlib import Path
import os
import subprocess
import argparse

import logging
logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=logging.INFO,
                    datefmt='%Y-%m-%d %H:%M:%S')
if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Launch sylph-sketch on all files of selected folder.')
    parser.add_argument(
        'input_path', type=str, help='Insert path to FASTQ files.')
    parser.add_argument(
        'output_path', type=str, help='Insert path to output folder.')

    args = parser.parse_args()
    logging.info('Starting sylph sketching process...')
    sample_sketch = os.path.join(
        args.output_path, 'classification', 'sketches')
    os.makedirs(sample_sketch, exist_ok=True)
    fastq_files = Path(args.input_path).glob(r'*_1.fastq.gz')
    for r1_file in fastq_files:
        sample_name = r1_file.stem.split('_1.fastq')[0]
        cmd = ['sylph', 'sketch', '-1', r1_file,
               '-2', Path(str(r1_file).replace('_1.fastq', '_2.fastq')),
               '-d', sample_sketch, '-S', sample_name]
        subprocess.run(cmd, check=True)

    logging.info('Analysis completed.')
