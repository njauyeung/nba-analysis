#LIBRARIES
import pandas as pd
import numpy as np
import streamlit as st
import date as dt
from datetime import datetime, timedelta
from io import BytesIO
from scipy.stats import zscore
import zipfile

######################################################################################################
# DEFINED FUNCTIONS
######################################################################################################

#REMOVE ACCENTS FROM STRINGS
def replace_names(df, column_name, replace_dict):
        df[column_name] = df[column_name].replace(replace_dict)
        return df

######################################################################################################

#REPLACE COLUMN NAMES
def replace_col_names(df, replace_dict):
        df.rename(columns=replace_dict, inplace=True)
        return df

######################################################################################################

#SEARCH WORD IN DATAFRAME
def search_dataframe(df, column_name, word):
        return df[df[column_name].str.contains(word, case=False, na=False)]

######################################################################################################

#SEARCH & RETURN VALUE
def search_and_return(df, search_column, search_value, return_column):
        result = df.loc[df[search_column] == search_value, return_column]
        return result.iloc[0] if not result.empty else None

######################################################################################################

#EXTRACT STRING BEFORE DELIMITER IN DATAFRAME
def extract_delimiter_dataframe(df, column_name, delimiter):
        return df[column_name].str.split(delimiter).str[0]

######################################################################################################

#OBTAIN KEY BY VALUE
def get_key_by_value(d, value):
        for key, val in d.items():
                if val == value:
                        return key
        return None

######################################################################################################

#DEFINE GENERALIZED POSITIONS
def general_position(pos):
        if pos in ['SG', 'G', 'PG', 'GF']:
                return 'G'
        if pos in ['SF', 'PF', 'F']:
                return 'F'
        if pos in ['FC', 'C']:
                return 'C'

######################################################################################################

#UPLOAD FILE FUNCTION
def upload_file(file_data):
        if file_data is not None:
                file_extension = file_data.name.split(".")[-1].lower()

                #FOR CSV FILES
                try:  
                        #CSV FILES
                        if file_extension == "csv":
                                csv_file = pd.read_csv(file_data, encoding='latin1')
                                return csv_file

                        #ZIP FILES
                        elif file_extension == "zip":
                                with zipfile.ZipFile(BytesIO(file_data.read())) as zip_file:
                                        csv_files = [f for f in zip_file.namelist() if f.endswith('.csv')]

                                        if not csv_files:
                                                st.error("ZIP file does not contain CSV files.")

                                        #RETURN DICTIONARY OF DATAFRAMES FOR EACH CSV FILE
                                        csv_dataframes = {}
                                        for csv_file in csv_files:
                                                with zip_file.open(csv_file) as file:
                                                        df = pd.read_csv(file, encoding='latin1')
                                                        csv_dataframes[csv_file] = df
                                        return csv_dataframes               

                        else:
                                st.error("Unsupported file format. Please upload a CSV or ZIP file")
                                return None
                                
                except Exception as e:
                        st.error(f"An error occurred: {e}")
        
        else:
                return None

######################################################################################################

#CALCULATING GAME DENSITY FACTOR
def calculate_game_density_factor(df):
        game_density_factors = []

        #ITERATE OVER ROW AND CALCULATE THE GAME DENSITY FACTOR
        for index, row in df.iterrows():
                current_date = row['GameDate']

                #GET THE DATES OF GAMES WITHIN 7 DAYS FROM CURRENT DATE
                games_in_past_week = df[(df['GameDate'] <= current_date) & (df['GameDate'] > current_date - delta(days=7))]

                #CALCULATE THE GAME DENSITY FACTOR
                game_density_factor = len(games_in_past_week) / 7
                game_density_factors.append(game_density_factor)

        #ADD GAME DENSITY FACTOR COLUMN TO DATAFRAME
        df['Game_Density_Factor'] = game_density_factors

        return df

######################################################################################################

def calculate_zscores(df, columns):
    #APPLY ZSCORES TO SPECIFIC COLUMNS
    df[columns] = df[columns].apply(zscore)
    
    #FILTER OUT OUTLIERS
    df = df[(df[columns].abs() < 3).all(axis=1)]
    return df
        
######################################################################################################

#STANDARD DEVIATION OF GAMELOGS
def calculate_std_deviation(team_df, stat_column):
        std_dev = team_df[stat_column].std(ddof=0)
        return std_dev

######################################################################################################

#STANDARD DEVIATION FOR MuLTIPLE STATS
def calculate_all_std_deviations(team_df, stat_column, prefix, exclude_cols = None):
        std_devs = {}

        if exclude_cols is None:
                exclude_cols = set()

        #LOOP THROUGH COLUMNS
        for stat in team_df.columns:
                if stat in exclude_cols:
                        continue

                try:
                        stat_name = f'{prefix}_std_dev_{stat}'
                        std_devs[stat_name] = calculate_std_deviation(team_df, stat)
                except:
                        pass
        
        return std_devs
