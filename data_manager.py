import os
import threading

import pandas as pd
import streamlit as st

######################################################################################################
# DATA MANAGER - MOTHERDUCK (CLOUD) WITH LOCAL CSV FALLBACK
#
# Every read/write in the app goes through DataManager, so the storage backend can change here
# without touching sports.py. Two backends share the same public methods:
#
#   1. MotherDuck (cloud DuckDB) - used when a MOTHERDUCK_TOKEN is found in st.secrets or the
#      environment. This is what the deployed Streamlit Cloud app uses.
#   2. Local CSV files in data/ - used when no token is set (offline development).
#
# Table names are unchanged from the CSV version (e.g. nba_gamelog_2026, model_tracker).
######################################################################################################


def _get_setting(name: str, default: str = '') -> str:
        '''
        Reads a setting from st.secrets ([motherduck] section, e.g. MOTHERDUCK_TOKEN -> token,
        or a flat key), then environment variables.
        '''
        try:
                short = name.lower().replace('motherduck_', '')
                if 'motherduck' in st.secrets and short in st.secrets['motherduck']:
                        return str(st.secrets['motherduck'][short])
                if name in st.secrets:
                        return str(st.secrets[name])
        except Exception:
                pass
        return os.getenv(name, default)


def _convert_numeric_columns(df: pd.DataFrame) -> pd.DataFrame:
        '''Converts mostly-numeric text columns back to numbers (mirrors the CSV read behaviour).'''
        for col in df.columns:
                if df[col].dtype != object and not pd.api.types.is_string_dtype(df[col]):
                        continue
                converted = pd.to_numeric(df[col], errors='coerce')
                non_null_count = df[col].notna().sum()
                if non_null_count > 0 and converted.notna().sum() / non_null_count > 0.5:
                        df[col] = converted
        return df


