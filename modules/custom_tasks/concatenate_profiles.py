"""
Fetch Sylph-classified taxonomy profiles and merge them as one summary table.
"""

import argparse
import logging
import os
from pathlib import Path
import re

import pandas as pd
from tqdm import tqdm

logging.basicConfig(format='%(asctime)s %(levelname)-8s %(message)s',
                    level=logging.INFO,
                    datefmt='%Y-%m-%d %H:%M:%S')

TAXONOMY_LEVELS = {'d': 'kingdom', 'p': 'phylum', 'c': 'class', 'f': 'family',
                   'o': 'order', 'g': 'genus', 's': 'species', 't': 'strain'}


def _fetch_level(lineage: str) -> str:
    return re.findall(r'(?:^|\|)([dpcofgst])__', lineage)[-1]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Concatenate all sylph taxonomy profiles in given folder.')
    parser.add_argument(
        'input_path', type=str, help='Insert path to .sylphmpa files.')
    parser.add_argument(
        'output_path', type=str, help='Insert path to output folder.')

    args = parser.parse_args()
    logging.info('Starting concatenation process...')

    level_name = ''
    sylphmpa_files = Path(args.input_path).glob(r'*.sylphmpa')
    taxonomy_statistics = {level: [] for level in TAXONOMY_LEVELS.keys()}
    sample_sketch = os.path.join(
        args.output_path, 'customized', 'concatenated_profiles')
    os.makedirs(sample_sketch, exist_ok=True)

    for file in tqdm(sylphmpa_files):
        profile = pd.read_csv(file, skiprows=1, sep='\t')
        profile['taxon_level'] = profile['clade_name'].apply(_fetch_level)
        for level, group in profile.groupby('taxon_level'):
            taxonomy_statistics[level].append(
                {file.stem: group[['clade_name', 'relative_abundance']]})
    for level, level_name in TAXONOMY_LEVELS.items():
        abundance_table = pd.concat(
            {sample: df.set_index('clade_name')['relative_abundance']
             for d in taxonomy_statistics[level]
             for sample, df in d.items()},
            axis=1).fillna(0)
        abundance_table.to_csv(os.path.join(
            sample_sketch, f'{level_name}_taxonomy_statistics.csv'))

    logging.info('Analysis completed.')
