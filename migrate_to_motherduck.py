'''
One-time migration: loads every local CSV in data/ (and the model tracker) into MotherDuck.

Usage (from the project folder that contains data/ and .streamlit/secrets.toml):
    python migrate_to_motherduck.py               # optional: --data-dir "/path/to/data"

The token is read from .streamlit/secrets.toml ([motherduck] token) or the MOTHERDUCK_TOKEN env var.

It never deletes or edits the CSVs. Re-running it overwrites the MotherDuck tables with the CSVs.
'''
import argparse
import os
import sys

import pandas as pd

from data_manager import DataManager, _get_setting


def main():
        parser = argparse.ArgumentParser()
        parser.add_argument('--data-dir', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data'))
        parser.add_argument('--database', default=None)
        args = parser.parse_args()

        token = _get_setting('MOTHERDUCK_TOKEN')
        if not token and not os.getenv('DUCKDB_PATH'):
                sys.exit('No MotherDuck token found. Add it to .streamlit/secrets.toml under [motherduck].')
        if not os.path.isdir(args.data_dir):
                sys.exit(f'No data folder at {args.data_dir}. Pass --data-dir.')

        dm = DataManager(token=token, database=args.database)
        print(f'Backend: {dm.backend} | database: {dm.database}\n')

        csv_files = []
        for root, _, files in os.walk(args.data_dir):
                for f in sorted(files):
                        if f.endswith('.csv'):
                                csv_files.append(os.path.join(root, f))

        failures = 0
        for path in csv_files:
                table = os.path.splitext(os.path.basename(path))[0]
                df = pd.read_csv(path)
                ok = dm.replace_table(df, table)
                stored = len(dm.select_table(table)) if ok else 0
                status = 'OK ' if ok and stored == len(df) else 'ERR'
                failures += status == 'ERR'
                print(f'{status} {table:<35} csv rows: {len(df):>7,}   motherduck rows: {stored:>7,}')

        print(f'\nDone. {len(csv_files) - failures}/{len(csv_files)} tables loaded.')
        sys.exit(1 if failures else 0)


if __name__ == '__main__':
        main()