class DataManager:
        '''
        DataManager - Handles all data storage operations.

        Backends
        - MotherDuck: tables in a MotherDuck database (default name: sports_betting)
        - Local CSV:  data/nba/, data/ncaab/, data/tracker/model_tracker.csv
        '''

        def __init__(self, base_dir: str = None, token: str = None, database: str = None,
                     local_duckdb_path: str = None):
                if base_dir is None:
                        base_dir = os.path.dirname(os.path.abspath(__file__))
                self.base_dir = base_dir
                self.data_dir = os.path.join(base_dir, 'data')
                self.tracker_dir = os.path.join(self.data_dir, 'tracker')
                self.tracker_path = os.path.join(self.tracker_dir, 'model_tracker.csv')

                self.token = token if token is not None else _get_setting('MOTHERDUCK_TOKEN')
                self.database = database or _get_setting('MOTHERDUCK_DATABASE', 'sports_betting')
                # Optional: point at a local .duckdb file instead of MotherDuck (testing only)
                self.local_duckdb_path = local_duckdb_path or _get_setting('DUCKDB_PATH')

                self._lock = threading.Lock()
                self._con = None

                if self.token or self.local_duckdb_path:
                        self.backend = 'duckdb'
                        self._connect()
                else:
                        self.backend = 'csv'
                        os.makedirs(os.path.join(self.data_dir, 'nba'), exist_ok=True)
                        os.makedirs(os.path.join(self.data_dir, 'ncaab'), exist_ok=True)
                        os.makedirs(self.tracker_dir, exist_ok=True)

                        legacy_tracker = os.path.join(base_dir, 'Model Tracker', 'model_tracker.csv')
                        if not os.path.exists(self.tracker_path) and os.path.exists(legacy_tracker):
                                pd.read_csv(legacy_tracker).to_csv(self.tracker_path, index=False)

        ##############################################################################################
        # CONNECTION HELPERS
        ##############################################################################################

        def _connect(self):
                import duckdb
                if self.local_duckdb_path:
                        self._con = duckdb.connect(self.local_duckdb_path)
                        return
                self._probe_motherduck()
                con = duckdb.connect(f'md:?motherduck_token={self.token}')
                con.execute(f'CREATE DATABASE IF NOT EXISTS "{self.database}"')
                con.execute(f'USE "{self.database}"')
                self._con = con

        def _probe_motherduck(self, timeout: int = 90):
                '''
                Tests the MotherDuck connection in a separate process first. If the extension
                crashes or hangs there, the app reports the error instead of taking the server down.
                '''
                import subprocess
                import sys
                probe = ("import duckdb, sys\n"
                         "con = duckdb.connect('md:')\n"
                         "print('duckdb', duckdb.__version__, 'motherduck ok', con.execute('SELECT 1').fetchone())\n")
                env = dict(os.environ, motherduck_token=self.token)
                try:
                        result = subprocess.run([sys.executable, '-c', probe], env=env, capture_output=True,
                                                text=True, timeout=timeout)
                except subprocess.TimeoutExpired:
                        raise RuntimeError(f'MotherDuck connection test timed out after {timeout}s.')
                if result.returncode != 0:
                        detail = (result.stderr or result.stdout or '').strip()[-1500:]
                        raise RuntimeError(f'MotherDuck connection test failed (exit code {result.returncode}):\n{detail}')

        def _cursor(self):
                '''Each operation gets its own cursor so Streamlit sessions don't share one.'''
                cur = self._con.cursor()
                if not self.local_duckdb_path:
                        cur.execute(f'USE "{self.database}"')
                return cur

        @staticmethod
        def _q(table_name: str) -> str:
                return '"' + table_name.replace('"', '""') + '"'

        @staticmethod
        def _prepare_for_write(df: pd.DataFrame) -> pd.DataFrame:
                '''
                Makes a DataFrame safe to store: mixed-type text columns are stored as text
                (exactly what a CSV round trip did) and are converted back to numbers on read.
                '''
                df = df.copy()
                df.columns = [str(c) for c in df.columns]
                for col in df.columns:
                        if df[col].dtype == object or pd.api.types.is_string_dtype(df[col]):
                                df[col] = df[col].map(lambda v: v if pd.isna(v) else str(v)).astype(object)
                return df

        def _db_read(self, table_name: str) -> pd.DataFrame:
                if not self._db_exists(table_name):
                        return pd.DataFrame()
                with self._lock:
                        df = self._cursor().execute(f'SELECT * FROM {self._q(table_name)}').df()
                return _convert_numeric_columns(df)

        def _db_write(self, df: pd.DataFrame, table_name: str):
                if df.shape[1] == 0:
                        return
                write_df = self._prepare_for_write(df)
                with self._lock:
                        cur = self._cursor()
                        cur.register('write_df', write_df)
                        cur.execute(f'CREATE OR REPLACE TABLE {self._q(table_name)} AS SELECT * FROM write_df')
                        cur.unregister('write_df')

        def _db_exists(self, table_name: str) -> bool:
                with self._lock:
                        rows = self._cursor().execute(
                                "SELECT 1 FROM information_schema.tables "
                                "WHERE table_schema = 'main' AND table_name = ? "
                                + ("AND table_catalog = ?" if not self.local_duckdb_path else ""),
                                [table_name] + ([self.database] if not self.local_duckdb_path else [])
                        ).fetchall()
                return len(rows) > 0

        ##############################################################################################
        # FILE PATH HELPERS (CSV BACKEND)
        ##############################################################################################

        def _get_league_dir(self, table_name: str) -> str:
                '''Determines the league directory from a table name prefix.'''
                if table_name.startswith('nba_'):
                        return os.path.join(self.data_dir, 'nba')
                elif table_name.startswith('mbb_'):
                        return os.path.join(self.data_dir, 'ncaab')
                else:
                        return self.data_dir

        def _get_table_path(self, table_name: str) -> str:
                '''Returns the full CSV file path for a given table name.'''
                if table_name == 'model_tracker':
                        return self.tracker_path
                league_dir = self._get_league_dir(table_name)
                os.makedirs(league_dir, exist_ok=True)
                return os.path.join(league_dir, f'{table_name}.csv')

        ##############################################################################################
        # GENERIC READ / WRITE (USED BY EVERY PUBLIC METHOD BELOW)
        ##############################################################################################

        def _read(self, table_name: str) -> pd.DataFrame:
                if self.backend == 'duckdb':
                        return self._db_read(table_name)
                path = self._get_table_path(table_name)
                if os.path.exists(path):
                        return _convert_numeric_columns(pd.read_csv(path))
                return pd.DataFrame()

        def _write(self, df: pd.DataFrame, table_name: str):
                if self.backend == 'duckdb':
                        self._db_write(df, table_name)
                else:
                        df.to_csv(self._get_table_path(table_name), index=False)

        ##############################################################################################
        # TABLE EXISTENCE CHECK
        ##############################################################################################

        def get_existing_tables(self) -> set:
                '''Returns a set of all existing table names (excluding the model tracker).'''
                if self.backend == 'duckdb':
                        with self._lock:
                                params = [] if self.local_duckdb_path else [self.database]
                                rows = self._cursor().execute(
                                        "SELECT table_name FROM information_schema.tables WHERE table_schema = 'main' "
                                        + ("" if self.local_duckdb_path else "AND table_catalog = ?"),
                                        params
                                ).fetchall()
                        return {r[0] for r in rows if r[0] != 'model_tracker'}

                tables = set()
                for root, _, files in os.walk(self.data_dir):
                        for f in files:
                                if f.endswith('.csv') and f != 'model_tracker.csv':
                                        tables.add(f.replace('.csv', ''))
                return tables

        def table_exists(self, table_name: str) -> bool:
                '''Checks if a table exists.'''
                if self.backend == 'duckdb':
                        return self._db_exists(table_name)
                return os.path.exists(self._get_table_path(table_name))

        ##############################################################################################
        # REPLACE TABLE
        ##############################################################################################

        def replace_table(self, new_df: pd.DataFrame, table_name: str,
                          key_column_name: str = None) -> bool:
                '''Replaces an entire table with a new DataFrame. Returns True if successful.'''
                try:
                        if key_column_name and key_column_name in new_df.columns:
                                new_df = new_df.drop_duplicates(subset=[key_column_name])
                        self._write(new_df, table_name)
                        return True
                except Exception as e:
                        st.error(f'Error replacing table {table_name}: {e}')
                        return False

        def replace_multiple_tables(self, table_dict: dict) -> dict:
                '''Replaces multiple tables. table_dict: {table_name: (DataFrame, key_column_name)}'''
                results = {}
                for table_name, (df, key_col) in table_dict.items():
                        results[table_name] = self.replace_table(df, table_name, key_col)
                return results

        ##############################################################################################
        # SELECT / READ TABLE
        ##############################################################################################

        def select_table(self, table_name: str) -> pd.DataFrame:
                '''Reads and returns an entire table, or an empty DataFrame if not found.'''
                return self._read(table_name)

        def get_tables(self, table_names: list, show_error: bool = False) -> dict:
                '''Reads multiple tables and returns {table_name: DataFrame}.'''
                results = {}
                for name in table_names:
                        try:
                                results[name] = self.select_table(name)
                        except Exception as e:
                                if show_error:
                                        st.error(f'Error reading table {name}: {e}')
                                results[name] = pd.DataFrame()
                return results

        ##############################################################################################
        # APPEND ROWS
        ##############################################################################################

        def append_table_rows(self, new_df: pd.DataFrame, table_name: str,
                              key_column_name: str = None) -> tuple:
                '''
                Appends new rows to an existing table, avoiding duplicates on key_column_name.
                Returns (success: bool, rows_added: int, updated_df: DataFrame)
                '''
                try:
                        if self.table_exists(table_name):
                                existing_df = self._read(table_name)

                                if key_column_name and key_column_name in existing_df.columns:
                                        existing_keys = set(existing_df[key_column_name].tolist())
                                        new_rows = new_df[~new_df[key_column_name].isin(existing_keys)]
                                else:
                                        new_rows = new_df

                                if len(new_rows) > 0:
                                        updated_df = pd.concat([existing_df, new_rows], ignore_index=True)
                                        self._write(updated_df, table_name)
                                        return True, len(new_rows), updated_df
                                return True, 0, existing_df

                        self._write(new_df, table_name)
                        return True, len(new_df), new_df

                except Exception as e:
                        st.error(f'Error appending to table {table_name}: {e}')
                        return False, 0, pd.DataFrame()

        ##############################################################################################
        # DELETE ROWS
        ##############################################################################################

        def delete_rows(self, table_name: str, row_id: int, id_column: str = 'ID') -> bool:
                '''Deletes a row by ID from a table.'''
                try:
                        if not self.table_exists(table_name):
                                return False
                        df = self._read(table_name)
                        self._write(df[df[id_column] != row_id], table_name)
                        return True
                except Exception as e:
                        st.error(f'Error deleting row {row_id} from {table_name}: {e}')
                        return False

        ##############################################################################################
        # GET NULL ROWS
        ##############################################################################################

        def get_null_rows(self, table_name: str, column_name: str) -> pd.DataFrame:
                '''Returns rows where a specific column is null/NaN.'''
                df = self._read(table_name)
                if df.empty or column_name not in df.columns:
                        return pd.DataFrame()
                return df[df[column_name].isna()]

        ##############################################################################################
        # GET MAX ID
        ##############################################################################################

        def get_max_id(self, table_name: str, id_column: str = 'ID') -> int:
                '''Returns the maximum value of the ID column, or 0 if the table doesn't exist.'''
                df = self._read(table_name)
                if id_column in df.columns and len(df) > 0:
                        return int(df[id_column].max())
                return 0

        ##############################################################################################
        # DROP TABLE
        ##############################################################################################

        def drop_table(self, table_name: str) -> bool:
                '''Deletes a table.'''
                try:
                        if self.backend == 'duckdb':
                                with self._lock:
                                        self._cursor().execute(f'DROP TABLE IF EXISTS {self._q(table_name)}')
                        else:
                                path = self._get_table_path(table_name)
                                if os.path.exists(path):
                                        os.remove(path)
                        return True
                except Exception as e:
                        st.error(f'Error dropping table {table_name}: {e}')
                        return False

        ##############################################################################################
        # UPDATE ROWS
        ##############################################################################################

        def update_rows(self, table_name: str, id_column: str, row_id: int, updates: dict) -> bool:
                '''Updates specific columns for a row identified by ID.'''
                try:
                        if not self.table_exists(table_name):
                                return False
                        df = self._read(table_name)
                        mask = df[id_column] == row_id
                        for col, val in updates.items():
                                df.loc[mask, col] = val
                        self._write(df, table_name)
                        return True
                except Exception as e:
                        st.error(f'Error updating row {row_id} in {table_name}: {e}')
                        return False

        ##############################################################################################
        # MODEL TRACKER - SPECIFIC HELPERS
        ##############################################################################################

        def get_tracker(self) -> pd.DataFrame:
                '''Returns the model tracker DataFrame.'''
                return self._read('model_tracker')

        def save_tracker(self, df: pd.DataFrame) -> bool:
                '''Saves the model tracker DataFrame.'''
                try:
                        self._write(df, 'model_tracker')
                        return True
                except Exception as e:
                        st.error(f'Error saving tracker: {e}')
                        return False

        def append_tracker_rows(self, new_df: pd.DataFrame) -> tuple:
                '''Appends new rows to the model tracker.'''
                return self.append_table_rows(new_df=new_df, table_name='model_tracker', key_column_name='ID')

        def get_tracker_max_id(self) -> int:
                '''Returns the maximum ID in the model tracker.'''
                tracker = self.get_tracker()
                if len(tracker) > 0 and 'ID' in tracker.columns:
                        return int(tracker['ID'].max())
                return 0

        def get_tracker_null_results(self) -> pd.DataFrame:
                '''Returns tracker rows with null Result (pending bets).'''
                tracker = self.get_tracker()
                if len(tracker) > 0:
                        return tracker[tracker['Result'].isna()]
                return pd.DataFrame()

        def delete_tracker_row(self, row_id: int) -> bool:
                '''Deletes a row from the tracker by ID.'''
                try:
                        tracker = self.get_tracker()
                        return self.save_tracker(tracker[tracker['ID'] != row_id])
                except Exception as e:
                        st.error(f'Error deleting tracker row {row_id}: {e}')
                        return False

        def update_tracker_row(self, row_id: int, updates: dict) -> bool:
                '''Updates a specific tracker row by ID.'''
                try:
                        tracker = self.get_tracker()
                        mask = tracker['ID'] == row_id
                        for col, val in updates.items():
                                tracker.loc[mask, col] = val
                        return self.save_tracker(tracker)
                except Exception as e:
                        st.error(f'Error updating tracker row {row_id}: {e}')
                        return False

        ##############################################################################################
        # CSV UPLOAD HELPER
        ##############################################################################################

        def upload_csv_to_table(self, uploaded_file, table_name: str) -> bool:
                '''Uploads a CSV file as a table.'''
                try:
                        df = pd.read_csv(uploaded_file)
                        self._write(df, table_name)
                        st.success(f'Successfully uploaded {table_name} ({len(df)} rows)')
                        return True
                except Exception as e:
                        st.error(f'Error uploading CSV: {e}')
                        return False


######################################################################################################
# SINGLETON INSTANCE - CACHED FOR STREAMLIT
######################################################################################################

@st.cache_resource
def get_data_manager() -> DataManager:
        '''Returns a cached DataManager instance (MotherDuck if a token is set, otherwise local CSV).'''
        try:
                dm = DataManager()
        except Exception as e:
                st.error(f'Could not connect to the database.\n\n```\n{e}\n```')
                st.stop()
        # A deployed app has no local data/ folder: without a token it would silently show empty tables
        nba_dir = os.path.join(dm.data_dir, 'nba')
        if dm.backend == 'csv' and not os.listdir(nba_dir) and not os.path.exists(dm.tracker_path):
                st.error('No MotherDuck token found. Add a [motherduck] section with token = "..." '
                         "to the app's Secrets, then reboot the app.")
                st.stop()
        return dm


def data_source_label(dm: DataManager) -> str:
        '''Short label for the sidebar showing where data is read from.'''
        if dm.backend == 'duckdb':
                if dm.local_duckdb_path:
                        return f'Data: local DuckDB ({dm.local_duckdb_path})'
                return f'Data: MotherDuck ({dm.database})'
        return 'Data: local CSV files'
