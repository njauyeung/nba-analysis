import streamlit as st

######################################################################################################
# SUPABASE - SQL CONNECTION STRING
######################################################################################################

#BUILDING DATABASE
db_username = st.secrets['database']['db_username']
db_password = st.secrets['database']['db_password']
db_host = st.secrets['database']['db_host']
db_port = st.secrets['database']['db_port']
db_name = st.secrets['database']['db_name']

#DATABASE STRING
db_url = f'postgresql+psycopg2://{db_username}:{db_password}@{db_host}:{db_port}/{db_name}?sslmode=require'

######################################################################################################
# YAHOO DEVELOPER - API KEY
######################################################################################################

yfantasy_client_id = st.secrets['yahoo_developer']['yahoo_cient_id']
yfantasy_client_secret = st.secrets['yahoo_developer']['yahoo_client_secret']
yfantasy_app_id = st.secrets['yahoo_developer']['yahoo_app_id']

######################################################################################################
# THE ODDS API - API KEY
######################################################################################################

odds_api_key_1 = st.secrets['odds_api']['odds_api_key_1']
odds_api_key_2 = st.secrets['odds_api']['odds_api_key_2']
odds_api_key_3 = st.secrets['odds_api']['odds_api_key_3']
odds_api_key_4 = st.secrets['odds_api']['odds_api_key_4']
odds_api_key_5 = st.secrets['odds_api']['odds_api_key_5']
odds_api_key_6 = st.secrets['odds_api']['odds_api_key_6']
odds_api_key_7 = st.secrets['odds_api']['odds_api_key_7']
odds_api_key_8 = st.secrets['odds_api']['odds_api_key_8']
odds_api_key_9 = st.secrets['odds_api']['odds_api_key_9']
odds_api_key_10 = st.secrets['odds_api']['odds_api_key_10']
odds_api_key_11 = st.secrets['odds_api']['odds_api_key_11']
odds_api_key_12 = st.secrets['odds_api']['odds_api_key_12']
odds_api_key_13 = st.secrets['odds_api']['odds_api_key_13']
odds_api_key_14 = st.secrets['odds_api']['odds_api_key_14']
odds_api_key_15 = st.secrets['odds_api']['odds_api_key_15']

#API KEY
odds_api_key_dict = {
                     'odds_api_key_1': odds_api_key_1,
                     'odds_api_key_2': odds_api_key_2,
                     'odds_api_key_3': odds_api_key_3,
                     'odds_api_key_4': odds_api_key_4,
                     'odds_api_key_5': odds_api_key_5,
                     'odds_api_key_6': odds_api_key_6,
                     'odds_api_key_7': odds_api_key_7,
                     'odds_api_key_8': odds_api_key_8,
                     'odds_api_key_9': odds_api_key_9,
                     'odds_api_key_10': odds_api_key_10,
                     'odds_api_key_11': odds_api_key_11,
                     'odds_api_key_12': odds_api_key_12,
                     'odds_api_key_13': odds_api_key_13,
                     'odds_api_key_14': odds_api_key_14,
                     'odds_api_key_15': odds_api_key_15,
                     }
