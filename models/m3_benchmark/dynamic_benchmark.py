"""Run one or all Dynamic Energy Benchmark modules from terminal.

Supporting scripts are stored in the dynamic_benchmark/ package folder.
The M3_OUTPUT environment variable points to models_output/m3/dynamic_benchmark.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
MODULE_DIR=HERE / "dynamic_benchmark"
DEFAULT_ROOT=Path(r'C:\Users\Adam\Desktop\TEIP')
STEPS={
 'shocks':'01_shocks_global_vs_national.py',
 'elasticity':'02_elasticity_demand_gdp.py',
 'seasonality':'03_seasonality.py',
 'forecast':'04_benchmark_forecast_error.py',
}

def main():
    p=argparse.ArgumentParser(description='TEIP M3-C dynamic benchmark')
    p.add_argument('--step',choices=['all',*STEPS],default='all')
    p.add_argument('--input',type=Path,default=DEFAULT_ROOT/'data'/'models_input'/'m3')
    p.add_argument('--output',type=Path,default=DEFAULT_ROOT/'data'/'models_output'/'m3')
    a=p.parse_args()
    env=os.environ.copy()
    env['M3_INPUT']=str(a.input)
    output_dir = a.output / 'dynamic_benchmark'
    output_dir.mkdir(parents=True, exist_ok=True)
    env['M3_OUTPUT']=str(output_dir)
    selected=STEPS.items() if a.step=='all' else [(a.step, STEPS[a.step])]
    for name,script in selected:
        print(f'\n[M3-C] Running {name}: {script}',flush=True)
        script_path = MODULE_DIR / script
        if not script_path.is_file():
            raise FileNotFoundError(
                f"Missing dynamic benchmark step: {script_path}. "
                "Place the four step scripts in dynamic_benchmark/."
            )
        subprocess.run([sys.executable,str(script_path)],env=env,check=True)
    print('\n[M3-C] Completed successfully.')

if __name__=='__main__':
    main()
