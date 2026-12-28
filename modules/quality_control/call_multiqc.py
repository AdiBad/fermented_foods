"""
Call MULTIQC tool on input directory.
"""
import os
import subprocess
import argparse

import logging
logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=logging.INFO,
                    datefmt='%Y-%m-%d %H:%M:%S')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Launch MULTIQC on all files of selected folder.')
    parser.add_argument(
        'input_path', type=str, help='Insert path to HTML/quality-data files.')
    parser.add_argument(
        'output_path', type=str, help='Insert path to output folder.')

    args = parser.parse_args()
    logging.info('Starting MULTIQC process...')

    # multiqc fetches HTML and data files on its own
    multiqc_output = os.path.join(args.output_path, 'quality_control', 'multiqc')
    os.makedirs(multiqc_output, exist_ok=True)
    cmd = ['multiqc', args.input_path, '-o', multiqc_output]
    subprocess.call(cmd)

    logging.info('Analysis completed.')
