import pandas as pd
import streamlit as st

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
