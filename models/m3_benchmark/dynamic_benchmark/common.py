"""Shared M3-C data loader. No database, CSVs only.

Override directories using environment variables M3_INPUT and M3_OUTPUT.
Common functions are imported by the four independent Rawen stage scripts.
"""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2] if (Path(__file__).resolve().parents[2] / 'data').exists() else Path(r'C:\Users\Adam\Desktop\TEIP')
DATA_DIR = Path(os.environ.get('M3_INPUT', str(PROJECT_ROOT / 'data' / 'models_input' / 'm3')))
OUTPUT_ROOT = Path(os.environ.get('M3_OUTPUT', str(PROJECT_ROOT / 'data' / 'models_output' / 'm3')))
OUT_DIR = OUTPUT_ROOT / 'rawen'
OUT_DIR.mkdir(parents=True, exist_ok=True)

def read_required(filename: str) -> pd.DataFrame:
    path = DATA_DIR / filename
    if not path.is_file():
        raise FileNotFoundError(f'M3-C missing input: {path}')
    return pd.read_csv(path)

def validate(frame, columns, label):
    missing = set(columns).difference(frame.columns)
    if missing:
        raise ValueError(f'{label} missing columns: {sorted(missing)}')

energy = read_required('countries_energy.csv')
validate(energy, ['country','year','indicator','value'], 'countries_energy.csv')
energy['year'] = pd.to_numeric(energy['year'], errors='raise').astype(int)
energy['value'] = pd.to_numeric(energy['value'], errors='coerce')
if energy.duplicated(['country','year','indicator']).any():
    raise ValueError('Duplicate rows for country/year/indicator in countries_energy.csv')
energy['quality_flag'] = energy.get('quality_flag', pd.Series('observed', index=energy.index)).fillna('unknown')
P = energy.pivot(index=['country','year'],columns='indicator',values='value').sort_index()
QF = energy.groupby(['country','year']).quality_flag.agg(
    lambda s:'provisional' if (s.astype(str).str.lower()=='provisional').any() else 'observed'
)
countries=sorted(energy.country.dropna().unique())
if 'TUN' not in countries:
    raise ValueError('M3-C requires Tunisia (country=\"TUN\") for comparison')
refs = read_required('countries_reference.csv')
validate(refs,['country','country_name'],'countries_reference.csv')
NAME = dict(zip(refs.country, refs.country_name))
for c in countries:
    NAME.setdefault(c,c)

design_file = OUTPUT_ROOT / 'metadata' / 'sarra' / 'm3_design.json'
if design_file.exists():
    design=json.loads(design_file.read_text(encoding='utf-8'))
    dataset_version=str(design.get('dataset_version',''))
    source_run=str(design.get('run_id',''))
else:
    dataset_version=hashlib.sha256((DATA_DIR/'countries_energy.csv').read_bytes()).hexdigest()[:16]
    source_run='no-sarra-run'
META = {
  'run_id': 'm3c-'+dataset_version[:12],
  'dataset_version':dataset_version,
  'model_version':'m3c-dynamic-1.1',
  'source_sarra_run':source_run,
}

def addmeta(df,status='SUCCEEDED'):
    for k,v in META.items():
        df[k]=v
    df['status']=status
    return df

def save(df, filename):
    if df.empty:
        raise ValueError(f'No observations to publish for {filename}')
    addmeta(df).to_csv(OUT_DIR / filename,index=False,encoding='utf-8')
    print(f'[M3-C] {filename}: {len(df)} rows -> {OUT_DIR}')
