"""
Call FASTP tool on input directory to get quality statistics and trimmed reads.
"""
import os
import subprocess
import argparse
from pathlib import Path
import logging

logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=logging.INFO,
                    datefmt='%Y-%m-%d %H:%M:%S')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Launch FASTP on all files of selected folder.')
    parser.add_argument(
        'input_path', type=str, help='Insert path to FASTQ files.')
    parser.add_argument(
        'output_path', type=str, help='Insert path to output folder.')

    args = parser.parse_args()
    logging.info('Starting FASTP trimming process...')
    fastp_output = os.path.join(
        args.output_path, 'quality_control', 'fastp_trimmed')
    os.makedirs(fastp_output, exist_ok=True)

    # fetch each file path as a separate glob item
    fastq_files = Path(args.input_path).glob(r'*_1.fastq.gz')
    for r1_file in fastq_files:
        sample_name = r1_file.stem.split('_1.fastq')[0]
        r2_file = Path(str(r1_file).replace('_1.fastq', '_2.fastq'))
        cmd = [
            'fastp',
            '-i', r1_file,
            '-I', r2_file,
            '-o', os.path.join(fastp_output, r1_file.name),
            '-O', os.path.join(fastp_output, r2_file.name),
            '-j', os.path.join(fastp_output, f'{sample_name}_fastp.json'),
            '-h', os.path.join(fastp_output, f'{sample_name}_fastp.html'),
            # report title
            '-R', 'FASTP summary',
            # detect and trim away adapters in paired reads
            '--detect_adapter_for_pe',
            # minimum accepted read length
            # shorter would become non-specific in dominant species
            '-l', '60',
            '--cut_front', '--cut_tail',
            # bigger window, higher quality threshold for strictness
            '-W', '5', '-M', '20']
        # since this is a loop, check ensures a failure stops the script
        subprocess.run(cmd, check=True)

    logging.info('Analysis completed.')
