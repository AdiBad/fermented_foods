"""
Classify sylph sketches against input database.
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
        description='Launch sylph-classification on all sketched inputs.')
    parser.add_argument(
        'input_path', type=str, help='Insert path to sketches files.')
    parser.add_argument(
        'database_path', type=str, help='Insert path to classifying database.')
    parser.add_argument(
        'output_path', type=str, help='Insert path to output folder.')

    args = parser.parse_args()
    logging.info('Starting sylph classification process...')

    sketch_files = sorted(Path(args.input_path).glob('*.sylsp'))
    profile_dir = os.path.join(
        args.output_path, 'classification', 'classified_profiles')
    os.makedirs(profile_dir, exist_ok=True)
    for sample_sketch in sketch_files:
        sample_name = sample_sketch.stem.replace('.paired', '')
        cmd = ['sylph', 'profile', args.database_path, sample_sketch, '-t', '8',
               '-o', os.path.join(profile_dir, f'{sample_name}_r220.tsv')]
        subprocess.run(cmd, check=True)

    logging.info('Starting taxonomy assignment process...')

    tax_attached_dir = os.path.join(
        args.output_path, 'classification', 'taxonomy_profiles')
    os.makedirs(tax_attached_dir, exist_ok=True)
    profiles = sorted(Path(profile_dir).glob('*.tsv'))
    # GTDB_r220 is located through ~/.config/sylph-tax/config.json
    cmd = ['sylph-tax', 'taxprof', *profiles, '-t', 'GTDB_r220',
           '-o', f'{tax_attached_dir}/']
    subprocess.run(cmd, check=True)

    logging.info('Analysis completed.')
