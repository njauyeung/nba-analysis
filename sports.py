#LIBRARIES
from bs4 import BeautifulSoup
from  datetime import datetime, timedelta
import datetime as dt
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import pytz 
import re
import requests  
#import sportsdataverse as sdv
import statistics
import streamlit as st 
from streamlit_option_menu import option_menu
import time
import traceback
 
#FUNCTIONS & DICTIONARIES
from _basic_functions import *
from headers import headers_list
from _model_functions import *
from creds import *
from levers import *
from names_props_list import *

######################################################################################################################
######################################################################################################################
#SETTINGS & OPTION MENU
######################################################################################################################
######################################################################################################################

#SET PAGE CONFIG
st.set_page_config(layout='wide')

#DATE & SET TIMEZONE
est = pytz.timezone('US/Eastern')
utc_now = datetime.now(dt.timezone.utc)
est_now = utc_now.astimezone(est)
today = est_now.strftime('%Y-%m-%d')

#CURRENT SEASON
current_date = datetime.strptime(today, '%Y-%m-%d')
current_year = current_date.year
nba_season_year = get_nba_season_year(current_date=current_date, current_year=current_year)
ncaab_season_year = get_ncaab_season_year(current_date=current_date, current_year=current_year)

#DISCLAIMER FOR BETS
disclaimer = '''
             1. Higher +ve EV & +ve Kelly Criterion bets placed
             2. Day-to-Day Injury Tag causes model inaccuracies
             3. Bets Should be Placed on Same Day & Live Odds inaccuracies
             4. Teams Simulations Does not Account for Injuries
             5. Traded Players require multiple games on new team
             6. Clear Cache & Rerun When Switching NBA and NCAAB
             '''

backtest_disclaimer = '''
                      1. Injury Data Unavailable
                      2. Ensure All Bets are Updated
                      ''' 

#INITIATE ENGINE & STORE IN CACHE_RESOURCE
engine = get_engine(db_url=db_url)

######################################################################################################################
######################################################################################################################
#SESSION STATES
######################################################################################################################
######################################################################################################################

#SHARED SESSION STATES
#INITIALIZE SESSION STATE FOR TEAMS API PULL
if 'teams_data' not in st.session_state:
        st.session_state.teams_data = None

#INITIALIZE SESSION STATE FOR LEAGUE
if 'league' not in st.session_state:
        st.session_state.league = None

#INITIALIZE SESSION STATE FOR SEASON
if 'season' not in st.session_state:
        st.session_state.season = None

#INITIALIZE SESSION STATE FOR BOOKMAKER
if 'bookmaker' not in st.session_state:
        st.session_state.bookmaker = None

#INITIALIZE SESSION STATE FOR BOOKMAKER
if 'simulations' not in st.session_state:
        st.session_state.simulations = None

#INITIALIZE SESSION STATE FOR SELECTED GAME
if 'selected_game' not in st.session_state:
        st.session_state.selected_game = None

######################################################################################################################

#TEAMS SESSION STATES
#BUTTON #1 - INITIALIZE SESSION STATE
if 'teams_api_pull_button_count' not in st.session_state:
        st.session_state.teams_api_pull_button_count = 0

#BUTTON #2 - INITIALIZE SESSION STATE
if 'teams_db_pull_button_count' not in st.session_state:
        st.session_state.teams_db_pull_button_count = 0 

#BUTTON #3 - INITIALIZE SESSION STATE
if 'teams_update_api_db_bets_button_count' not in st.session_state:
        st.session_state.teams_update_api_db_bets_button_count = 0

#BUTTON #6 - INITIALIZE SESSION STATE
if 'append_db_away_ml_bets_button_count' not in st.session_state:
        st.session_state.append_db_away_ml_bets_button_count = 0

#BUTTON #7 - INITIALIZE SESSION STATE
if 'append_db_home_ml_bets_button_count' not in st.session_state:
        st.session_state.append_db_home_ml_bets_button_count = 0        

#BUTTON #8 - INITIALIZE SESSION STATE
if 'append_db_fav_cov_bets_button_count' not in st.session_state:
        st.session_state.append_db_fav_cov_bets_button_count = 0         

#BUTTON #9 - INITIALIZE SESSION STATE
if 'append_db_ud_cov_bets_button_count' not in st.session_state:
        st.session_state.append_db_ud_cov_bets_button_count = 0       
    
#INITIALIZE SESSION STATE FOR DATABASE DATA PULL  
if 'teams_database_data' not in st.session_state:
        st.session_state.teams_database_data = None  

#INITIALIZE SESSION STATE FOR TEAMS ODDS RESULTSF
if 'teams_odds_results' not in st.session_state:
        st.session_state.teams_odds_results = None

#INITIALIZE SESSION STATE FOR PLAYERS PAGE NUMBER
if 'teams_page_number' not in st.session_state:
        st.session_state.teams_page_number = 1

#INITIALIZE SESSION STATE FOR MULTIPLE BET BUTTON PRESSES
if 'teams_button_press_states' not in st.session_state:
        st.session_state['teams_button_press_states'] = {}

#INITIALIZE SESSION STATE FOR TEAMS LEAGUE SELECTION
if 'teams_league_selection' not in st.session_state:
        st.session_state.teams_league_selection = None

#INITIALIZE SESSION STATE FOR TEAMS RESULTS
if 'teams_bet_results' not in st.session_state:
        st.session_state.teams_bet_results = None

#INITIALIZE SESSION STATE FOR TEAMS ERROR LOGS
if 'teams_error_logs' not in st.session_state:
        st.session_state.teams_error_logs = None

#INITIALIZE SESSION STATE FOR TEAMS SUMMARY TOGGLE
if 'teams_summary_toggle' not in st.session_state:
        st.session_state.teams_summary_toggle = None

#INITIALIZE SESSION STATE FOR TEAMS BANKROLL
if 'teams_bankroll' not in st.session_state:
        st.session_state.teams_bankroll = None

######################################################################################################################

#PLAYERS SESSION STATES
#BUTTON #1 - INITIALIZE SESSION STATE
if 'players_api_pull_button_count' not in st.session_state:
        st.session_state.players_api_pull_button_count = 0

#BUTTON #2 - INITIALIZE SESSION STATE
if 'players_db_pull_button_count' not in st.session_state:
        st.session_state.players_db_pull_button_count = 0        

#BUTTON #3 - INITIALIZE SESSION STATE
if 'players_update_api_db_bets_button_count' not in st.session_state:
        st.session_state.players_update_api_db_bets_button_count = 0

#BUTTON #4 - INITIALIZE SESSION STATE
if 'append_db_over_bets_button_count' not in st.session_state:
        st.session_state.append_db_over_bets_button_count = 0

#BUTTON #5 - INITIALIZE SESSION STATE
if 'append_db_under_bets_button_count' not in st.session_state:
        st.session_state.append_db_under_bets_button_count = 0        

#INITIALIZE SESSION STATE FOR PLAYERS API PULL
if 'players_data' not in st.session_state:
        st.session_state.players_data = None

#INITIALIZE SESSION STATE FOR INJURIES API PULL  
if 'injury_data' not in st.session_state:
        st.session_state.injury_data = None

#INITIALIZE SESSION STATE FOR DATABASE DATA PULL  
if 'players_database_data' not in st.session_state:
        st.session_state.players_database_data = None       

#INITIALIZE SESSION STATE FOR ODDS RESULTS
if 'players_odds_results' not in st.session_state:
        st.session_state.players_odds_results = None
        
#INITIALIZE SESSION STATE FOR PLAYERS PAGE NUMBER
if 'players_page_number' not in st.session_state:
        st.session_state.players_page_number = 1

#INITIALIZE SESSION STATE FOR MULTIPLE BET BUTTON PRESSES
if 'players_button_press_states' not in st.session_state:
        st.session_state['players_button_press_states'] = {}

#INITIALIZE PLAYER PROP IN SESSION STATE
if 'player_prop' not in st.session_state:
        st.session_state.player_prop = None

#INITIALIZE PLAYER PROP SESSION IN SESSION STATE
if 'player_prop_session' not in st.session_state:
        st.session_state.player_prop_session = None

#INITIALIZE SESSION STATE FOR TEAMS LEAGUE SELECTION
if 'players_league_selection' not in st.session_state:
        st.session_state.players_league_selection = None

#INITIALIZE SESSION STATE FOR PLAYERS RESULTS
if 'players_bet_results' not in st.session_state:
        st.session_state.players_bet_results = None

#INITIALIZE SESSION STATE FOR PLAYERS ERROR LOGS
if 'players_error_logs' not in st.session_state:
        st.session_state.players_error_logs = None

#INITIALIZE SESSION STATE FOR PLAYERS SUMMARY TOGGLE
if 'players_summary_toggle' not in st.session_state:
        st.session_state.players_summary_toggle = None

#INITIALIZE SESSION STATE FOR PLAYERS BANKROLL
if 'players_bankroll' not in st.session_state:
        st.session_state.players_bankroll = None

######################################################################################################################

#MODEL TRACKER SESSION STATES
#INITIALIZE DELETE INVALID BET BUTTON
if 'delete_null_bet_button_count' not in st.session_state:
        st.session_state.delete_null_bet_button_count = False

#INITIALIZE DELETE BET BUTTON
if 'delete_bet_button_count' not in st.session_state:
        st.session_state.delete_bet_button_count = False

######################################################################################################################

#BACKTEST TRACKER SESSION STATES
#INITIALIZE MODEL TRACKER BUTTON
if 'backtest_model_tracker' not in st.session_state:
        st.session_state.backtest_model_tracker = None

#INITIALIZE CALCULATE BUTTON
if 'calculate_backtest_model_tracker' not in st.session_state:
        st.session_state.calculate_backtest_model_tracker = False

#INITIALIZE RUN TEST BUTTON
if 'run_test_button' not in st.session_state:
        st.session_state.run_test_button = 0  

######################################################################################################################

#OMENU BAR & INITIALIZE DISCLAIMERS
with st.sidebar:
        option = option_menu(menu_title = None,
        options = [
                'Tests',
                'Stats', 
                'Backtest', 
                'Results', 
                'Teams', 
                'Players'
        ],
        icons = [
                'gear',
                'clipboard-data-fill', 
                'terminal', 
                'bar-chart-fill', 
                'people-fill', 
                'person-fill'
        ],
        default_index=1)

        st.session_state.league = st.selectbox('League Selection', options=list(league_selection_dict.keys()))

        #INPUT - SEASON SELECTION
        if st.session_state.league == 'NBA':
                st.session_state.season = st.number_input('Season', value=nba_season_year, step=1)

        elif st.session_state.league == 'NCAAB':
                st.session_state.season = st.number_input('Season', value=ncaab_season_year, step=1)

######################################################################################################################
######################################################################################################################
#UNIT TEST
######################################################################################################################
######################################################################################################################

if option == 'Tests':
        st.subheader(f'Unit {option}')      

        ###############################################################################################################
        #UNIT TEST - INITIALIZE LIST FOR UNIT TESTS
        ###############################################################################################################

        #INITIALIZE THE RUN BUTTON
        st.button('Run', on_click=run_test_button)
        
        #INITIALIZE PROGRESS BAR
        unit_test_progress_col = st.columns(1)
 
        
        with st.expander('Select Unit Tests'):            
                
                unit_test_list = [
                        'Unit Test - Database - Table Pull',
                        'Unit Test - API - Get Players Data - Updated',
                        'Unit Test - API - Get Roster - NBA',
                        'Unit Test - API - Get Gamelogs - NBA',
                        'Unit Test - API - Get Teams Schedule - NBA',
                        'Unit Test - API - Get Teams ID - NBA',
                        'Unit Test - API - Get Event Odds - NBA',
                        'Unit Test - API - Get Event Odds - NCAAB',
                        'Unit Test - API - Get Players Odds - NBA',
                        'Unit Test - API - Get Players Odds - NCAAB',
                        'Unit Test - API - Get Teams Odds - NBA',
                        'Unit Test - API - Get Teams Odds - NCAAB',
                        'Unit Test - API - Get Players Data - NBA',
                        'Unit Test - API - Get Players Data - NCAAB',
                        'Unit Test - API - Get Teams Data - NBA',
                        'Unit Test - API - Get Teams Data - NCAAB',
                        'Unit Test - API - Get Injury Data',
                        'Unit Test - Calculation - Get NBA Season Year',
                        'Unit Test - Calculation - Get NCAAB Season Year',
                ]

                #UNIT TEST - PLACEHOLDER FOR RESULTS AND DATA FOR REFERENCE
                unit_test_placeholder_results = {}
                unit_test_placeholder_data = {}

                #UNIT TEST - SELECTIONS FOR RUNNING
                unit_test_selections = {}   

                #UNIT TEST - CREATE TOGGLES
                for idx, unit_test in enumerate(unit_test_list):

                        #UNIT TEST - EACH TEST WITH ROW, TOGGLE, AND RESULT
                        run_test = st.toggle(f'{idx + 1}. Run {unit_test}', key=f'toggle_{unit_test}')
                        
                        #UNIT TEST - CREATE PLACEHOLDER FOR DATA
                        unit_test_placeholder_results[unit_test] = st.empty()    
                        unit_test_placeholder_data[unit_test] = st.empty()
                        
                        #UNIT TEST - ADD TO DICTIONARY
                        unit_test_selections[unit_test] = run_test

                        st.divider()

                #UNIT TEST - BUTTON PRESS ACTION
                if st.session_state.run_test_button > 0:

                        #UNIT TEST - LENGTH OF SELECTIONS
                        total_unit_tests = len(unit_test_selections)

                        #UNIT TEST - INITIALIZE THE PROGRESS BAR
                        with unit_test_progress_col[0]:
                                unit_test_progress_bar = st.progress(0)
                                unit_test_progress_placeholder = st.empty()  
                
                        for idx, (unit_test, run_value) in enumerate(unit_test_selections.items()):

                                if unit_test_selections[unit_test] == True:
                                        
                                        try:                        
                                                ##############################################################################################
                                                #1. UNIT TESTS - DATA PULLS
                                                ##############################################################################################
                                                
                                                if unit_test == 'Unit Test - Database - Table Pull':
                                                        
                                                        #TEST TABLE - LIST
                                                        unit_test_table_names = [f'nba_teams_table_{st.session_state.season}']
                        
                                                        #TEST TABLE - PULL DATA
                                                        unit_test_table_results = get_db_table(
                                                                table_names=unit_test_table_names,
                                                                engine=engine,
                                                                show_error=False
                                                        ) 
                                                                
                                                        #TEST TABLE - CHECK IF DATAFRAME IS EMPTY
                                                        if unit_test_table_results[unit_test_table_names[0]].empty:
                                                                with unit_test_placeholder_results[unit_test]:      
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - Empty DataFrame')
                        
                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:      
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful') 

                                                        with unit_test_placeholder_data[unit_test]:
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write(unit_test_table_results)

                                                ##############################################################################################
                                                #2. UNIT TESTS - API - GET PLAYERS DATA - NBA
                                                ##############################################################################################

                                                if unit_test == 'Unit Test - API - Get Players Data - Updated - NBA':

                                                        results = get_basketball_data(
                                                                league_selection='nba',
                                                                season=st.session_state.season,
                                                                engine=engine,
                                                                headers_list=headers_list,
                                                                progress_text=unit_test_progress_placeholder,
                                                                progress_bar=unit_test_progress_bar
                                                        )

                                                        players_gamelogs_df = results['players_gamelogs_df']
                                                        players_list = results['players_list']
                                                        injury_df = results['injury_df']

                                                        teams_ids = results['teams_df']
                                                        teams_list = results['teams_list']
                                                        teams_schedules_df = results['teams_schedules_df']
                                                        teams_rosters_df = results['teams_rosters_df']
                                                        teams_gamelogs_df = results['teams_gamelogs_df']
                                                        away_gamelogs = results['away_gamelogs']
                                                        home_gamelogs = results['home_gamelogs']
                                                        boxscores = results['boxscores']

                                                        avg_away_def = results['avg_away_def']
                                                        avg_home_def = results['avg_home_def']
                                                        avg_away_off = results['avg_away_off']
                                                        avg_home_off = results['avg_home_off']
                                                        away_off_df = results['df_away_off']
                                                        home_off_df = results['df_home_off']
                                                        away_def_df = results['df_away_def']
                                                        home_def_df = results['df_home_def']

                                                        if (players_gamelogs_df.empty or
                                                            teams_gamelogs_df.empty or
                                                            teams_rosters_df.empty
                                                        ):
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - Empty DataFrame')   

                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')     
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:                                                                                
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):  
                                                                        st.write('Players Gamelogs')
                                                                        st.write(players_gamelogs_df)

                                                                        st.divider()

                                                                        st.write('Injuries')
                                                                        st.write(injury_df)

                                                                        st.divider()

                                                                        st.write('Teams')
                                                                        st.write(teams_ids)

                                                                        st.divider()

                                                                        st.write('Teams Rosters')
                                                                        st.write(teams_rosters_df)

                                                                        st.divider()

                                                                        st.write('Teams Schedules')
                                                                        st.write(teams_schedules_df)

                                                                        st.divider()
                                                                        
                                                                        st.write('Teams Gamelogs')
                                                                        st.write(teams_gamelogs_df)

                                                                        st.divider()

                                                                        st.write('Away Gamelogs')
                                                                        st.write(away_gamelogs)

                                                                        st.divider()

                                                                        st.write('Home Gamelogs')
                                                                        st.write(home_gamelogs)

                                                                        st.divider()

                                                                        st.write('Boxscores')
                                                                        st.write(boxscores)

                                                                        st.divider()

                                                                        st.write('Avg Away Defensive Efficiency')
                                                                        st.write(avg_away_def)

                                                                        st.divider()                                                                        

                                                                        st.write('Avg Home Defensive Efficiency')
                                                                        st.write(avg_home_def)

                                                                        st.divider()

                                                                        st.write('Avg Away Offensive Efficiency')
                                                                        st.write(avg_away_off)

                                                                        st.divider()

                                                                        st.write('Avg Home Offensive Efficiency')
                                                                        st.write(avg_home_off)

                                                                        st.divider()

                                                                        st.write('Away Offensive Gamelogs')
                                                                        st.write(away_off_df)

                                                                        st.divider()
                                                                        
                                                                        st.write('Home Offensive Gamelogs')
                                                                        st.write(home_off_df)

                                                                        st.divider()

                                                                        st.write('Away Defensive Gamelogs')
                                                                        st.write(away_def_df)

                                                                        st.divider()

                                                                        st.write('Home Defensive Gamelogs')
                                                                        st.write(home_def_df)
                                         
                                                ##############################################################################################
                                                #2. UNIT TESTS - API - GET ROSTER - NBA
                                                ##############################################################################################

                                                if unit_test == 'Unit Test - API - Get Roster - NBA':

                                                        roster = get_team_roster(
                                                                league_selection='nba',
                                                                team_id=2,
                                                                headers_list=headers_list
                                                        )

                                                        if roster.empty:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - Empty DataFrame')   

                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')     
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:                                                                                
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write(roster)
                                                
                                                ##############################################################################################
                                                #2. UNIT TESTS - API - GET GAMELOGS - NBA
                                                ##############################################################################################

                                                if unit_test == 'Unit Test - API - Get Gamelogs - NBA':

                                                        gamelogs = get_gamelogs(
                                                                league_selection='nba',
                                                                event_id=401705225,
                                                                headers_list=headers_list 
                                                        )

                                                        teams_df = gamelogs['teams']
                                                        players_df = gamelogs['players']

                                                        #TEST API - CHECK IF DATAFRAME IS EMPTY
                                                        if teams_df.empty:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - Teams Empty DataFrame')   

                                                        elif players_df.empty:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - Players Empty DataFrame') 
                                                                        
                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')     
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:                                                                                
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write('Teams DataFrame')
                                                                        st.write(teams_df)      

                                                                        st.divider()

                                                                        st.write('Players DataFrame')
                                                                        st.write(players_df)
                                         
                                                ##############################################################################################
                                                #2. UNIT TESTS - API - GET TEAMS SCHEDULES - NBA
                                                ##############################################################################################

                                                if unit_test == 'Unit Test - API - Get Teams Schedule - NBA':

                                                        #TEST API - GET NBA DATA
                                                        teams_schedule = get_teams_schedule(
                                                                league_selection='nba',
                                                                season=st.session_state.season,
                                                                team_id=2,
                                                                headers_list=headers_list
                                                        )

                                                        #TEST API - CHECK IF DATAFRAME IS EMPTY
                                                        if teams_schedule.empty:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - Empty DataFrame')   

                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')     
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:                                                                                
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write(teams_schedule)                                        

                                         
                                                ##############################################################################################
                                                #2. UNIT TESTS - API - GET TEAMS IDS - NBA
                                                ##############################################################################################

                                                if unit_test == 'Unit Test - API - Get Teams ID - NBA':

                                                        #TEST API - GET NBA DATA
                                                        teams_ids = get_teams_ids(
                                                                league_selection='nba',
                                                                headers_list=headers_list
                                                        )

                                                        #TEST API - CHECK IF DATAFRAME IS EMPTY
                                                        if teams_ids.empty:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - Empty DataFrame')   

                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')     
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:                                                                                
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write(teams_ids)
                                                
                                                ##############################################################################################
                                                #2. UNIT TESTS - API - GET EVENTS ODDS - NBA
                                                ##############################################################################################

                                                if unit_test == 'Unit Test - API - Get Event Odds - NBA':
                                                        
                                                        #TEST API - GET EVENTS ODDS
                                                        for key, api_key in odds_api_key_dict.items():
                                                                
                                                                #TEST API - GET EVENTS ODDS
                                                                nba_events_df = get_events_odds_api(
                                                                        sport_key='basketball_nba',
                                                                        odds_api_key=api_key
                                                                )
                                                                
                                                                if isinstance(nba_events_df, dict):
                                                                        break
                                                                        
                                                        #TEST API - CHECK IF DATAFRAME IS EMPTY
                                                        if nba_events_df.empty:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - Empty DataFrame')   

                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')     
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:                                                                                
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write(nba_events_df)

                                                ##############################################################################################
                                                #3. UNIT TESTS - API - GET EVENTS ODDS - NCAAB
                                                ##############################################################################################

                                                if unit_test == 'Unit Test - API - Get Event Odds - NCAAB':
                                                        
                                                        #TEST API - GET EVENTS ODDS
                                                        for key, api_key in odds_api_key_dict.items():
                                                                
                                                                #TEST API - GET EVENTS ODDS
                                                                mbb_events_df = get_events_odds_api(
                                                                        sport_key='basketball_ncaab',
                                                                        odds_api_key=api_key
                                                                )
                                                                
                                                                if isinstance(mbb_events_df, dict):
                                                                        break
                                                        
                                                        #TEST API - CHECK IF DATAFRAME IS EMPTY
                                                        if mbb_events_df.empty:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - Empty DataFrame')   

                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')  
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:        
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write(mbb_events_df)
                                                
                                                ##############################################################################################
                                                #4. UNIT TESTS - API - GET PLAYERS ODDS
                                                ##############################################################################################
                                                
                                                if unit_test == 'Unit Test - API - Get Players Odds - NBA':

                                                        #TEST API - GET PLAYERS ODDS
                                                        for key, api_key in odds_api_key_dict.items():
                                                
                                                                #TEST API - PULL PLAYERS ODDS DATA - PTS FOR REFERENCE
                                                                players_odds_results = get_odds(
                                                                        sport_key='basketball_nba',
                                                                        regions='us',
                                                                        odds_api_key=api_key,
                                                                        odds_type=odds_dict['PTS']
                                                                )
                        
                                                                if isinstance(players_odds_results, dict):
                                                                        break    

                                                        #TEST API - CHECK IF DATAFRAME IS EMPTY
                                                        if players_odds_results['odds_df'].empty:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - Empty DataFrame')   

                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')    
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:                                                                                
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write(players_odds_results)
                                                                
                                                ##############################################################################################
                                                #5. UNIT TESTS - API - GET PLAYERS ODDS
                                                ##############################################################################################
                                                
                                                if unit_test == 'Unit Test - API - Get Players Odds - NCAAB':

                                                        #TEST API - GET PLAYERS ODDS
                                                        for key, api_key in odds_api_key_dict.items():
                                                
                                                                #TEST API - PULL PLAYERS ODDS DATA - PTS FOR REFERENCE
                                                                players_odds_results = get_odds(
                                                                        sport_key='basketball_ncaab',
                                                                        regions='us',
                                                                        odds_api_key=api_key,
                                                                        odds_type=odds_dict['PTS']
                                                                )
                        
                                                                if isinstance(players_odds_results, dict):
                                                                        break    

                                                        #TEST API - CHECK IF DATAFRAME IS EMPTY
                                                        if players_odds_results['odds_df'].empty:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - Empty DataFrame')   

                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')  
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:                                                                                
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write(players_odds_results)  
                                                                
                                                ##############################################################################################
                                                #6. UNIT TESTS - API - GET TEAMS ODDS
                                                ##############################################################################################
                                                
                                                if unit_test == 'Unit Test - API - Get Teams Odds - NBA':

                                                        #TEST API - GET PLAYERS ODDS
                                                        for key, api_key in odds_api_key_dict.items():
                                                
                                                                #TEST API - PULL TEAMS ODDS DATA
                                                                teams_odds_results = get_odds(
                                                                        sport_key='basketball_nba',
                                                                        regions='us',
                                                                        odds_api_key=api_key,
                                                                        odds_type=odds_dict['Teams']
                                                                )
                
                                                                if isinstance(teams_odds_results, dict):
                                                                        break
                                                                        
                                                        #TEST API - CHECK IF DATAFRAME IS EMPTY
                                                        if teams_odds_results['odds_df'].empty or not teams_odds_results['odds_results_list']:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - Empty DataFrame')   

                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')  
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:        
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write(teams_odds_results)  

                                                ##############################################################################################
                                                #7. UNIT TESTS - API - GET TEAMS ODDS
                                                ##############################################################################################
                                                
                                                if unit_test == 'Unit Test - API - Get Teams Odds - NCAAB':

                                                        #TEST API - GET PLAYERS ODDS
                                                        for key, api_key in odds_api_key_dict.items():
                                                
                                                                #TEST API - PULL TEAMS ODDS DATA
                                                                teams_odds_results = get_odds(
                                                                        sport_key='basketball_ncaab',
                                                                        regions='us',
                                                                        odds_api_key=api_key,
                                                                        odds_type=odds_dict['Teams']
                                                                )
                
                                                                if isinstance(teams_odds_results, dict):
                                                                        break
                                                                        
                                                        #TEST API - CHECK IF DATAFRAME IS EMPTY
                                                        if teams_odds_results['odds_df'].empty or not teams_odds_results['odds_results_list']:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - Empty DataFrame')   

                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')  
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:                                                                                
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write(teams_odds_results)        
                                                                
                                                ##############################################################################################
                                                #8. UNIT TESTS - API - GET PLAYERS DATA - NBA
                                                ##############################################################################################

                                                if unit_test == 'Unit Test - API - Get Players Data - NBA':

                                                        #TEST API - GET PLAYERS DATA - NBA
                                                        nba_players_data = get_players_data(
                                                                league_selection='nba', 
                                                                player_drop_cols=player_drop_cols,
                                                                player_col_headers=player_col_headers,
                                                                season=st.session_state.season
                                                        )    
                                                        
                                                        #TEST API - CHECK IF RESULTS EMPTY  
                                                        if not nba_players_data:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - No Results Returned')   

                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')   
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:                                                                                
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write(nba_players_data)        
                                                                
                                                ##############################################################################################
                                                #9. UNIT TESTS - API - GET PLAYERS DATA - NCAAB
                                                ##############################################################################################

                                                if unit_test == 'Unit Test - API - Get Players Data - NCAAB':

                                                        #TEST API - GET PLAYERS DATA - NCAAB
                                                        mbb_players_data = get_players_data(
                                                                league_selection='mbb', 
                                                                player_drop_cols=player_drop_cols,
                                                                player_col_headers=player_col_headers,
                                                                season=st.session_state.season
                                                        )   
                                                        
                                                        #TEST API - CHECK IF RESULTS EMPTY                                                        
                                                        if not mbb_players_data:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - No Results Returned')   

                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')     
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:                                                                                
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write(mbb_players_data)       
                                                                
                                                ##############################################################################################
                                                #10. UNIT TESTS - API - GET TEAMS DATA - NBA
                                                ##############################################################################################

                                                if unit_test == 'Unit Test - API - Get Teams Data - NBA':

                                                        #TEST API - GET TEAMS DATA - NBA
                                                        nba_teams_data = get_teams_data(
                                                                league_selection='nba', 
                                                                bb_teams_drop_cols=bb_teams_drop_cols,
                                                                bb_col_headers=bb_col_headers,
                                                                bb_calc_cols=bb_calc_cols,
                                                                season=st.session_state.season
                                                        )                            

                                                        #TEST API - CHECK IF RESULTS EMPTY  
                                                        if not nba_teams_data:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - No Results Returned')   

                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:                                                                                
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write(nba_teams_data)        
                                                                
                                                ##############################################################################################
                                                #11. UNIT TESTS - API - GET TEAMS DATA - NCAAB
                                                ##############################################################################################

                                                if unit_test == 'Unit Test - API - Get Teams Data - NCAAB':
                                                        
                                                        #TEST API - GET TEAMS DATA - NCAAB
                                                        mbb_teams_data = get_teams_data(
                                                                league_selection='mbb', 
                                                                bb_teams_drop_cols=bb_teams_drop_cols,
                                                                bb_col_headers=bb_col_headers,
                                                                bb_calc_cols=bb_calc_cols,
                                                                season=st.session_state.season
                                                        )                            

                                                        #TEST API - CHECK IF RESULTS EMPTY  
                                                        if not mbb_teams_data:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - No Results Returned')   

                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')     
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:                                                                                
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write(mbb_teams_data)        
                                                                
                                                ##############################################################################################
                                                #12. UNIT TESTS - API - GET INJURY DATA
                                                ##############################################################################################

                                                if unit_test == 'Unit Test - API - Get Injury Data':

                                                        #TEST API - GET PLAYERS ROSTERS FROM DATABASE
                                                        players_roster_list = [f'nba_players_roster_{st.session_state.season}']
                                                 
                                                        players_roster_df = get_db_table(
                                                                table_names=players_roster_list,
                                                                engine=engine,
                                                                show_error=False
                                                        )

                                                        players_roster = players_roster_df[f'nba_players_roster_{st.session_state.season}']      
                                                        
                                                        #TEST API - INJURIES DATA FOR NBA
                                                        injury_report = get_injury_data(headers_list=headers_list)

                                                        #TEST API - CHECK IF INJURY REPORT EMPTY
                                                        if injury_report.empty:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #ERROR MESSAGE - IF DATAFRAME IS EMPTY
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - Empty DataFrame')   

                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')   
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:                                                                                
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write(injury_report)     
                                                                
                                                ##############################################################################################
                                                #13. UNIT TESTS - CALCULATION - GET NBA SEASON YEAR
                                                ##############################################################################################
                                                
                                                if unit_test == 'Unit Test - Calculation - Get NBA Season Year':

                                                        #TEST CALCULATION - GET NBA SEASON YEAR
                                                        nba_season_year = get_nba_season_year(
                                                                current_date=current_date, 
                                                                current_year=current_year
                                                        )

                                                        if nba_season_year:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')      

                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - Error Calculating Year')     
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:        
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write(nba_season_year)   
                                                
                                                ##############################################################################################
                                                #14. UNIT TESTS - CALCULATION - GET NCAAB SEASON YEAR
                                                ##############################################################################################

                                                if unit_test == 'Unit Test - Calculation - Get NCAAB Season Year':
                                                        
                                                        #TEST CALCULATION - GET NCAAB SEASON YEAR
                                                        ncaab_season_year = get_ncaab_season_year(
                                                                current_date=current_date, 
                                                                current_year=current_year
                                                        )

                                                        if ncaab_season_year:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.success(f'{unit_test} - Run Successful')      

                                                        else:
                                                                with unit_test_placeholder_results[unit_test]:
                                                                        #SUCCESS MESSAGE - IF DATAFRAME RETURNS DATA
                                                                        st.warning(f'{unit_test} - Run Unsuccessful - Error Calculating Year')   
                                                                        
                                                        with unit_test_placeholder_data[unit_test]:                                                                        
                                                                #TEST - WRITE RESULTS
                                                                with st.expander(unit_test):
                                                                        st.write(ncaab_season_year)                                   
        
                                        ##############################################################################################
                                        #UNIT TESTS - UPDATING PROGRESS COLUMNS
                                        ##############################################################################################
                                        
                                        except Exception as e:
                                                traceback_error = traceback.format_exc()
                                         
                                                with unit_test_placeholder_results[unit_test]:
                                                        st.error(f'{unit_test} Run Unsuccessful - {traceback_error}')        
                                                
                                        with unit_test_progress_col[0]:
                                                unit_test_progress_bar.progress((idx + 1) / total_unit_tests)
                                                unit_test_progress_placeholder.write(f'[{idx + 1} / {total_unit_tests}] - {unit_test}')
                        
                        ######################################################################################################
                        #UNIT TESTS - RESET FOR FUTURE RUN
                        ######################################################################################################
                
                        if st.session_state.run_test_button > 0:
                                st.session_state.run_test_button = 0 
                        
                                unit_test_progress_bar.empty()
                                unit_test_progress_placeholder.empty()

######################################################################################################################
######################################################################################################################
#STATS
######################################################################################################################
######################################################################################################################

if option == 'Stats':
        st.subheader(option)
  
        #PULL DATA
        st.button('Pull Data', on_click=players_db_pull_button)        

        #PROGRESS COLUMN INITIALIZATION
        progress_col = st.columns(1)  
        
        ######################################################################################################################
        #DATABASE BUTTON PULL
        ######################################################################################################################            
        
        if st.session_state.players_db_pull_button_count > 0:                
                with progress_col[0]:
                        db_pull_progress_bar = st.progress(0, 'Pulling DB Data')  
                
                #UPDATE PROGRESS BAR
                db_pull_progress_bar.progress(1 / 2)
                
                #TABLE PULL FUNCTION
                nba_table_names = [#NBA - TEAMS TABLE NAMES
                               f'nba_teams_table_{st.session_state.season}',
                               f'nba_gamelog_{st.session_state.season}',
                               f'nba_boxscore_{st.session_state.season}',
                               f'nba_avg_away_def_{st.session_state.season}',
                               f'nba_avg_home_def_{st.session_state.season}',
                               f'nba_avg_away_off_{st.session_state.season}',
                               f'nba_avg_home_off_{st.session_state.season}',
                               f'nba_df_home_def_{st.session_state.season}',
                               f'nba_df_away_def_{st.session_state.season}',
                               f'nba_df_home_off_{st.session_state.season}',
                               f'nba_df_away_off_{st.session_state.season}',
                               f'nba_home_gamelogs_{st.session_state.season}',
                               f'nba_away_gamelogs_{st.session_state.season}',
                               
                               #NBA - PLAYERS TABLE NAMES
                               f'nba_players_stats_{st.session_state.season}',
                               f'nba_players_roster_{st.session_state.season}',
                               f'nba_injuries_{st.session_state.season}'
                ]
                
                mbb_table_names = [#NCAAB - TEAMS TABLE NAMES
                               f'mbb_teams_table_{st.session_state.season}',
                               f'mbb_gamelog_{st.session_state.season}',
                               f'mbb_boxscore_{st.session_state.season}',
                               f'mbb_avg_away_def_{st.session_state.season}',
                               f'mbb_avg_home_def_{st.session_state.season}',
                               f'mbb_avg_away_off_{st.session_state.season}',
                               f'mbb_avg_home_off_{st.session_state.season}',
                               f'mbb_df_home_def_{st.session_state.season}',
                               f'mbb_df_away_def_{st.session_state.season}',
                               f'mbb_df_home_off_{st.session_state.season}',
                               f'mbb_df_away_off_{st.session_state.season}',
                               f'mbb_home_gamelogs_{st.session_state.season}',
                               f'mbb_away_gamelogs_{st.session_state.season}',
        
                               #NCAAB - PLAYERS TABLE NAMES
                               f'mbb_players_stats_{st.session_state.season}',
                               f'mbb_players_roster_{st.session_state.season}',
                               f'mbb_injuries_{st.session_state.season}'
                ]

                if st.session_state.league == 'NBA':
                        #DATABASE - DATA PULL
                        bb_results = get_db_table(table_names=nba_table_names,
                                                  engine=engine)

                elif st.session_state.league == 'NCAAB':
                        #DATABASE - DATA PULL
                        bb_results = get_db_table(table_names=mbb_table_names,
                                                  engine=engine)
        
                #UPDATE PROGRESS BAR
                db_pull_progress_bar.progress(1 / 2)

                ###########################################################################################
                #NBA DATA
                ###########################################################################################

                if st.session_state.league == 'NBA':
                        #TEAMS DATA
                        nba_teams_df = bb_results[f'nba_teams_table_{st.session_state.season}']
                        nba_teams_list = nba_teams_df['Team_Name'].tolist()
                        
                        nba_gamelog = bb_results[f'nba_gamelog_{st.session_state.season}']
                        nba_box_scores = bb_results[f'nba_boxscore_{st.session_state.season}']
                        nba_avg_away_def = bb_results[f'nba_avg_away_def_{st.session_state.season}']
                        nba_avg_home_def = bb_results[f'nba_avg_home_def_{st.session_state.season}']
                        nba_avg_away_off = bb_results[f'nba_avg_away_off_{st.session_state.season}']
                        nba_avg_home_off = bb_results[f'nba_avg_home_off_{st.session_state.season}']
                        nba_df_home_def = bb_results[f'nba_df_home_def_{st.session_state.season}']
                        nba_df_away_def = bb_results[f'nba_df_away_def_{st.session_state.season}']
                        nba_df_home_off = bb_results[f'nba_df_home_off_{st.session_state.season}']
                        nba_df_away_off = bb_results[f'nba_df_away_off_{st.session_state.season}']
                        nba_home_gamelogs = bb_results[f'nba_home_gamelogs_{st.session_state.season}']
                        nba_away_gamelogs = bb_results[f'nba_away_gamelogs_{st.session_state.season}']
                
                        #PLAYERS DATA
                        nba_players_stats = bb_results[f'nba_players_stats_{st.session_state.season}']
                        nba_players_roster = bb_results[f'nba_players_roster_{st.session_state.season}']  
                        nba_players_list = nba_players_roster['Player'].tolist()

                ###########################################################################################
                #NCAAB DATA
                ###########################################################################################
                
                elif st.session_state.league == 'NCAAB':                
                        #TEAMS DATA
                        mbb_teams_df = bb_results[f'mbb_teams_table_{ncaab_season_year}']
                        mbb_teams_list = mbb_teams_df['Team_Name'].tolist()
                        
                        mbb_gamelog = bb_results[f'mbb_gamelog_{st.session_state.season}']
                        mbb_box_scores = bb_results[f'mbb_boxscore_{st.session_state.season}']
                        mbb_avg_away_def = bb_results[f'mbb_avg_away_def_{st.session_state.season}']
                        mbb_avg_home_def = bb_results[f'mbb_avg_home_def_{st.session_state.season}']
                        mbb_avg_away_off = bb_results[f'mbb_avg_away_off_{st.session_state.season}']
                        mbb_avg_home_off = bb_results[f'mbb_avg_home_off_{st.session_state.season}']
                        mbb_df_home_def = bb_results[f'mbb_df_home_def_{st.session_state.season}']
                        mbb_df_away_def = bb_results[f'mbb_df_away_def_{st.session_state.season}']
                        mbb_df_home_off = bb_results[f'mbb_df_home_off_{st.session_state.season}']
                        mbb_df_away_off = bb_results[f'mbb_df_away_off_{st.session_state.season}']
                        mbb_home_gamelogs = bb_results[f'mbb_home_gamelogs_{st.session_state.season}']
                        mbb_away_gamelogs = bb_results[f'mbb_away_gamelogs_{st.session_state.season}']
                
                        #PLAYERS DATA
                        mbb_players_stats = bb_results[f'mbb_players_stats_{st.session_state.season}']
                        mbb_players_roster = bb_results[f'mbb_players_roster_{st.session_state.season}']  
                        mbb_players_list = mbb_players_roster['Player'].tolist()
        
                #RESET SESSION STATE FOR SUBSEQUENT RUNS & DEFINE VARIABLES
                st.session_state.players_database_data = bb_results
                st.session_state.players_db_pull_button_count = 0
        
                #RESET THE PROGRESS BAR
                db_pull_progress_bar.empty()
  
        ######################################################################################################
        #ACCESS SESSION STATE - TEAMS DATA    
        ######################################################################################################
        
        if 'players_database_data' in st.session_state and st.session_state.players_database_data is not None:
                
                ###########################################################################################
                #NBA DATA - ACCESS SESSION STATE
                ###########################################################################################
                
                if st.session_state.league == 'NBA':      
                        #TRY/eXCEPT STATEMENT IN CASES WHERE DATA HAS NOT BEEN PULLED YET
                        try:
                                nba_teams_df = st.session_state.players_database_data[f'nba_teams_table_{st.session_state.season}']
                                nba_box_scores = st.session_state.players_database_data[f'nba_boxscore_{st.session_state.season}']
                                nba_gamelog = st.session_state.players_database_data[f'nba_gamelog_{st.session_state.season}']
                                nba_avg_away_def = st.session_state.players_database_data[f'nba_avg_away_def_{st.session_state.season}']
                                nba_avg_home_def = st.session_state.players_database_data[f'nba_avg_home_def_{st.session_state.season}']
                                nba_avg_away_off = st.session_state.players_database_data[f'nba_avg_away_off_{st.session_state.season}']
                                nba_avg_home_off = st.session_state.players_database_data[f'nba_avg_home_off_{st.session_state.season}']
                                nba_df_home_def = st.session_state.players_database_data[f'nba_df_home_def_{st.session_state.season}']
                                nba_df_away_def = st.session_state.players_database_data[f'nba_df_away_def_{st.session_state.season}']
                                nba_df_home_off = st.session_state.players_database_data[f'nba_df_home_off_{st.session_state.season}']
                                nba_df_away_off = st.session_state.players_database_data[f'nba_df_away_off_{st.session_state.season}']
        
                                nba_home_gamelogs = st.session_state.players_database_data[f'nba_home_gamelogs_{st.session_state.season}']
                                nba_away_gamelogs = st.session_state.players_database_data[f'nba_away_gamelogs_{st.session_state.season}']
        
                        except KeyError as e:
                                st.warning('Pull Data')
                                st.stop()      
        
                        #ACCESS SESSION STATE - PLAYERS DATA
                        nba_players_stats = st.session_state.players_database_data[f'nba_players_stats_{st.session_state.season}']
                        nba_players_stats['Game_Date'] = pd.to_datetime(nba_players_stats['Game_Date'])
                        nba_players_stats['Game_Date'] = nba_players_stats['Game_Date'].dt.date

                        nba_players_roster = st.session_state.players_database_data[f'nba_players_roster_{st.session_state.season}']  

                ###########################################################################################
                #NCAAB DATA - ACCESS SESSION STATE
                ###########################################################################################
                
                elif st.session_state.league == 'NCAAB':    
                        #TRY/eXCEPT STATEMENT IN CASES WHERE GAMELOGS HAVE NOT BEEN PULLED YET
                        try:
                                mbb_teams_df = st.session_state.players_database_data[f'mbb_teams_table_{st.session_state.season}']
                                mbb_box_scores = st.session_state.players_database_data[f'mbb_boxscore_{st.session_state.season}']
                                mbb_gamelog = st.session_state.players_database_data[f'mbb_gamelog_{st.session_state.season}']
                                mbb_avg_away_def = st.session_state.players_database_data[f'mbb_avg_away_def_{st.session_state.season}']
                                mbb_avg_home_def = st.session_state.players_database_data[f'mbb_avg_home_def_{st.session_state.season}']
                                mbb_avg_away_off = st.session_state.players_database_data[f'mbb_avg_away_off_{st.session_state.season}']
                                mbb_avg_home_off = st.session_state.players_database_data[f'mbb_avg_home_off_{st.session_state.season}']
                                mbb_df_home_def = st.session_state.players_database_data[f'mbb_df_home_def_{st.session_state.season}']
                                mbb_df_away_def = st.session_state.players_database_data[f'mbb_df_away_def_{st.session_state.season}']
                                mbb_df_home_off = st.session_state.players_database_data[f'mbb_df_home_off_{st.session_state.season}']
                                mbb_df_away_off = st.session_state.players_database_data[f'mbb_df_away_off_{st.session_state.season}']                      

                                mbb_home_gamelogs = st.session_state.players_database_data[f'mbb_home_gamelogs_{st.session_state.season}']
                                mbb_away_gamelogs = st.session_state.players_database_data[f'mbb_away_gamelogs_{st.session_state.season}']
        
                        except KeyError as e:
                                st.warning('Pull Data')
                                st.stop()                                        
                
                        #ACCESS SESSION STATE - PLAYERS DATA
                        mbb_players_stats = st.session_state.players_database_data[f'mbb_players_stats_{st.session_state.season}']
                        mbb_players_stats['Game_Date'] = pd.to_datetime(mbb_players_stats['Game_Date'])
                        mbb_players_stats['Game_Date'] = mbb_players_stats['Game_Date'].dt.date            

                        mbb_players_roster = st.session_state.players_database_data[f'nba_players_roster_{st.session_state.season}']  

                stat_options = option_menu(menu_title=None,
                                           options=['Player', 'Team', 'Fantasy', 'Stats'],
                                           icons=['person-fill', 'house-fill', 'star-fill', 'clipboard-fill'],
                                           default_index=0,
                                           orientation='horizontal')

                if stat_options == 'Player':
                        if st.session_state.league == 'NBA': 
                                nba_player_list = nba_players_stats['Player'].unique().tolist()
                                selected_player = st.selectbox('Player', nba_player_list)
                                selected_player_gamelogs_raw = nba_players_stats[nba_players_stats['Player'] == selected_player]
                                adjusted_selected_player_gamelogs = selected_player_gamelogs_raw[nba_selected_players_columns]
        
                                 #REMOVE ALL STAR GAMES / SHOWCASE GAMES
                                selected_player_gamelogs = adjusted_selected_player_gamelogs[
                                        adjusted_selected_player_gamelogs['Team_Name'].isin(nba_team_names)
                                ]

                        elif st.session_state.league == 'NCAAB':
                                ncaab_player_list = mbb_players_stats['Player'].unique().tolist()
                                selected_player = st.selectbox('Player', ncaab_player_list)
                                selected_player_gamelogs_raw = mbb_players_stats[mbb_players_stats['Player'] == selected_player]
                                selected_player_gamelogs = selected_player_gamelogs_raw[ncaab_selected_players_columns] 
                        
                        #COLUMNS FOR DATA
                        player_col1, player_col2 = st.columns(2)
                        (
                         stat_pts, stat_ast, stat_trb, stat_stl, 
                         stat_blk, stat_tov, stat_three_pm, stat_fg_per, 
                         stat_three_pt_per, stat_ft_per, stat_mp
                        ) = st.tabs([
                                'PTS', 'AST', 'TRB', 
                                'STL', 'BLK', 'TOV', 
                                '3PM', 'FG%', '3P%',
                                'FT%', 'MP'])
                        
                        #IMAGE OF THE PLAYER
                        selected_player_image = selected_player_gamelogs_raw['Headshot'].unique().tolist()[0]
                  
                        #AVERAGE STATISTICS
                        mp_mean = selected_player_gamelogs['MP'].mean()
                        pts_mean = selected_player_gamelogs['PTS'].mean()
                        ast_mean = selected_player_gamelogs['AST'].mean()
                        trb_mean = selected_player_gamelogs['TRB'].mean()
                        fg_mean = selected_player_gamelogs['FG'].mean()
                        fga_mean = selected_player_gamelogs['FGA'].mean()
                        ft_mean = selected_player_gamelogs['FT'].mean()
                        fta_mean = selected_player_gamelogs['FTA'].mean()
                        threept_mean = selected_player_gamelogs['3PM'].mean()
                        threepta_mean = selected_player_gamelogs['3PA'].mean()
                        stl_mean = selected_player_gamelogs['STL'].mean()
                        blk_mean = selected_player_gamelogs['BLK'].mean()                                
                        tov_mean = selected_player_gamelogs['TOV'].mean()  
                        
                        #CALCULATION OF AD HOC STATISTICS
                        #FG% MEAN
                        try:
                                fg_per_mean = fg_mean / fga_mean
                        except ZeroDivisionError:
                                fg_per_mean = 0

                        #3P% MEAN
                        try:
                                threept_per_mean = threept_mean / threepta_mean
                        except ZeroDivsionError:
                                threept_per_mean = 0

                        #FT% MEAN
                        try:
                                ft_per_mean = ft_mean / fta_mean
                        except ZeroDivisionError:
                                ft_per_mean = 0

                        #OTHER AD HOC STATISTICS
                        selected_player_gamelogs['FG%'] = selected_player_gamelogs['FG'] / selected_player_gamelogs['FGA']         #FG%
                        selected_player_gamelogs['AST/TOV'] = selected_player_gamelogs['AST'] / selected_player_gamelogs['TOV'].replace(0, np.nan)    #TOV RATIO
                        selected_player_gamelogs['3P%'] = selected_player_gamelogs['3PM'] / selected_player_gamelogs['3PA']        #3P%
                        selected_player_gamelogs['FT%'] = selected_player_gamelogs['FT'] / selected_player_gamelogs['FTA']         #FT% 
                        selected_player_gamelogs['TS%'] = selected_player_gamelogs['PTS'] / (2 * (                                 #TS%
                                selected_player_gamelogs['FGA'] + 0.44 * selected_player_gamelogs['FTA']
                        ))
                 
                        #SELECTED PLAYER IMAGE DISPLAY
                        if selected_player_image:
                                with player_col1:
                                        st.image(selected_player_image, width=200)
                        else:
                                pass

                        #ORDER GAMELOGS IN ORDER OF EARLIEST DATE TO LATEST DATE
                        selected_player_gamelogs = selected_player_gamelogs.sort_values(by="Game_Date", ascending=True)
                 
                        #TIME SERIES OF PLAYER - STATS
                        pts_fig = line_chart_visualization(
                                df = selected_player_gamelogs,
                                date_column = "Game_Date",
                                value_column = "PTS",
                                chart_title = f"{selected_player} PTS",
                                x_column_name = "Date",
                                y_column_name = "PTS")

                        ast_fig = line_chart_visualization(
                                df = selected_player_gamelogs,
                                date_column = "Game_Date",
                                value_column = "AST",
                                chart_title = f"{selected_player} AST",
                                x_column_name = "Date",
                                y_column_name = "AST")
                        
                        orb_fig = line_chart_visualization(
                                df = selected_player_gamelogs,
                                date_column = "Game_Date",
                                value_column = "ORB",
                                chart_title = f"{selected_player} ORB",
                                x_column_name = "Date",
                                y_column_name = "ORB") 

                        drb_fig = line_chart_visualization(
                                df = selected_player_gamelogs,
                                date_column = "Game_Date",
                                value_column = "DRB",
                                chart_title = f"{selected_player} DRB",
                                x_column_name = "Date",
                                y_column_name = "DRB") 
                        
                        trb_fig = line_chart_visualization(
                                df = selected_player_gamelogs,
                                date_column = "Game_Date",
                                value_column = "TRB",
                                chart_title = f"{selected_player} TRB",
                                x_column_name = "Date",
                                y_column_name = "TRB")                        

                        stl_fig = line_chart_visualization(
                                df = selected_player_gamelogs,
                                date_column = "Game_Date",
                                value_column = "STL",
                                chart_title = f"{selected_player} STL",
                                x_column_name = "Date",
                                y_column_name = "STL") 
                        
                        blk_fig = line_chart_visualization(
                                df = selected_player_gamelogs,
                                date_column = "Game_Date",
                                value_column = "BLK",
                                chart_title = f"{selected_player} BLK",
                                x_column_name = "Date",
                                y_column_name = "BLK") 
                        
                        tov_fig = line_chart_visualization(
                                df = selected_player_gamelogs,
                                date_column = "Game_Date",
                                value_column = "TOV",
                                chart_title = f"{selected_player} TOV",
                                x_column_name = "Date",
                                y_column_name = "TOV")   
                        
                        threept_fig = line_chart_visualization(
                                df = selected_player_gamelogs,
                                date_column = "Game_Date",
                                value_column = "3PM",
                                chart_title = f"{selected_player} 3PM",
                                x_column_name = "Date",
                                y_column_name = "3PM")  

                        fgper_fig = line_chart_visualization(
                                df = selected_player_gamelogs,
                                date_column = "Game_Date",
                                value_column = "FG%",
                                chart_title = f"{selected_player} FG%",
                                x_column_name = "Date",
                                y_column_name = "FG%")   

                        threeptper_fig = line_chart_visualization(
                                df = selected_player_gamelogs,
                                date_column = "Game_Date",
                                value_column = "3P%",
                                chart_title = f"{selected_player} 3P%",
                                x_column_name = "Date",
                                y_column_name = "3P%") 

                        ftper_fig = line_chart_visualization(
                                df = selected_player_gamelogs,
                                date_column = "Game_Date",
                                value_column = "FT%",
                                chart_title = f"{selected_player} FT%",
                                x_column_name = "Date",
                                y_column_name = "FT%") 
                        
                        mp_fig = line_chart_visualization(
                                df = selected_player_gamelogs,
                                date_column = "Game_Date",
                                value_column = "MP",
                                chart_title = f"{selected_player} MP",
                                x_column_name = "Date",
                                y_column_name = "MP")

                        fouls_fig = line_chart_visualization(
                                df = selected_player_gamelogs,
                                date_column = "Game_Date",
                                value_column = "PF",
                                chart_title = f"{selected_player} Fouls",
                                x_column_name = "Date",
                                y_column_name = "Fouls")

                        tov_ratio_fig = line_chart_visualization(
                                df = selected_player_gamelogs.dropna(subset=['AST/TOV']),
                                date_column = "Game_Date",
                                value_column = "AST/TOV",
                                chart_title = f"{selected_player} TOV Ratio",
                                x_column_name = "Date",
                                y_column_name = "TOV Ratio")

                        ts_per_fig = line_chart_visualization(
                                df = selected_player_gamelogs,
                                date_column = "Game_Date",
                                value_column = "TS%",
                                chart_title = f"{selected_player} TS%",
                                x_column_name = "Date",
                                y_column_name = "TS%")
                        
                        with player_col2:
                                with stat_pts:
                                        st.metric(label='**PTS**', value=round(pts_mean, 2))

                                with stat_ast:
                                        st.metric(label='**AST**', value=round(ast_mean, 2))

                                with stat_trb:
                                        st.metric(label='**TRB**', value=round(trb_mean, 2))      

                                with stat_stl:
                                        st.metric(label='**STL**', value=round(stl_mean, 2))

                                with stat_blk:
                                        st.metric(label='**BLK**', value=round(blk_mean, 2))

                                with stat_tov:
                                        st.metric(label='**TOV**', value=round(tov_mean, 2))

                                with stat_three_pm:
                                        st.metric(label='**3PM**', value=round(threept_mean, 2))
                          
                                with stat_fg_per:
                                        st.metric(label='**FG%**', value=f'{round(fg_per_mean*100, 2)}%')

                                with stat_three_pt_per:
                                        st.metric(label='**3P%**', value=f'{round(threept_per_mean*100, 2)}%')    

                                with stat_ft_per:
                                        st.metric(label='**FT%**', value=f'{round(ft_per_mean*100, 2)}%') 

                                with stat_mp:
                                        st.metric(label='**MP**', value=round(mp_mean, 2))
                          
                        st.divider()
                        st.markdown('**Summary**')
                        
                        with st.expander('Info'):
                                st.write(f'**Current Team:** {selected_player_gamelogs['Team_Name'][
                                                              selected_player_gamelogs['Game_Date'] == selected_player_gamelogs['Game_Date'].max()].iloc[0]}')

                                st.write(f'**Position:** {selected_player_gamelogs['Position'][
                                                          selected_player_gamelogs['Game_Date'] == selected_player_gamelogs['Game_Date'].max()].iloc[0]}')

                                st.write(f'**Starter:** {selected_player_gamelogs['Starter'][
                                                         selected_player_gamelogs['Game_Date'] == selected_player_gamelogs['Game_Date'].max()].iloc[0]}')

                                st.markdown(f"**Games Played**: {len(selected_player_gamelogs)}")

                                st.markdown(f"**Games Started**: {selected_player_gamelogs['Starter'].sum()}")
                  
                        with st.expander('Gamelogs'):
                                st.dataframe(selected_player_gamelogs)

                        st.divider()

                        #ADVANCED STATISTICS
                        st.markdown('**Advanced Stats**')
                        with st.expander('TOV Ratio'):
                                st.markdown('TOV Ratio is AST / TOV & Displays Possession Efficiency')
                                st.write(tov_ratio_fig)

                        with st.expander('TS%'):
                                st.write(ts_per_fig)

                        st.divider()

                        #BASIC STATISTICS
                        st.markdown('**Basic Stats**')
                        with st.expander('PTS Time Series'):
                                st.write(pts_fig)
                         
                        with st.expander('AST Time Series'):                                
                                st.write(ast_fig)

                        with st.expander('ORB Time Series'):                         
                                st.write(orb_fig)
                         
                        with st.expander('DRB Time Series'):                                  
                                st.write(drb_fig)
                         
                        with st.expander('TRB Time Series'):                                  
                                st.write(trb_fig)
                         
                        with st.expander('STL Time Series'):
                                st.write(stl_fig)
                         
                        with st.expander('BLK Time Series'):
                                st.write(blk_fig)

                        with st.expander('TOV Time Series'):
                                st.write(tov_fig)

                        with st.expander('3PM Time Series'):
                                st.write(threept_fig)
                         
                        with st.expander('FG% Time Series'):
                                st.write(fgper_fig)
                         
                        with st.expander('3P% Series'):
                                st.write(threeptper_fig)

                        with st.expander('FT% Time Series'):
                                st.write(ftper_fig)

                        with st.expander('MP Time Series'):                                
                                st.write(mp_fig) 

                        with st.expander('Fouls Time Series'):
                                st.write(fouls_fig)
                                
                elif stat_options == 'Team':
                        if st.session_state.league == 'NBA': 
                                nba_team_list = nba_gamelog['Team_Name'].unique().tolist()
                                selected_team = st.selectbox('Team', nba_team_list)
                                selected_team_gamelogs_away_raw = nba_gamelog[nba_gamelog['Team_Name'] == selected_team]
                                selected_team_gamelogs_home_raw = nba_gamelog[nba_gamelog['Opp_Team_Name'] == selected_team]  

                                #SELECTED TEAM PLAYERS GAMELOGS
                                selected_team_players_gamelogs_raw = nba_players_stats[nba_players_stats['Team_Name'] == selected_team]

                        elif st.session_state.league == 'NCAAB':
                                ncaab_team_list = mbb_gamelog['Team_Name'].unique().tolist()
                                selected_team = st.selectbox('Team', ncaab_team_list)
                                selected_team_gamelogs_away_raw = mbb_gamelog[mbb_gamelog['Team_Name'] == selected_team]   
                                selected_team_gamelogs_home_raw = mbb_gamelog[mbb_gamelog['Opp_Team_Name'] == selected_team]

                                #SELECTED TEAM PLAYERS GAMELOGS
                                selected_team_players_gamelogs_raw = mbb_players_stats[mbb_players_stats['Team_Name'] == selected_team]

                        #SELECTED TEAM ROSTER
                        selected_team_roster_dict = {row['Player']: {'Headshot': row['Headshot'], 'Position': row['Position']}
                                                     for _, row in selected_team_players_gamelogs_raw[['Player', 'Headshot', 'Position']].drop_duplicates().iterrows()
                                                    }
                        
                        #RENAME DICTIONARY AND GAMELOGS
                        swap_dict_temp = {k: f'temp_{v}' for k, v in team_gamelogs_rename_dict.items()}
                        swap_dict_final = {f'temp_{v}': v for v in team_gamelogs_rename_dict.values()}
                        selected_team_gamelogs_home_raw = selected_team_gamelogs_home_raw.rename(columns=swap_dict_temp).rename(columns=swap_dict_final)
                        
                        #COMBINE THE DATAFRAMES
                        selected_team_gamelogs_raw = pd.concat([selected_team_gamelogs_away_raw, selected_team_gamelogs_home_raw], ignore_index=True)
                          
                        #COLUMNS FOR DATA
                        team_col1, team_col2 = st.columns(2)
                        stat_wl, stat_pts, stat_opp_pts, stat_fg_per, stat_three_pt_per, stat_ft_per, stat_trb, stat_tov = st.tabs(['W/L', 'PTS', 'Opp PTS', 'FG%', 
                                                                                                                                    '3P%', 'FT%', 'TRB', 'TOV'])
                        
                        #IMAGE OF THE TEAM
                        selected_team_image = selected_team_gamelogs_raw['Logo'].unique().tolist()[0]

                        #GAMELOGS OF TEAM             
                        selected_team_gamelogs = selected_team_gamelogs_raw[selected_team_columns]

                        if selected_team_image:
                                with team_col1:
                                        st.image(selected_team_image, width=200)
                        else:
                                pass   

                        pts_mean = selected_team_gamelogs['PTS'].mean()
                        fg_mean = selected_team_gamelogs['FG'].mean()
                        fga_mean = selected_team_gamelogs['FGA'].mean()
                        fg_per_mean = selected_team_gamelogs['FG%'].mean()
                        ast_mean = selected_team_gamelogs['AST'].mean()
                        trb_mean = selected_team_gamelogs['TRB'].mean()
                        orb_mean = selected_team_gamelogs['ORB'].mean()
                        drb_mean = selected_team_gamelogs['DRB'].mean()
                        three_pm_mean = selected_team_gamelogs['3PM'].mean()
                        three_pa_mean = selected_team_gamelogs['3PA'].mean()
                        three_per_mean = selected_team_gamelogs['3P%'].mean()
                        ft_mean = selected_team_gamelogs['FT'].mean()
                        fta_mean = selected_team_gamelogs['FTA'].mean()
                        ft_per_mean = selected_team_gamelogs['FT%'].mean()
                        stl_mean = selected_team_gamelogs['STL'].mean()
                        blk_mean = selected_team_gamelogs['BLK'].mean()
                        tov_mean = selected_team_gamelogs['TOV'].mean()
                        pf_mean = selected_team_gamelogs['PF'].mean()
                        
                        opp_pts_mean = selected_team_gamelogs['Opp_PTS'].mean()
                        opp_fg_mean = selected_team_gamelogs['Opp_FG'].mean()
                        opp_fga_mean = selected_team_gamelogs['Opp_FGA'].mean()
                        opp_fg_per_mean = selected_team_gamelogs['Opp_FG%'].mean()
                        opp_ast_mean = selected_team_gamelogs['Opp_AST'].mean()
                        opp_trb_mean = selected_team_gamelogs['Opp_TRB'].mean()
                        opp_orb_mean = selected_team_gamelogs['Opp_ORB'].mean()
                        opp_drb_mean = selected_team_gamelogs['Opp_DRB'].mean()
                        opp_three_pm_mean = selected_team_gamelogs['Opp_3PM'].mean()
                        opp_three_pa_mean = selected_team_gamelogs['Opp_3PA'].mean()
                        opp_three_per_mean = selected_team_gamelogs['Opp_3P%'].mean()
                        opp_ft_mean = selected_team_gamelogs['Opp_FT'].mean()
                        opp_fta_mean = selected_team_gamelogs['Opp_FTA'].mean()
                        opp_ft_per_mean = selected_team_gamelogs['Opp_FT%'].mean()
                        opp_stl_mean = selected_team_gamelogs['Opp_STL'].mean()
                        opp_blk_mean = selected_team_gamelogs['Opp_BLK'].mean()
                        opp_tov_mean = selected_team_gamelogs['Opp_TOV'].mean()
                        opp_pf_mean = selected_team_gamelogs['Opp_PF'].mean()
                        opp_technical_fouls_mean = selected_team_gamelogs['Opp_Technical_Fouls'].mean()
                        opp_flagrant_fouls_mean = selected_team_gamelogs['Opp_Flagrant_Fouls'].mean()

                        #W/L RATIO
                        selected_team_gamelogs['W/L'] = selected_team_gamelogs.apply(lambda row: 'W' if row['PTS'] > row['Opp_PTS'] else 'L', axis=1)
                        team_wins = (selected_team_gamelogs['W/L'] == 'W').sum()
                        team_losses = (selected_team_gamelogs['W/L'] == 'L').sum()

                        win_loss_value = f'{team_wins} - {team_losses}'
                  
                        with team_col2:
                                with stat_wl:
                                        st.metric(label='**W/L**', value=win_loss_value)

                                with stat_pts:
                                        st.metric(label='**PTS**', value=round(pts_mean, 2))

                                with stat_opp_pts:
                                         st.metric(label='**Opponent PTS**', value=round(opp_pts_mean, 2))                                     

                                with stat_fg_per:
                                        st.metric(label='**FG%**', value=round(fg_per_mean, 2))

                                with stat_three_pt_per:
                                        st.metric(label='**3P%**', value=round(three_per_mean, 2))

                                with stat_ft_per:
                                        st.metric(label='**FT%**', value=round(ft_per_mean, 2))
                          
                                with stat_trb:
                                        st.metric(label='**TRB**', value=round(trb_mean, 2))

                                with stat_tov:
                                        st.metric(label='**TOV**', value=round(tov_mean, 2))
                  
                        st.divider()

                        with st.expander('Full Year Roster'):
                                player_image_col1, player_image_col2 = st.columns(2)
                                roster_items = list(selected_team_roster_dict.items())
                          
                                for i, (player, details) in enumerate(roster_items):
                                        col = player_image_col1 if i % 2 == 0 else player_image_col2
                                        with col:
                                                st.image(details['Headshot'], width = 150)
                                                st.write(f'**{player} ({details['Position']})**')
                                                st.divider()

                        with st.expander('Player Gamelogs'):
                                st.dataframe(selected_team_players_gamelogs_raw)
                  
                        with st.expander('Team Gamelogs'):
                                st.dataframe(selected_team_gamelogs)
          
                elif stat_options == 'Fantasy':

                        #TABS FOR FANTASY FEATURES
                        (h2h_tab, ranking_tab) = st.tabs(['H2H', 'Ranking'])
                        
                        ###########################################################################################
                        #FANTASY DATA - #HEAD TO HEAD
                        ###########################################################################################
                         
                        with h2h_tab:
                         
                                #SELECTION - PLAYERS AND OPPONENT PLAYERS
                                with st.container():
                                        selection_col1, selection_col2 = st.columns(2)
                                  
                                        with selection_col1:                  
                                                selected_players = st.multiselect('Team Players', nba_players_stats['Player'].unique())
                
                                        with selection_col2:
                                                opp_selected_players = st.multiselect('Opponent Players', nba_players_stats['Player'].unique())
                        
                                h2h_col1, h2h_col2 = st.columns(2)
                                
                                with h2h_col1: 
                                        #COMBINING THE DATAFRAMES
                                        selected_players_df_raw = nba_players_stats[nba_players_stats['Player'].isin(selected_players)]
                                        selected_players_df = selected_players_df_raw[fantasy_relevant_stats]
                
                                        if not selected_players_df.empty:
                                                totals = selected_players_df.select_dtypes(include='number').sum()
                                                totals['FT%'] = (totals['FT'] / totals['FTA'] if totals['FTA'] != 0 else 0) * 100
                                                totals['FG%'] = (totals['FG'] / totals['FGA'] if totals['FGA'] != 0 else 0) * 100
                
                                                #DROP THE NON-REQUIRED COLUMNS
                                                totals = totals.drop(labels=['FG', 'FGA', 'FT', 'FTA'])
                                                                     
                                                st.subheader('Team #1 Totals')
                                                st.dataframe(totals.to_frame(name='Team Total Stats'))
        
                                                #LIST OUT THE PLAYERS
                                                for player in selected_players:
                                                        #SUB-COLUMNS
                                                        fantasy_player_col1, fantasy_player_col2 = st.columns(2)
                                                  
                                                        #PLAYER STATS AND IMAGE
                                                        selected_player_image = selected_players_df[selected_players_df['Player'] == player]['Headshot'].unique().tolist()[0]
                                                        fantasy_pts = selected_players_df[selected_players_df['Player'] == player]['PTS'].sum()
                                                        fantasy_ast = selected_players_df[selected_players_df['Player'] == player]['AST'].sum()
                                                        fantasy_trb = selected_players_df[selected_players_df['Player'] == player]['TRB'].sum()
                                                        fantasy_3pm = selected_players_df[selected_players_df['Player'] == player]['3PM'].sum()
                                                        fantasy_stl = selected_players_df[selected_players_df['Player'] == player]['STL'].sum()
                                                        fantasy_blk = selected_players_df[selected_players_df['Player'] == player]['BLK'].sum()
                                                        fantasy_tov = selected_players_df[selected_players_df['Player'] == player]['TOV'].sum()

                                                        #CALCULATING ADDITIONAL STATISTICS
                                                        fantasy_players_stats = nba_players_stats[nba_players_stats['Player'] == player]

                                                        fantasy_games_started = fantasy_players_stats['Starter'].sum()
                                                        fantasy_tov_ratio = fantasy_players_stats['AST'].sum() / fantasy_players_stats['TOV'].replace(0, np.nan).sum()
                                                        fantasy_fg_per = fantasy_players_stats['FG'].sum() / fantasy_players_stats['FGA'].sum()
                                                        fantasy_ft_per = fantasy_players_stats['FT'].sum() / fantasy_players_stats['FTA'].sum()
                                                        fantasy_ts_per = fantasy_players_stats['PTS'].sum() / (2 * (
                                                                fantasy_players_stats['FGA'].sum() + 0.44 * fantasy_players_stats['FTA'].sum()
                                                        ))
        
                                                        with fantasy_player_col1:
                                                                st.image(selected_player_image, width=100)
                                                                st.markdown(f'**{player}**')
        
                                                        with fantasy_player_col2:
                                                                st.markdown(f'**PTS: {fantasy_pts}**')
                                                                st.markdown(f'**AST: {fantasy_ast}**')
                                                                st.markdown(f'**TRB: {fantasy_trb}**')
                                                                
                                                        with st.expander('Other Stats'):
                                                                st.markdown(f'**GP: {len(fantasy_players_stats)}**')
                                                                st.markdown(f'**Started: {fantasy_games_started}**')
                                                                st.markdown(f'**3PM: {fantasy_3pm}**')
                                                                st.markdown(f'**STL: {fantasy_stl}**')
                                                                st.markdown(f'**BLK: {fantasy_blk}**')
                                                                st.markdown(f'**TOV: {fantasy_tov}**')
                                                                st.markdown(f'**FG%: {round(fantasy_fg_per, 2)}%**')
                                                                st.markdown(f'**FT%: {round(fantasy_ft_per, 2)}%**')
                                                                st.markdown(f'**TS%: {round(fantasy_ts_per, 2)}**')
                                                                st.markdown(f'**TOV Ratio: {round(fantasy_tov_ratio, 2)}**')

                                                        st.divider()
                
                                        else:
                                                pass
        
                                with h2h_col2:         
                                        #COMBINING THE OPPONENT DATAFRAMES
                                        opp_selected_players_df_raw = nba_players_stats[nba_players_stats['Player'].isin(opp_selected_players)]
                                        opp_selected_players_df = opp_selected_players_df_raw[fantasy_relevant_stats]
                
                                        if not opp_selected_players_df.empty:
                                                opp_totals = opp_selected_players_df.select_dtypes(include='number').sum()
                                                opp_totals['FT%'] = (opp_totals['FT'] / opp_totals['FTA'] if opp_totals['FTA'] != 0 else 0) * 100
                                                opp_totals['FG%'] = (opp_totals['FG'] / opp_totals['FGA'] if opp_totals['FGA'] != 0 else 0) * 100
                
                                                #DROP THE NON-REQUIRED COLUMNS
                                                opp_totals = opp_totals.drop(labels=['FG', 'FGA', 'FT', 'FTA'])
                                                                     
                                                st.subheader('Team #2 Totals')
                                                st.dataframe(opp_totals.to_frame(name='Opponent Total Stats'))
        
                                                #LIST OUT THE PLAYERS
                                                for player in opp_selected_players:
                                                        #SUB-COLUMNS
                                                        opp_fantasy_player_col1, opp_fantasy_player_col2 = st.columns(2)
                                                  
                                                        #DISPLAY SELECTED PLAYER IMAGE
                                                        opp_selected_player_image = opp_selected_players_df[opp_selected_players_df['Player'] == player]['Headshot'].unique().tolist()[0]
                                                        opp_fantasy_pts = opp_selected_players_df[opp_selected_players_df['Player'] == player]['PTS'].sum()
                                                        opp_fantasy_ast = opp_selected_players_df[opp_selected_players_df['Player'] == player]['AST'].sum()
                                                        opp_fantasy_trb = opp_selected_players_df[opp_selected_players_df['Player'] == player]['TRB'].sum()
                                                        opp_fantasy_3pm = opp_selected_players_df[opp_selected_players_df['Player'] == player]['3PM'].sum()
                                                        opp_fantasy_stl = opp_selected_players_df[opp_selected_players_df['Player'] == player]['STL'].sum()
                                                        opp_fantasy_blk = opp_selected_players_df[opp_selected_players_df['Player'] == player]['BLK'].sum()
                                                        opp_fantasy_tov = opp_selected_players_df[opp_selected_players_df['Player'] == player]['TOV'].sum()
                                                        
                                                        #CALCULATING ADDITIONAL STATISTICS
                                                        opp_fantasy_players_stats = nba_players_stats[nba_players_stats['Player'] == player]

                                                        opp_fantasy_games_started = opp_fantasy_players_stats['Starter'].sum()
                                                        opp_fantasy_tov_ratio = opp_fantasy_players_stats['AST'].sum() / opp_fantasy_players_stats['TOV'].replace(0, np.nan).sum()
                                                        opp_fantasy_fg_per = opp_fantasy_players_stats['FG'].sum() / opp_fantasy_players_stats['FGA'].sum()
                                                        opp_fantasy_ft_per = opp_fantasy_players_stats['FT'].sum() / opp_fantasy_players_stats['FTA'].sum()
                                                        opp_fantasy_ts_per = opp_fantasy_players_stats['PTS'].sum() / (2 * (
                                                                opp_fantasy_players_stats['FGA'].sum() + 0.44 * opp_fantasy_players_stats['FTA'].sum()
                                                        ))
                                                        
                                                        with opp_fantasy_player_col1:
                                                                st.image(opp_selected_player_image, width=100)
                                                                st.markdown(f'**{player}**')
        
                                                        with opp_fantasy_player_col2:
                                                                st.markdown(f'**PTS: {opp_fantasy_pts}**')
                                                                st.markdown(f'**AST: {opp_fantasy_ast}**')
                                                                st.markdown(f'**TRB: {opp_fantasy_trb}**')
                                                                
                                                        with st.expander('Other Stats'):
                                                                st.markdown(f'**GP: {len(opp_fantasy_players_stats)}**')
                                                                st.markdown(f'**Started: {opp_fantasy_games_started}**')
                                                                st.markdown(f'**3PM: {opp_fantasy_3pm}**')
                                                                st.markdown(f'**STL: {opp_fantasy_stl}**')
                                                                st.markdown(f'**BLK: {opp_fantasy_blk}**')
                                                                st.markdown(f'**TOV: {opp_fantasy_tov}**')
                                                                st.markdown(f'**FG%: {round(opp_fantasy_fg_per, 2)}%**')
                                                                st.markdown(f'**FT%: {round(opp_fantasy_ft_per, 2)}%**')
                                                                st.markdown(f'**TS%: {round(opp_fantasy_ts_per, 2)}**')
                                                                st.markdown(f'**TOV Ratio: {round(opp_fantasy_tov_ratio, 2)}**')
        
                                                        st.divider()
                  
                                        else:
                                                pass               
                                                
                        ###########################################################################################
                        #FANTASY DATA - RANKING
                        ###########################################################################################
                        
                        with ranking_tab:

                                #COMBINING THE DATAFRAMES
                                ranking_df = nba_players_stats[fantasy_relevant_stats]
                                
                                #PIVOT TABLE SUM OF STATS
                                player_summary_sum = ranking_df.pivot_table(
                                        index='Player',
                                        values=fantasy_value_columns,
                                        aggfunc='sum'
                                )

                                #CALCULATION OF TOTALS PERCENTAGES
                                player_summary_sum['FT%'] = player_summary_sum['FT'] / player_summary_sum['FTA']
                                player_summary_sum['FG%'] = player_summary_sum['FG'] / player_summary_sum['FGA']
                                player_summary_sum['TOV Ratio'] = player_summary_sum['AST'] / player_summary_sum['TOV'].replace(0, np.nan)
                                player_summary_sum['TS%'] = player_summary_sum['PTS'] / (2 * (
                                        player_summary_sum['FGA'] + 0.44 * player_summary_sum['FTA']
                                ))

                                #PIVOT TABLE MEAN OF STATS - ROUNDED TO TWO DECIMAL POINTS
                                player_summary_mean = ranking_df.pivot_table(
                                        index='Player',
                                        values=fantasy_value_columns,
                                        aggfunc='mean'
                                ) 

                                #CALCULATION OF MEANS PERCENTAGES
                                player_summary_mean['TOV Ratio'] = player_summary_mean['AST'] / player_summary_mean['TOV'].replace(0, np.nan)
                                player_summary_mean = player_summary_mean.round(2)   

                                #SELECTION OF STATS
                                ranking_stats_list = player_summary_sum.columns.tolist()
                                ranking_stats_selected = st.multiselect(
                                        'Ranking Stat', 
                                        options=ranking_stats_list
                                )

                                #POSITIVE AND NEGATIVE VALUES FOR RANKING OF STATS
                                ranking_stats_multipliers = {col: -1 if col == 'TOV' else 1 for col in ranking_stats_selected}
                                
                                with st.expander('Stat Rankings by Totals'):
                                        #GET THE DATAFRAME AND PULL THE STATS
                                        try:
                                                #GET SUBSET OF DATAFRAME
                                                ranking_stats_totals_df_sorted = player_summary_sum[ranking_stats_selected]
  
                                                #GET TOTALS OF DATAFRAME
                                                ranking_stats_totals_df_sorted['Totals Less TOV'] = sum(ranking_stats_totals_df_sorted[
                                                        col] * ranking_stats_multipliers[col] for col in ranking_stats_selected)
                                                                                               

                                                #SORTING BY TOTALS OF DATAFRAME
                                                ranking_stats_totals_df_sorted = ranking_stats_totals_df_sorted.sort_values(
                                                        by='Totals Less TOV',
                                                        ascending=False)

                                                #DROP NA VALUES
                                                ranking_stats_totals_df_sorted = ranking_stats_totals_df_sorted.dropna(
                                                        subset=ranking_stats_selected)

                                                #CHECK IF DATAFRAME IS EMPTY
                                                if not ranking_stats_totals_df_sorted.empty:
                                                        st.dataframe(ranking_stats_totals_df_sorted)
        
                                                else:
                                                        st.info('Select Stat for Ranking')
                                                        
                                        except IndexError:
                                                st.info('Select Stat for Ranking')

                                with st.expander('All Rankings by Totals'):
                                        st.dataframe(player_summary_sum)

                                with st.expander('All Rankings by Mean'):
                                        st.dataframe(player_summary_mean)
                                
                #DISPLAY STATISTICS
                elif stat_options == 'Stats':

                        if st.session_state.league == 'NBA':                         
                         
                                ###########################################################################################
                                #TEAM DATA - NBA TEAM GAMELOGS
                                ###########################################################################################
                                
                                st.subheader('NBA - Team Gamelogs')

                                with st.expander('Teams'):
                                        st.dataframe(nba_teams_df)
                                
                                with st.expander('Team Gamelogs'):
                                        st.dataframe(nba_gamelog)
                
                                with st.expander('Home Defensive Gamelogs'):
                                        st.dataframe(nba_df_home_def)
                                        
                                with st.expander('Away Defensive Gamelogs'):                        
                                        st.dataframe(nba_df_away_def)
                
                                with st.expander('Home Offensive Gamelogs'):
                                        st.dataframe(nba_df_home_off)
                                        
                                with st.expander('Away Offensive Gamelogs'):
                                        st.dataframe(nba_df_away_off)

                                with st.expander('Boxscores'):
                                        st.dataframe(nba_box_scores)

                                with st.expander('Home Gamelogs'):
                                        st.dataframe(nba_home_gamelogs)

                                with st.expander('Away Gamelogs'):
                                        st.dataframe(nba_away_gamelogs)
                
                                st.divider()

                                ###########################################################################################
                                #TEAM DATA - NBA TEAM STATISTICS
                                ###########################################################################################
                
                                st.subheader('NBA - Team Statistics')
                                
                                with st.expander('Average Away Defensive Efficiency'):
                                        st.dataframe(nba_avg_away_def)
                                        
                                with st.expander('Average Home Defensive Efficiency'):
                                        st.dataframe(nba_avg_home_def)
                
                                with st.expander('Average Away Offensive Efficiency'):
                                        st.dataframe(nba_avg_away_off)
                
                                with st.expander('Average Home Offensive Efficiency'):
                                        st.dataframe(nba_avg_home_off)
                
                                st.divider()

                                ###########################################################################################
                                #PLAYER DATA - NBA PLAYER STATISTICS
                                ###########################################################################################
                                
                                st.subheader('NBA - Player Statistics')
                                
                                with st.expander('Player Gamelogs'):
                                        st.dataframe(nba_players_stats)

                                with st.expander('Players Roster'):
                                        st.dataframe(nba_players_roster)
                
                                st.divider()
                                
                        elif st.session_state.league == 'NCAAB':      
                                
                                ###########################################################################################
                                #TEAM DATA - NCAAB TEAM GAMELOGS
                                ###########################################################################################
                                
                                #DISPLAY DATA - NCAAB
                                st.subheader('NCAAB - Team Gamelogs')

                                with st.expander('Teams'):
                                        st.dataframe(mbb_teams_df)
                                
                                with st.expander('Team Gamelogs'):              
                                        st.dataframe(mbb_gamelog)
                
                                with st.expander('Home Defensive Gamelogs'):
                                        st.dataframe(mbb_df_home_def)
                
                                with st.expander('Away Defensive Gamelogs'):
                                        st.dataframe(mbb_df_away_def)
                
                                with st.expander('Home Offensive Gamelogs'):
                                        st.dataframe(mbb_df_home_off)
                
                                with st.expander('Away Offensive Gamelogs'):
                                        st.dataframe(mbb_df_away_off)

                                with st.expander('Boxscores'):
                                        st.dataframe(mbb_box_scores)

                                with st.expander('Home Gamelogs'):
                                        st.dataframe(mbb_home_gamelogs)

                                with st.expander('Away Gamelogs'):
                                        st.dataframe(mbb_away_gamelogs)
                                
                                st.divider()
                
                                ###########################################################################################
                                #TEAM DATA - NCAAB TEAM GAMELOGS
                                ###########################################################################################
                                
                                #DISPLAY DATA - NCAAB
                                st.subheader('NCAAB - Team Statistics')
                                
                                with st.expander('Average Away Defensive Efficiency'):   
                                        st.dataframe(mbb_avg_away_def)
                
                                with st.expander('Average Home Defensive Efficiency'):
                                        st.dataframe(mbb_avg_home_def)
                
                                with st.expander('Average Away Offensive Efficiency'):
                                        st.dataframe(mbb_avg_away_off)
                
                                with st.expander('Average Home Offensive Efficiency'): 
                                        st.dataframe(mbb_avg_home_off)
                
                                st.divider()
        
                                ###########################################################################################
                                #PLAYER DATA - NCAAB PLAYER STATISTICS
                                ###########################################################################################
                
                                st.subheader('NCAAB - Player Statistics')
                                
                                with st.expander('Player Gamelogs'):
                                        st.dataframe(mbb_players_stats)

                                with st.expander('Players Roster'):
                                        st.dataframe(mbb_players_roster)
        
        #WARNING - PULL TEAMS & PLAYERS DATA
        else:
                st.warning('Pull Data')
                st.stop()

######################################################################################################################
######################################################################################################################
#BACKTESTING
######################################################################################################################
######################################################################################################################

if option == 'Backtest':
        st.subheader(option) 

        with st.expander('Disclaimers'):
                st.write(backtest_disclaimer)
  
        ######################################################################################################
        #INPUTS  
        ######################################################################################################
  
        with st.expander('Inputs'):
                backtest_button_col1, backtest_button_col2, backtest_button_col3, backtest_button_col4 = st.columns(4)

                with backtest_button_col1:
                        st.button('Pull Data', on_click=players_db_pull_button)

                with backtest_button_col2:
                        st.button('Calculate EV', on_click=calculate_backtest_model_tracker_button)
                
                #PROGRESS COLUMN INITIALIZATION
                progress_col = st.columns(1)        

                st.divider()
                
                ######################################################################################################                
                #INPUT COLUMNS
                ######################################################################################################
                
                st.markdown('**Inputs**')
                input_col1, input_col2, input_col3 = st.columns(3)                
                        
                with input_col1:                        
                        num_simulations = int(st.number_input("Simulations", min_value=1000, max_value=1000000, value=1000000))
                        min_threshold_30 = int(st.number_input("Blowout PTS Threshold", value=min_threshold_30))


                with input_col2:
                        bankroll = float(st.number_input("Bankroll", value=bankroll_lever)) 
                        nba_season_year = int(st.number_input("NBA Season", value=nba_season_year))

                with input_col3:
                        partial_kelly_factor = float(st.number_input("Partial Kelly", value=partial_kelly_factor))
                        ncaab_season_year = int(st.number_input("NCAAB Season", value=ncaab_season_year))

                st.divider()

                ######################################################################################################
                #GENERAL LEVERS
                ######################################################################################################
                
                st.markdown('**General Levers**')
                lever_col1, lever_col2, lever_col3 = st.columns(3)   
                
                with lever_col1:
                        adj_ob_tips = st.number_input('OB Tips', value=adj_ob_tips)    
                        min_alpha = st.number_input('Min Alpha', value=min_alpha)
                        league_avg_per = st.number_input('League Avg PER', value=league_avg_per)
                        min_team_factor = float(st.number_input('Min Team Stat Factor', value=min_team_factor))                  
                        
                with lever_col2:
                        adj_ft_poss = st.number_input('FT Poss', value=adj_ft_poss)
                        base_alpha = st.number_input('Base Alpha', value=base_alpha)
                        last_three_weighting = st.number_input('Rolling Games Weighting', value=last_three_weighting)
                        teams_stat_factor = float(st.number_input('Team Stat Factor', value=teams_stat_factor))                  
                        rolling_games = st.number_input('Rolling Games', value=rolling_games)
                        
                with lever_col3:
                        decay_factor = st.number_input('Decay', value=decay_factor)
                        max_alpha = st.number_input('Max Alpha', value=max_alpha)
                        injury_weighting = st.number_input('Injury Weighting', value=injury_weighting)
                        max_team_factor = float(st.number_input('Min Team Stat Factor', value=max_team_factor))   
                  
                st.divider()

                ######################################################################################################
                #FATIGUE LEVERS
                ######################################################################################################
                
                st.markdown('**Fatigue Levers**')
                fatigue_col1, fatigue_col2, fatigue_col3 = st.columns(3)

                with fatigue_col1:
                        game_density_factor_threshold = st.number_input('Game Density Threshold', value=game_density_factor_threshold)                  
                        fe_MP = st.number_input('Fatigue MP', value=fatigue_effects['MP'])
                        fe_AST = st.number_input('Fatigue AST', value=fatigue_effects['AST'])
                        
                with fatigue_col2:
                        fe_PTS = st.number_input('Fatigue PTS', value=fatigue_effects['PTS'])                        
                        fe_3PM = st.number_input('Fatigue 3PM', value=fatigue_effects['3PM'])
                        fe_STL = st.number_input('Fatigue STL', value=fatigue_effects['STL'])
                
                with fatigue_col3:
                        fe_TRB = st.number_input('Fatigue TRB', value=fatigue_effects['TRB'])
                        fe_BLK = st.number_input('Fatigue BLK', value=fatigue_effects['BLK'])
                        fe_TOV = st.number_input('Fatigue TOV', value=fatigue_effects['TOV'])      
                  
                st.divider()
                
                ######################################################################################################
                #INJURY LEVERS
                ######################################################################################################
                
                st.markdown('**Injury Levers**')
                injury_toggle = st.toggle('Injuries', value=True)
                
                if injury_toggle:
                        injury_col1, injury_col2, injury_col3 = st.columns(3)
                        
                        with injury_col1:
                                g_MP = st.number_input('Injury (G) MP', value=stat_pos_weights['G']['MP'])                                
                                g_PTS = st.number_input('Injury (G) PTS', value=stat_pos_weights['G']['PTS'])
                                g_TRB = st.number_input('Injury (G) TRB', value=stat_pos_weights['G']['TRB'])
                                g_AST = st.number_input('Injury (G) AST', value=stat_pos_weights['G']['AST'])
                                g_3PM = st.number_input('Injury (G) 3PM', value=stat_pos_weights['G']['3PM'])
                                g_STL = st.number_input('Injury (G) STL', value=stat_pos_weights['G']['STL'])        
                                g_BLK = st.number_input('Injury (G) BLK', value=stat_pos_weights['G']['BLK'])
                                g_TOV = st.number_input('Injury (G) TOV', value=stat_pos_weights['G']['TOV'])                                
                                
                        with injury_col2:
                                f_MP = st.number_input('Injury (F) MP', value=stat_pos_weights['F']['MP'])   
                                f_PTS = st.number_input('Injury (F) PTS', value=stat_pos_weights['F']['PTS'])
                                f_TRB = st.number_input('Injury (F) TRB', value=stat_pos_weights['F']['TRB'])
                                f_AST = st.number_input('Injury (F) AST', value=stat_pos_weights['F']['AST'])
                                f_3PM = st.number_input('Injury (F) 3PM', value=stat_pos_weights['F']['3PM'])
                                f_STL = st.number_input('Injury (F) STL', value=stat_pos_weights['F']['STL'])
                                f_BLK = st.number_input('Injury (F) BLK', value=stat_pos_weights['F']['BLK'])
                                f_TOV = st.number_input('Injury (F) TOV', value=stat_pos_weights['F']['TOV']) 
                                
                        with injury_col3:  
                                c_MP = st.number_input('Injury (C) MP', value=stat_pos_weights['C']['MP'])   
                                c_PTS = st.number_input('Injury (C) PTS', value=stat_pos_weights['C']['PTS'])
                                c_TRB = st.number_input('Injury (C) TRB', value=stat_pos_weights['C']['TRB'])
                                c_AST = st.number_input('Injury (C) AST', value=stat_pos_weights['C']['AST'])
                                c_3PM = st.number_input('Injury (C) 3PM', value=stat_pos_weights['C']['3PM'])
                                c_STL = st.number_input('Injury (C) STL', value=stat_pos_weights['C']['STL'])
                                c_BLK = st.number_input('Injury (C) BLK', value=stat_pos_weights['C']['BLK'])
                                c_TOV = st.number_input('Injury (C) TOV', value=stat_pos_weights['C']['TOV']) 
        
                        #REZIP THE INJURY & FATIGUE LEVERS
                        fatigue_effects = {'MP': fe_MP,
                                           '3PM': fe_3PM,
                                           'PTS': fe_PTS,
                                           'TRB': fe_TRB,
                                           'AST': fe_AST,
                                           'BLK': fe_BLK,
                                           'STL': fe_STL,
                                           'TOV': fe_TOV}
        
                        stat_pos_weights = {'G': {'MP': g_MP, 'PTS': g_PTS, 'TRB': g_TRB, 'AST': g_AST, '3PM': g_3PM, 'BLK': g_BLK, 'STL': g_STL, 'TOV': g_TOV},
                                            'F': {'MP': f_MP, 'PTS': f_PTS, 'TRB': f_TRB, 'AST': f_AST, '3PM': f_3PM, 'BLK': f_BLK, 'STL': f_STL, 'TOV': f_TOV},
                                            'C': {'MP': c_MP, 'PTS': c_PTS, 'TRB': c_TRB, 'AST': c_AST, '3PM': c_3PM, 'BLK': c_BLK, 'STL': c_STL, 'TOV': c_TOV}}

                ######################################################################################################################
                #EXPORTING THE LEVERS TO A CSV FILE
                ######################################################################################################################
                
                #ZIPPING UP THE LEVERS INTO A DICTIONARY, CONVERTING TO A PANDAS DATAFRAME, AND EXPORTING AS A CSV
                levers_dict = {#INPUTS
                               'num_simulations': num_simulations,
                               'blowout_pts_threshold_for_minutes_reduction': min_threshold_30,
                               'bankroll': bankroll,
                               'partial_kelly_factor': partial_kelly_factor,

                               #GENERAL LEVERS
                               'league_average_player_efficiency_rating': league_avg_per,
                               'out_of_bounds_tips_pct': adj_ob_tips,
                               'ft_possession_pct_factor': adj_ft_poss,
                               'weighting_of_last_three_games': last_three_weighting,
                               'number_of_rolling_games': rolling_games,
                               'injury_weighting': injury_weighting,

                               #ALPHA AND DECAY LEVERS 
                               'base_alpha': base_alpha,
                               'minimum_decay_alpha': min_alpha,
                               'maximum_decay_alpha': max_alpha,
                               'decay_factor': decay_factor,

                               #TEAM STAT FACTORS
                               'teams_stat_factor': teams_stat_factor,
                               'minimum_team_factor': min_team_factor,                        
                               'maximum_team_factor': max_team_factor,                                
                        
                               #FATIGUE LEVERS
                               'game_density_factor_threshold': game_density_factor_threshold,
                               'fatigue_MP_adjustment': fe_MP,
                               'fatigue_AST_adjustment': fe_AST,
                               'fatigue_PTS_adjustment': fe_PTS,
                               'fatigue_3PM_adjustment': fe_3PM,
                               'fatigue_STL_adjustment': fe_STL,
                               'fatigue_TRB_adjustment': fe_TRB,
                               'fatigue_BLK_adjustment': fe_BLK,
                               'fatigue_TOV_adjustment': fe_TOV,

                               #GUARD INJURY LEVERS
                               'guard_injury_MP_adjustment': g_MP,
                               'guard_injury_PTS_adjustment': g_PTS,
                               'guard_injury_TRB_adjustment': g_TRB,
                               'guard_injury_AST_adjustment': g_AST,
                               'guard_injury_3PM_adjustment': g_3PM,
                               'guard_injury_STL_adjustment': g_STL,                               
                               'guard_injury_BLK_adjustment': g_BLK,
                               'guard_injury_TOV_adjustment': g_TOV,
                               
                               #FORWARD INJURY LEVERS
                               'forward_injury_MP_adjustment': f_MP,
                               'forward_injury_PTS_adjustment': f_PTS,
                               'forward_injury_TRB_adjustment': f_TRB,
                               'forward_injury_AST_adjustment': f_AST,
                               'forward_injury_3PM_adjustment': f_3PM,
                               'forward_injury_STL_adjustment': f_STL,                               
                               'forward_injury_BLK_adjustment': f_BLK,
                               'forward_injury_TOV_adjustment': f_TOV,

                               #CENTER INJURY LEVERS
                               'center_injury_MP_adjustment': c_MP,
                               'center_injury_PTS_adjustment': c_PTS,
                               'center_injury_TRB_adjustment': c_TRB,
                               'center_injury_AST_adjustment': c_AST,
                               'center_injury_3PM_adjustment': c_3PM,
                               'center_injury_STL_adjustment': c_STL,                               
                               'center_injury_BLK_adjustment': c_BLK,
                               'center_injury_TOV_adjustment': c_TOV,
                              }

                levers_df = pd.DataFrame([levers_dict])
                levers_csv = levers_df.to_csv(index=False).encode('utf-8')
                
                #DOWNLOAD BUTTON FOR THE LEVERS
                with backtest_button_col3:
                        st.download_button(label = 'Export Levers',
                                           data = levers_csv,
                                           file_name = 'levers_export.csv',
                                           mime='text/csv'
                                          )
                               
                ######################################################################################################################
                #DATABASE BUTTON PULL
                ######################################################################################################################            
                
                if st.session_state.players_db_pull_button_count > 0:                
                        with progress_col[0]:
                                db_pull_progress_bar = st.progress(0, 'Pulling DB Data')  

                        #MODEL TRACKER QUERY
                        model_tracker = select_table(table_name='model_tracker', engine=engine)
                        
                        #UPDATE PROGRESS BAR
                        db_pull_progress_bar.progress(1 / 2)
                        
                        #TABLE PULL FUNCTION
                        nba_table_names = [#NBA - TEAMS TABLE NAMES
                                       f'nba_teams_table_{st.session_state.season}',
                                       f'nba_gamelog_{st.session_state.season}',
                                       f'nba_boxscore_{st.session_state.season}',
                                       f'nba_avg_away_def_{st.session_state.season}',
                                       f'nba_avg_home_def_{st.session_state.season}',
                                       f'nba_avg_away_off_{st.session_state.season}',
                                       f'nba_avg_home_off_{st.session_state.season}',
                                       f'nba_df_home_def_{st.session_state.season}',
                                       f'nba_df_away_def_{st.session_state.season}',
                                       f'nba_df_home_off_{st.session_state.season}',
                                       f'nba_df_away_off_{st.session_state.season}',
                                       f'nba_home_gamelogs_{st.session_state.season}',
                                       f'nba_away_gamelogs_{st.session_state.season}',
                                       
                                       #NBA - PLAYERS TABLE NAMES
                                       f'nba_players_stats_{st.session_state.season}',
                                       f'nba_players_roster_{st.session_state.season}',
                                       f'nba_injuries_{st.session_state.season}'
                        ]
                        
                        mbb_table_names = [
                                       #NCAAB - TEAMS TABLE NAMES
                                       f'mbb_teams_table_{st.session_state.season}',
                                       f'mbb_gamelog_{st.session_state.season}',
                                       f'mbb_boxscore_{st.session_state.season}',
                                       f'mbb_avg_away_def_{st.session_state.season}',
                                       f'mbb_avg_home_def_{st.session_state.season}',
                                       f'mbb_avg_away_off_{st.session_state.season}',
                                       f'mbb_avg_home_off_{st.session_state.season}',
                                       f'mbb_df_home_def_{st.session_state.season}',
                                       f'mbb_df_away_def_{st.session_state.season}',
                                       f'mbb_df_home_off_{st.session_state.season}',
                                       f'mbb_df_away_off_{st.session_state.season}',
                                       f'mbb_home_gamelogs_{st.session_state.season}',
                                       f'mbb_away_gamelogs_{st.session_state.season}',
                
                                       #NCAAB - PLAYERS TABLE NAMES
                                       f'mbb_players_stats_{st.session_state.season}',
                                       f'mbb_players_roster_{st.session_state.season}',
                                       f'mbb_injuries_{st.session_state.season}',
                                        ]
                        
                        if st.session_state.league == 'NBA':
                                #DATABASE - DATA PULL
                                bb_results = get_db_table(table_names=nba_table_names,
                                                          engine=engine)

                        elif st.session_state.league == 'NCAAB':
                                #DATABASE - DATA PULL
                                bb_results = get_db_table(table_names=mbb_table_names,
                                                          engine=engine)
                                
                        #UPDATE PROGRESS BAR
                        db_pull_progress_bar.progress(1 / 2)

                        ###########################################################################################
                        #NBA DATA
                        ###########################################################################################

                        if st.session_state.league == 'NBA':                        
                                #TEAMS DATA
                                nba_teams_df = bb_results[f'nba_teams_table_{st.session_state.season}']
                                nba_teams_list = nba_teams_df['Team_Name'].tolist()
                                
                                nba_gamelog = bb_results[f'nba_gamelog_{st.session_state.season}']
                                nba_box_scores = bb_results[f'nba_boxscore_{st.session_state.season}']
                                nba_avg_away_def = bb_results[f'nba_avg_away_def_{st.session_state.season}']
                                nba_avg_home_def = bb_results[f'nba_avg_home_def_{st.session_state.season}']
                                nba_avg_away_off = bb_results[f'nba_avg_away_off_{st.session_state.season}']
                                nba_avg_home_off = bb_results[f'nba_avg_home_off_{st.session_state.season}']
                                nba_df_home_def = bb_results[f'nba_df_home_def_{st.session_state.season}']
                                nba_df_away_def = bb_results[f'nba_df_away_def_{st.session_state.season}']
                                nba_df_home_off = bb_results[f'nba_df_home_off_{st.session_state.season}']
                                nba_df_away_off = bb_results[f'nba_df_away_off_{st.session_state.season}']
                                nba_home_gamelogs = bb_results[f'nba_home_gamelogs_{st.session_state.season}']
                                nba_away_gamelogs = bb_results[f'nba_away_gamelogs_{st.session_state.season}']
                        
                                #PLAYERS DATA
                                nba_players_stats = bb_results[f'nba_players_stats_{st.session_state.season}']
                                nba_players_roster = bb_results[f'nba_players_roster_{st.session_state.season}']  
                                nba_players_list = nba_players_roster['Player'].tolist()

                        ###########################################################################################
                        #NCAAB DATA
                        ###########################################################################################
                        
                        elif st.session_state.league == 'NCAAB':                        
                                #TEAMS DATA
                                mbb_teams_df = bb_results[f'mbb_teams_table_{st.session_state.season}']
                                mbb_teams_list = mbb_teams_df['Team_Name'].tolist()
                                
                                mbb_gamelog = bb_results[f'mbb_gamelog_{st.session_state.season}']
                                mbb_box_scores = bb_results[f'mbb_boxscore_{st.session_state.season}']
                                mbb_avg_away_def = bb_results[f'mbb_avg_away_def_{st.session_state.season}']
                                mbb_avg_home_def = bb_results[f'mbb_avg_home_def_{st.session_state.season}']
                                mbb_avg_away_off = bb_results[f'mbb_avg_away_off_{st.session_state.season}']
                                mbb_avg_home_off = bb_results[f'mbb_avg_home_off_{st.session_state.season}']
                                mbb_df_home_def = bb_results[f'mbb_df_home_def_{st.session_state.season}']
                                mbb_df_away_def = bb_results[f'mbb_df_away_def_{st.session_state.season}']
                                mbb_df_home_off = bb_results[f'mbb_df_home_off_{st.session_state.season}']
                                mbb_df_away_off = bb_results[f'mbb_df_away_off_{st.session_state.season}']
                                mbb_home_gamelogs = bb_results[f'mbb_home_gamelogs_{st.session_state.season}']
                                mbb_away_gamelogs = bb_results[f'mbb_away_gamelogs_{st.session_state.season}']
                        
                                #PLAYERS DATA
                                mbb_players_stats = bb_results[f'mbb_players_stats_{st.session_state.season}']
                                mbb_players_roster = bb_results[f'mbb_players_roster_{st.session_state.season}']  
                                mbb_players_list = mbb_players_roster['Player'].tolist()
                
                        #RESET SESSION STATE FOR SUBSEQUENT RUNS & DEFINE VARIABLES
                        st.session_state.players_database_data = bb_results
                        st.session_state.backtest_model_tracker = model_tracker
                        st.session_state.players_db_pull_button_count = 0
                
                        #RESET THE PROGRESS BAR
                        db_pull_progress_bar.empty()
          
                ######################################################################################################
                #ACCESS SESSION STATE - TEAMS DATA    
                ######################################################################################################
                
                if ('players_database_data' in st.session_state and 
                    st.session_state.players_database_data is not None and
                    'backtest_model_tracker' in st.session_state and
                    st.session_state.backtest_model_tracker is not None):
                        
                        ###########################################################################################
                        #NBA DATA - ACCESS SESSION STATE
                        ###########################################################################################

                        if st.session_state.league == 'NBA':
                                #TRY/eXCEPT STATEMENT IN CASES WHERE DATA HAS NOT BEEN PULLED YET
                                try:
                                        nba_teams_df = st.session_state.players_database_data[f'nba_teams_table_{st.session_state.season}']
                                        nba_gamelog = st.session_state.players_database_data[f'nba_gamelog_{st.session_state.season}']
                                        nba_avg_away_def = st.session_state.players_database_data[f'nba_avg_away_def_{st.session_state.season}']
                                        nba_avg_home_def = st.session_state.players_database_data[f'nba_avg_home_def_{st.session_state.season}']
                                        nba_avg_away_off = st.session_state.players_database_data[f'nba_avg_away_off_{st.session_state.season}']
                                        nba_avg_home_off = st.session_state.players_database_data[f'nba_avg_home_off_{st.session_state.season}']
                                        nba_df_home_def = st.session_state.players_database_data[f'nba_df_home_def_{st.session_state.season}']
                                        nba_df_away_def = st.session_state.players_database_data[f'nba_df_away_def_{st.session_state.season}']
                                        nba_df_home_off = st.session_state.players_database_data[f'nba_df_home_off_{st.session_state.season}']
                                        nba_df_away_off = st.session_state.players_database_data[f'nba_df_away_off_{st.session_state.season}']

                                        nba_home_gamelogs = st.session_state.players_database_data[f'nba_home_gamelogs_{st.session_state.season}']
                                        nba_away_gamelogs = st.session_state.players_database_data[f'nba_away_gamelogs_{st.session_state.season}']
        
                                except KeyError as e:
                                        with backtest_button_col4:
                                                st.warning('Pull Data')
                                                st.stop()      
                        
                                #ACCESS SESSION STATE - PLAYERS DATA
                                nba_players_stats = st.session_state.players_database_data[f'nba_players_stats_{st.session_state.season}']
                                nba_players_stats['Game_Date'] = pd.to_datetime(nba_players_stats['Game_Date'])
                                nba_players_stats['Game_Date'] = nba_players_stats['Game_Date'].dt.date

                        ###########################################################################################
                        #NCAAB DATA - ACCESS SESSION STATE
                        ###########################################################################################

                        elif st.session_state.league == 'NCAAB':
                                #TRY/eXCEPT STATEMENT IN CASES WHERE DATA HAS NOT BEEN PULLED YET
                                try:
                                        mbb_teams_df = st.session_state.players_database_data[f'mbb_teams_table_{st.session_state.season}']
                                        mbb_gamelog = st.session_state.players_database_data[f'mbb_gamelog_{st.session_state.season}']
                                        mbb_avg_away_def = st.session_state.players_database_data[f'mbb_avg_away_def_{st.session_state.season}']
                                        mbb_avg_home_def = st.session_state.players_database_data[f'mbb_avg_home_def_{st.session_state.season}']
                                        mbb_avg_away_off = st.session_state.players_database_data[f'mbb_avg_away_off_{st.session_state.season}']
                                        mbb_avg_home_off = st.session_state.players_database_data[f'mbb_avg_home_off_{st.session_state.season}']
                                        mbb_df_home_def = st.session_state.players_database_data[f'mbb_df_home_def_{st.session_state.season}']
                                        mbb_df_away_def = st.session_state.players_database_data[f'mbb_df_away_def_{st.session_state.season}']
                                        mbb_df_home_off = st.session_state.players_database_data[f'mbb_df_home_off_{st.session_state.season}']
                                        mbb_df_away_off = st.session_state.players_database_data[f'mbb_df_away_off_{st.session_state.season}']
                                
                                        mbb_home_gamelogs = st.session_state.players_database_data[f'mbb_home_gamelogs_{st.session_state.season}']
                                        mbb_away_gamelogs = st.session_state.players_database_data[f'mbb_away_gamelogs_{st.session_state.season}']
        
                                except KeyError as e:
                                        with backtest_button_col4:
                                                st.warning('Pull Data')
                                                st.stop()                                        
                        
                                #ACCESS SESSION STATE - PLAYERS DATA
                                mbb_players_stats = st.session_state.players_database_data[f'mbb_players_stats_{st.session_state.season}']
                                mbb_players_stats['Game_Date'] = pd.to_datetime(mbb_players_stats['Game_Date'])
                                mbb_players_stats['Game_Date'] = mbb_players_stats['Game_Date'].dt.date            
                        
                        #BACKTESTING MODEL TRACKER
                        model_tracker = st.session_state.backtest_model_tracker
                
                #WARNING - PULL TEAMS & PLAYERS DATA
                else:
                        with backtest_button_col4:
                                st.warning('Pull Data')
                                st.stop()
  
        ############################################################################################################################
        #CALCULATE EV BUTTON
        #############################################################################################################################
        
        if st.session_state.calculate_backtest_model_tracker == True:

                ######################################################################################################################
                #CALCULATE HISTORICAL INJURY REPORT
                ######################################################################################################################
                 
                if st.session_state.league == 'NBA':
                        #RENAME COLUMNS
                        nba_injury_report = nba_players_stats[nba_players_stats['Did_Not_Play'] == True][['Player', 'Team_Name', 'Game_Date', 'Did_Not_Play']]
                        nba_injury_report = nba_injury_report.rename(columns={'Team_Name': 'Team', 'Game_Date': 'Date'})
                        
                elif st.session_state.league == 'NCAAB':
                        #OBTAIN DATA
                        mbb_injury_report = mbb_players_stats[mbb_players_stats['Did_Not_Play'] == True][['Player', 'Team_Name', 'Game_Date', 'Did_Not_Play']]
                        mbb_injury_report = mbb_injury_report.rename(columns={'Team_Name': 'Team', 'Game_Date': 'Date'})  
                        
                ######################################################################################################################
                #ITERATION TO RECALCULATE THE EXPECTED VALUE OF THE RESULTS  
                ######################################################################################################################

                try:
                        #LOGS & PRE-DEFINED VARIABLES
                        model_tracker = model_tracker.dropna(subset=['Result'])
                        model_tracker[['New_Expected_Value', 'New_Kelly_Criterion', 'New_Optimal_Bet_Size']] = None

                except AttributeError as e:
                        with backtest_button_col4:
                                st.warning('Pull Data')
                                st.stop()
          
                error_logs = []
                
                #PROGRESS BAR & TIMING
                with progress_col[0]:
                        ev_progress_bar = st.progress(0, 'Calculating EV')  
                        progress_placeholder = st.empty()
        
                #RECORD START TIME
                start_time = time.time()
          
                for i, (idx, row) in enumerate(model_tracker.iterrows()):
        
                        ##############################################################################################################
                        #TRY/EXCEPT STATEMENT - HANDLE INDEX ERRORS WHERE GAME DATE NOT FOUND
                        ##############################################################################################################
        
                        try:
                        
                                odds = row['Odds_Type']
                                bet_line = row['Odds']
                                game_date_str = row['Bet_Date']
                                game_date = datetime.strptime(game_date_str,'%Y-%m-%d').date()
                                game_date_year = game_date.year
                          
                                ##############################################################################################################
                                #DEFINING LEAGUE
                                ##############################################################################################################                        
        
                                if st.session_state.league == 'NBA':
                                        teams_df = nba_teams_df
                                        gamelog = nba_gamelog
                                        avg_away_def = nba_avg_away_def
                                        avg_home_def = nba_avg_home_def
                                        avg_away_off = nba_avg_away_off
                                        avg_home_off = nba_avg_home_off
                                        df_home_def = nba_df_home_def
                                        df_away_def = nba_df_away_def
                                        df_home_off = nba_df_home_off
                                        df_away_off = nba_df_away_off
                                        home_gamelogs = nba_home_gamelogs
                                        away_gamelogs = nba_away_gamelogs
                                        adjusted_players_stats = nba_players_stats
                                        injury_report = nba_injury_report

                                        #REMOVE ALL STAR GAMES / SHOWCASE GAMES
                                        players_stats = adjusted_players_stats[
                                                adjusted_players_stats['Team_Name'].isin(nba_team_names)
                                        ]
                                 
                                        #CHECK FOR GAME DATE AND SEASON
                                        game_date_season = get_nba_season_year(current_date=game_date, current_year=game_date_year)
                                        if st.session_state.season != game_date_season:

                                                model_tracker.at[idx, 'New_Kelly_Criterion'] = None
                                                model_tracker.at[idx, 'New_Expected_Value'] = None
                                                model_tracker.at[idx, 'New_Optimal_Bet_Size'] = None
                                                
                                                #SUCCESS - SHOW PROGRESS BAR COMPLETED
                                                ev_progress_bar.progress((idx + 1) / len(model_tracker))
                                                progress_placeholder.write(f'{idx + 1} of {len(model_tracker)}')
                                        
                                                continue
                                
                                elif st.session_state.league == 'NCAAB':
                                        teams_df = mbb_teams_df
                                        gamelog = mbb_gamelog
                                        avg_away_def = mbb_avg_away_def
                                        avg_home_def = mbb_avg_home_def
                                        avg_away_off = mbb_avg_away_off
                                        avg_home_off = mbb_avg_home_off
                                        df_home_def = mbb_df_home_def
                                        df_away_def = mbb_df_away_def
                                        df_home_off = mbb_df_home_off
                                        df_away_off = mbb_df_away_off
                                        home_gamelogs = mbb_home_gamelogs
                                        away_gamelogs = mbb_away_gamelogs
                                        players_stats = mbb_players_stats
                                        injury_report = mbb_injury_report          

                                        #CHECK FOR GAME DATE AND SEASON
                                        game_date_season = get_ncaab_season_year(current_date=game_date, current_year=game_date_year)
                                        if st.session_state.season != game_date_season:

                                                model_tracker.at[idx, 'New_Kelly_Criterion'] = None
                                                model_tracker.at[idx, 'New_Expected_Value'] = None
                                                model_tracker.at[idx, 'New_Optimal_Bet_Size'] = None
                                                
                                                #SUCCESS - SHOW PROGRESS BAR COMPLETED
                                                ev_progress_bar.progress((idx + 1) / len(model_tracker))
                                                progress_placeholder.write(f'{idx + 1} of {len(model_tracker)}')
                                                
                                                continue
                                
                                #INJURY REPORT - SUBSET OF INJURIES ON GAME DATE
                                injury_report = injury_report[injury_report['Date'] == game_date]
                
                                ##############################################################################################################
                                #PLAYER PROP BET VARIABLES
                                ##############################################################################################################
                                
                                if row['Prop_Category'] == 'Player Prop':
                                        #BASIC VARIABLES & DATAFRAMES
                                        selected_player = row['Player_Team']
                                        player_prop = row['Prop_Type']
                                        selected_props = row['Prop']
                                        selected_player_stats_df = players_stats[(players_stats['Player'] == selected_player) &
                                                                                 (players_stats['Did_Not_Play'] != True) &
                                                                                 (players_stats['Game_Date'] < game_date)]
                
                                        #FINDING HOME/AWAY/PLAYER TEAM
                                        filtered_player_stats = players_stats[(players_stats['Player'] == selected_player) &
                                                                              (players_stats['Game_Date'] == game_date)]
                                        
                                        
                                        if not filtered_player_stats.empty:
                                                team = filtered_player_stats['Team_Name'].iloc[0]
                                                
                                                if filtered_player_stats['Home_Away'].iloc[0] == 'home':
                                                        home_team = filtered_player_stats['Team_Name'].iloc[0]
                                                        away_team = filtered_player_stats['Opp_Team_Name'].iloc[0]
                
                                                else:
                                                        home_team = filtered_player_stats['Opp_Team_Name'].iloc[0]
                                                        away_team = filtered_player_stats['Team_Name'].iloc[0]
                
                                                #TEAM AS HOME TEAM OR AWAY TEAM
                                                if team == home_team:
                                                        home_or_away = 'Home'
                        
                                                else:
                                                        home_or_away = 'Away'      
                                                        
                                        ######################################################################################################################
                                        #CALCULATE HISTORICAL PLAYER ROSTER
                                        ######################################################################################################################                                            
                                                        
                                        players_roster = players_stats[(players_stats['Game_Date'] == game_date)]
                                        players_roster = players_roster[['Player_ID', 'Player', 'Position', 'Team_Name', 'Headshot']]   
                                                
                                ##############################################################################################################
                                #MONEYLINE & SPREAD BET VARIABLES     
                                ##############################################################################################################
                                
                                elif row['Prop_Category'] in ('Moneyline', 'Spread'):
                                        
                                        #CHECK IF PLAYER_TEAM IS IN TEAM_NAME COLUMN
                                        if not gamelog[(gamelog['Game_Date'] == game_date) &
                                                       (gamelog['Team_Name'] == row['Player_Team'])].empty:
                
                                                #PLAYER_TEAM IS AWAY TEAM
                                                away_team = row['Player_Team']
                                                home_team = gamelog.loc[(gamelog['Game_Date'] == game_date) &
                                                                        (gamelog['Team_Name'] == row['Player_Team']), 'Opp_Team_Name'].iloc[0]
                
                                        #CHECK IF PLAYER_TEAM IS IN OPP_TEAM_NAME COLUMN
                                        else:
                                                #PLAYER_TEAM IS HOME TEAM
                                                home_team = row['Player_Team']
                                                away_team = gamelog.loc[(gamelog['Game_Date'] == game_date) &
                                                                        (gamelog['Opp_Team_Name'] == row['Player_Team']), 'Team_Name'].iloc[0]
                
                                        if row['Prop_Category'] == 'Spread':
                                                spread_selection = row['Prop']
                                                fav_ud = row['Over_Under']
                          
                                ##############################################################################################################
                                #GENERAL VARIABLES           
                                ##############################################################################################################
                                
                                #GAMELOG / HOME OFF / HOME DEF / AWAY OFF / AWAY DEF
                                gamelog = gamelog[gamelog['Game_Date'] < game_date]
                                home_gamelogs = home_gamelogs[home_gamelogs['Game_Date'] < game_date]
                                away_gamelogs = away_gamelogs[away_gamelogs['Game_Date'] < game_date]
                                df_home_off = df_home_off[df_home_off['Game_Date'] < game_date]
                                df_away_off = df_away_off[df_away_off['Game_Date'] < game_date]
                                df_home_def = df_home_def[df_home_def['Game_Date'] < game_date]
                                df_away_def = df_away_def[df_away_def['Game_Date'] < game_date]
                
                                #LEAGUE AVERAGES
                                avg_away_def = calculate_off_def(gamelog_df=df_away_def, merge_df=teams_df, bb_calc_cols=bb_calc_cols)
                                avg_home_def = calculate_off_def(gamelog_df=df_home_def, merge_df=teams_df, bb_calc_cols=bb_calc_cols)
                                avg_away_off = calculate_off_def(gamelog_df=away_gamelogs, merge_df=teams_df, bb_calc_cols=bb_calc_cols)
                                avg_home_off = calculate_off_def(gamelog_df=home_gamelogs, merge_df=teams_df, bb_calc_cols=bb_calc_cols)
                                         
                                ##############################################################################################################
                                #ODDS CONVERSION - AMERICAN TO DECIMAL
                                ##############################################################################################################
                                
                                if odds == "American":
                                        if bet_line > 0:
                                                bet_line = (bet_line/100)+1
                                        else:
                                                bet_line = (100/abs(bet_line))+1 

                                        #SET THE ODDS TO DECIMAL IN THE MODEL TRACKER
                                        model_tracker.at[idx, 'Odds'] = bet_line
                                
                                ##############################################################################################################
                                #BOX SCORES CALCULATION
                                ##############################################################################################################   
                                        
                                #RUNNING THE SCORES SIMULATION FUNCTION AND 
                                scores_simulation_dict = scores_simulation(#AVERAGES
                                                                           avg_away_def=avg_away_def,
                                                                           avg_home_def=avg_home_def,
                                                                           avg_away_off=avg_away_off,
                                                                           avg_home_off=avg_home_off,
                                                        
                                                                           #GAMELOGS
                                                                           df_home_def=df_home_def,
                                                                           df_away_def=df_away_def,
                                                                           df_home_off=df_home_off,
                                                                           df_away_off=df_away_off,
                                                        
                                                                           #INPUTS
                                                                           num_simulations=num_simulations,
                                                                           home_team=home_team,
                                                                           away_team=away_team,
                                                        
                                                                           #LEVERS
                                                                           adj_ob_tips=adj_ob_tips,
                                                                           adj_ft_poss=adj_ft_poss,
                                                                           )
                
                                ##############################################################################################################
                                #TEAMS SPREAD EXPECTED VALUE CALCULATION
                                ##############################################################################################################
                
                                if row['Prop_Category'] == 'Spread':
                
                                        #OBTAIN DATA
                                        spread = scores_simulation_dict['spread']
                
                                        ######################################################################################################
                                        #SPREADS EXPECTED VALUE (EV) - CALCULATION
                                        ###################################################################################################### 
                
                                        #SPREAD COVERAGE COUNT
                                        fav_cover_spread_count = np.sum(spread > spread_selection)
                                        ud_cover_spread_count = np.sum(spread < spread_selection)
                                        
                                        #SPREAD COVERAGE PERCENTAGE                
                                        fav_cover_spread_per = fav_cover_spread_count / num_simulations
                                        ud_cover_spread_per = ud_cover_spread_count / num_simulations
                                        
                                        #EXPECTED VALue SPREADS
                                        if fav_ud == 'Underdog':
                                                kelly_criterion = ((bet_line - 1) * ud_cover_spread_per - (1 - ud_cover_spread_per)) / (bet_line - 1)  
                                                expected_value = (fav_cover_spread_per * bet_line) - (ud_cover_spread_per)
                
                                        elif fav_ud == 'Favorite': 
                                                kelly_criterion = ((bet_line - 1) * fav_cover_spread_per - (1 - fav_cover_spread_per)) / (bet_line - 1) 
                                                expected_value = (ud_cover_spread_per * bet_line) - (fav_cover_spread_per)
                
                                ##############################################################################################################
                                #TEAMS MONEYLINE EXPECTED VALUE CALCULATION
                                ##############################################################################################################
                                
                                if row['Prop_Category'] == 'Moneyline':
                
                                        #OBTAIN DATA
                                        home_wins_count = scores_simulation_dict['home_wins_count']
                                        away_wins_count = scores_simulation_dict['away_wins_count']
                        
                                        ######################################################################################################
                                        #MONEYLINE EXPECTED VALUE (EV) - CALCULATION
                                        ######################################################################################################
                                        
                                        #MONEYLINE WIN PERCENTAGE
                                        home_win_per = home_wins_count / num_simulations
                                        away_win_per = away_wins_count / num_simulations
                                        
                                        #EXPECTED VALUE & KELLY CRITERION MONEYLINE
                                        if row['Player_Team'] == home_team:
                                                kelly_criterion = ((bet_line - 1) * home_win_per - (1 - home_win_per)) / (bet_line - 1)  
                                                expected_value = (home_win_per * bet_line) - (away_win_per)
                                                
                                        elif row['Player_Team'] == away_team:
                                                kelly_criterion = ((bet_line - 1) * away_win_per - (1 - away_win_per)) / (bet_line - 1)                                              
                                                expected_value = (away_win_per * bet_line) - (home_win_per)
                          
                                ##############################################################################################################
                                #PLAYERS EXPECTED VALUE CALCULATION
                                ##############################################################################################################                 
                                
                                elif row['Prop_Category'] == 'Player Prop':                
                        
                                        #OBTAIN DATA
                                        home_total_pts_array = scores_simulation_dict['home_total_pts_array']
                                        away_total_pts_array = scores_simulation_dict['away_total_pts_array']
                                        avg_home_off_adj = scores_simulation_dict['avg_home_off_adj']
                                        avg_home_def_adj = scores_simulation_dict['avg_home_def_adj']
                                        avg_away_off_adj = scores_simulation_dict['avg_away_off_adj']
                                        avg_away_def_adj = scores_simulation_dict['avg_away_def_adj']
                                
                                        ######################################################################################################
                                        #INJURIES (IF APPLICABLE) - DEFINED VARIABLES
                                        ###################################################################################################### 
                                
                                        if injury_toggle:
                                                #OBTAIN THE POSITIONS FOR ALL PLAYERS
                                                player_positions = players_stats[['Player', 'Position']].drop_duplicates()
                                          
                                                #INJURY REPORT - HOME & AWAY TEAMS
                                                home_injury_report = injury_report[injury_report['Team'] == home_team] 
                                                home_injury_report.rename(columns={'Name': 'Player'}, inplace=True)
                                          
                                                away_injury_report = injury_report[injury_report['Team'] == away_team]
                                                away_injury_report.rename(columns={'Name': 'Player'}, inplace=True)
                                                
                                                #FILTER FOR THE TEAMS THE PLAYER HAS PLAYED FOR IN THE SEASON (SNIPPET OF THE SEASON
                                                player_games = players_stats[(players_stats['Player'] == selected_player) &
                                                                             (players_stats['Game_Date'] < game_date)]
                                          
                                                player_latest_games_per_team = (player_games.sort_values('Game_Date').groupby('Team_Name', as_index=False).last())
                                                player_unique_teams = player_latest_games_per_team[['Game_Date', 'Player', 'Team_Name']]  

                                                #GET THE LATEST TEAM THAT THE PLAYER HAS PLAYED FOR
                                                player_latest_team_date = player_unique_teams['Game_Date'].max()
                                                player_latest_team = player_unique_teams[player_unique_teams['Game_Date'] == player_latest_team_date]['Team_Name'].iloc[0]
                                                
                                                ######################################################################################################
                                                #HOME AVERAGE STATS BY PLAYER
                                                ######################################################################################################
                                                
                                                #OBTAIN LATEST ROSTER & GAMELOGS FOR PLAYERS FROM HOME TEAM
                                                home_players_gamelog_full_season = players_stats[(players_stats['Team_Name'] == home_team) &
                                                                                                 (players_stats['Game_Date'] < game_date)]
                                                
                                                home_latest_game_date = home_players_gamelog_full_season['Game_Date'].max()
                                                home_latest_roster_df = home_players_gamelog_full_season[home_players_gamelog_full_season['Game_Date'] == home_latest_game_date]
                                                home_latest_roster = home_latest_roster_df['Player'].unique().tolist()
                                                home_past_roster = home_players_gamelog_full_season['Player'].unique().tolist()

                                                #APPEND CURRENT PLAYER TO THE HOME ROSTER IF THEY ARE ON THE ROSTER
                                                if (selected_player not in home_latest_roster and 
                                                    selected_player in home_past_roster and 
                                                    player_latest_team == home_team):
                                                        home_latest_roster.append(selected_player)
                                          
                                                home_players_gamelog = players_stats[players_stats['Player'].isin(home_latest_roster)]
        
                                                #CALCULATE THE AVERAGE STATS FOR PLAYERS
                                                home_stats_to_avg = home_players_gamelog[relevant_columns] 
                                                home_avg_stats_by_player_without_position = home_stats_to_avg.groupby('Player', as_index=False)[relevant_stats].mean() 
                                          
                                                #MERGE THE PLAYER POSITION BACK IN - HOME PLAYERS
                                                home_avg_stats_by_player = home_avg_stats_by_player_without_position.merge(player_positions, on='Player', how='left')
        
                                                ######################################################################################################
                                                #AWAY AVERAGE STATS BY PLAYER
                                                ######################################################################################################
                                                
                                                #OBTAIN LATEST ROSTER & GAMELOGS FOR PLAYERS FROM AWAY TEAM
                                                away_players_gamelog_full_season = players_stats[(players_stats['Team_Name'] == away_team) &
                                                                                                 (players_stats['Game_Date'] < game_date)]
                                                
                                                away_latest_game_date = away_players_gamelog_full_season['Game_Date'].max()
                                                away_latest_roster_df = away_players_gamelog_full_season[away_players_gamelog_full_season['Game_Date'] == away_latest_game_date]
                                                away_latest_roster = away_latest_roster_df['Player'].unique().tolist()
                                                away_past_roster = away_players_gamelog_full_season['Player'].unique().tolist()

                                                #APPEND CURRENT PLAYER TO THE AWAY ROSTER IF THEY ARE ON THE ROSTER
                                                if (selected_player not in away_latest_roster and 
                                                    selected_player in away_past_roster and
                                                    player_latest_team == away_team):
                                                        away_latest_roster.append(selected_player)
                                                
                                                away_players_gamelog = players_stats[players_stats['Player'].isin(away_latest_roster)]
        
                                                #CALCULATE THE AVERAGE STATS FOR PLAYERS
                                                away_stats_to_avg = away_players_gamelog[relevant_columns] 
                                                away_avg_stats_by_player_without_position = away_stats_to_avg.groupby('Player', as_index=False)[relevant_stats].mean()                                                 
        
                                                #MERGE THE PLAYER POSITION BACK IN - AWAY PLAYERS
                                                away_avg_stats_by_player = away_avg_stats_by_player_without_position.merge(player_positions, on='Player', how='left')
                                                
                                                #LIST OF INJURED PLAYERS
                                                home_injured_list = home_injury_report['Player'].tolist()
                                                away_injured_list = away_injury_report['Player'].tolist()
                                                
                                                #REDISTRIBUTE INJURY STATISTICS FOR PLAYERS - HOME & AWAY
                                                home_roster_injuries = redistribute_stats(injury_df=home_avg_stats_by_player,
                                                                                          relevant_stats=relevant_stats,
                                                                                          player_column='Player',
                                                                                          general_pos_column='Position',
                                                                                          stat_weights=stat_pos_weights,
                                                                                          injured_players=home_injured_list
                                                                                         )
                                        
                                                away_roster_injuries = redistribute_stats(injury_df=away_avg_stats_by_player,
                                                                                          relevant_stats=relevant_stats,
                                                                                          player_column='Player',
                                                                                          general_pos_column='Position',
                                                                                          stat_weights=stat_pos_weights,
                                                                                          injured_players=away_injured_list
                                                                                         )
                                          
                                                #SETTING THE PLAYER ROSTER FOR INJURIES
                                                if team == home_team:
                                                        player_injury_df = home_roster_injuries
                                        
                                                elif team == away_team:
                                                        player_injury_df = away_roster_injuries
                                
                                        else:
                                                player_injury_df = pd.DataFrame()
                                                                  
                                        ######################################################################################################
                                        #PLAYER PROP - CALCULATION
                                        ###################################################################################################### 
                                        
                                        #PLAYER PROP PASSED AS A VARIABLE
                                        result = player_prop_calculation(#PLAYER & INJURY DATAFRAMES
                                                                         selected_player_stats_df=selected_player_stats_df,
                                                                         injury_df=player_injury_df,
                                                                         avg_home_off_adj=avg_home_off_adj,
                                                                         avg_home_def_adj=avg_home_def_adj,
                                                                         avg_away_off_adj=avg_away_off_adj,
                                                                         avg_away_def_adj=avg_away_def_adj,
                                
                                                                         #SCORES SIMULATION ARRAYS
                                                                         home_total_pts_array=home_total_pts_array,
                                                                         away_total_pts_array=away_total_pts_array,   
                                
                                                                         #INPUTS
                                                                         home_or_away=home_or_away, 
                                                                         home_team=home_team,
                                                                         away_team=away_team,
                                                                         num_simulations=num_simulations, 
                                                                         stat=player_prop,
                                                                         selected_player=selected_player,
                                                                         selected_props=selected_props,
                        
                                                                         #LEVERS - AS ADJUSTED FROM ABOVE
                                                                         base_alpha=base_alpha,
                                                                         league_avg_per=league_avg_per,    
                                                                         decay_factor=decay_factor,
                                                                         min_alpha=min_alpha,
                                                                         max_alpha=max_alpha,
                                                                         last_three_weighting=last_three_weighting,
                                                                         injury_weighting=injury_weighting,
                                                                         game_density_factor_threshold=game_density_factor_threshold,
                                                                         fatigue_effects=fatigue_effects,
                                                                         min_threshold_30=min_threshold_30,
                                                                         min_ranges=min_ranges,
                                                                         min_adj=min_adj,
                                                                         rolling_games=rolling_games,
                                                                         teams_stat_factor=teams_stat_factor,
                                                                         max_team_factor=max_team_factor,
                                                                         min_team_factor=min_team_factor
                                                                         )
                
                                        #OBTAIN DATA
                                        count_above_threshold = result['count_above_threshold']
                                        count_below_threshold = result['count_below_threshold']
                                
                                        ######################################################################################################
                                        #EXPECTED VALUE (EV) / KELLY CRITERION - CALCULATIONS
                                        ######################################################################################################    
                
                                        #OVER AND UNDER PERCENTAGES
                                        over_per = count_above_threshold / num_simulations
                                        under_per = count_below_threshold / num_simulations
                
                                        #EXPECTED VALUE CALCULATION
                                        if row['Over_Under'] == 'Over':
                                                kelly_criterion = ((bet_line - 1) * over_per - (1 - over_per)) / (bet_line - 1)                                            
                                                expected_value = (over_per * bet_line) - (under_per)  
                                        
                                        elif row['Over_Under'] == 'Under':
                                                kelly_criterion = ((bet_line - 1) * under_per - (1 - under_per)) / (bet_line - 1)       
                                                expected_value = (under_per * bet_line) - (over_per)                        

                                ######################################################################################################
                                #OPTIMAL BET SIZING
                                ######################################################################################################
                                
                                if kelly_criterion > 0 and expected_value > 0:
                                        optimal_bet_size = partial_kelly_factor * kelly_criterion * bankroll 
                                else:
                                        optimal_bet_size = 0
                                
                                ######################################################################################################
                                #RESULTS DICTIONARY - CONSOLIDATION
                                ###################################################################################################### 
                                        
                                model_tracker.at[idx, 'New_Kelly_Criterion'] = kelly_criterion
                                model_tracker.at[idx, 'New_Expected_Value'] = expected_value
                                model_tracker.at[idx, 'New_Optimal_Bet_Size'] = optimal_bet_size
                                
                                #SUCCESS - SHOW PROGRESS BAR COMPLETED
                                ev_progress_bar.progress((i + 1) / len(model_tracker))
                                progress_placeholder.write(f'{i + 1} of {len(model_tracker)}')
                            
                        except (KeyError, ValueError, IndexError) as e:
        
                                teams_error_string = f'{row['Bet_Date']} - ID: {row['ID']} - {row['Player_Team']} {row['Prop_Type']}'
                                players_error_string = f'{row['Bet_Date']} - ID: {row['ID']} - {row['Player_Team']} {row['Over_Under']} {row['Prop']} {row['Prop_Type']}'
                          
                                if isinstance(e, IndexError):
                                        if row['Prop_Category'] in ('Moneyline', 'Spread'):
                                                error_logs.append(f'Error (Index) - {teams_error_string}')
                
                                        else:
                                                error_logs.append(f'Error (Index) - {players_error_string} {e}')
        
                                if isinstance(e, ValueError):
                                        if row['Prop_Category'] in ('Moneyline', 'Spread'):
                                                error_logs.append(f'Error (Value Empty Dataframe) - {teams_error_string} - Check if Team Played')
                
                                        else:
                                                error_logs.append(f'Error (Value Empty Dataframe) - {players_error_string} - Check if Player Played')  
        
                                if isinstance(e, KeyError):

                                        if row['Prop_Category'] in ('Moneyline', 'Spread'):
                                                error_logs.append(f'Error (Key Prop Bet Mismatch) - {teams_error_string} {e}')
                                                
                                        else:
                                                error_logs.append(f'Error (Key Prop Bet Mismatch) - {players_error_string} {e}') 

                                #ERROR - SHOW PROGRESS BAR COMPLETED
                                ev_progress_bar.progress((i + 1) / len(model_tracker))
                                progress_placeholder.write(f'{i + 1} of {len(model_tracker)}')
                                
                #RESET THE PROGRESS BAR WHEN COMPLETED
                ev_progress_bar.empty()
                progress_placeholder.empty()
        
                #RECORD END TIME & CALCULATE TIME
                end_time = time.time()
                total_time_seconds = end_time - start_time
                minutes, seconds = divmod(total_time_seconds, 60)

                #DISPLAY END TIME AND START TIME
                with backtest_button_col4:
                        st.success(f'Run Time: {int(minutes)}M:{seconds:.2f}S')
          
                ######################################################################################################################
                #ERROR LOGS
                ######################################################################################################################
                
                #DISPLAY THE ERROR LOGS
                if error_logs:
                        with st.expander('Error Logs'):
                                for error in error_logs:
                                        st.warning(error)

                ######################################################################################################################
                #CLEAN UP RESULTS FROM BACKTEST
                ######################################################################################################################
                
                #DISPLAY THE UPDATED EXPECTED VALUES
                final_model_tracker = model_tracker[['Bet_Date', 
                                                     'Bet_Wager',
                                                     'Over_Under',
                                                     'Odds',
                                                     'Player_Team', 
                                                     'Prop_Type', 
                                                     'Prop', 
                                                     'Result', 
                                                     'Calculated_Edge', 
                                                     'New_Expected_Value',
                                                     'New_Kelly_Criterion',
                                                     'New_Optimal_Bet_Size'
                                                    ]]
                
                final_model_tracker = final_model_tracker.dropna(subset=['New_Expected_Value'])
                final_model_tracker['New_Result'] = final_model_tracker.apply(calculate_new_ev_result, axis=1)

                #ORIGINAL PROFIT & LOSS COLUMN
                final_model_tracker['Original_Profit_Loss'] = final_model_tracker.apply(lambda row: 
                                                                                        #CASE 1 - ROW RESULT WAS WON (EXPECTED VALUE)
                                                                                        (row['Odds'] * row['Bet_Wager'] - row['Bet_Wager']) if row['Result'] == 'WON'

                                                                                        #CASE 2 - ROW RESULT WAS LOST (LOST WAGER)
                                                                                        else -row['Bet_Wager'] if row['Result'] == 'LOST'

                                                                                        #CASE 3 - OTHER CASES
                                                                                        else 0, axis=1)

                #NEW PROFIT & LOSS COLUMN
                final_model_tracker['New_Profit_Loss'] = final_model_tracker.apply(lambda row: 
                                                                                   #CASE 1 - ORIGINAL AND NEW RESULTS WERE BOTH WON (EXPECTED VALUE)
                                                                                   (row['Odds'] * row['New_Optimal_Bet_Size'] - row['New_Optimal_Bet_Size']) if row['New_Result'] == 'WON' and row['Result'] == 'WON'

                                                                                   #CASE 2 - ORIGINAL RESULT WAS WON AND NEW RESULT WAS LOST (SAVED BET)
                                                                                   else 0 if row['New_Result'] == 'WON' and row['Result'] == 'LOST'

                                                                                   #CASE 3 - ORIGINAL AND NEW RESULTS WERE BOTH LOST (NEGATIVE BET WAGER)
                                                                                   else -row['New_Optimal_Bet_Size'] if row['New_Result'] == 'LOST' and row['Result'] == 'LOST'

                                                                                   #CASE 4 - ORIGINAL RESULT WAS WON AND NEW RESULT WAS LOST (SAVED BET)
                                                                                   else 0 if row['New_Result'] == 'LOST' and row['Result'] == 'WON'

                                                                                   #CASE 5 - OTHER CASES
                                                                                   else 0, axis=1)

                st.divider()
          
                ######################################################################################################################
                #TABLE - RESULTS
                ######################################################################################################################
          
                with st.expander('Results'):
                        st.markdown('**Win/Loss %**')
                        original_win_count = (final_model_tracker['Result'] == 'WON').sum()
                        original_loss_count = (final_model_tracker['Result'] == 'LOST').sum()
                        original_win_per = round(original_win_count/(original_win_count + original_loss_count), 4) * 100

                        new_win_count = (final_model_tracker['New_Result'] == 'WON').sum()
                        new_loss_count = (final_model_tracker['New_Result'] == 'LOST').sum()
                        new_win_per = round(new_win_count/(new_win_count + new_loss_count), 4) * 100
                        
                        st.markdown(f'**Original Win/Loss**: {original_win_per}%')
                        st.markdown(f'**New Win/Loss**: {new_win_per}%')
                        
                        st.divider()
                        
                        st.markdown('**Results Table**')
                        results_df = final_model_tracker.set_index('Bet_Date')
                        st.dataframe(results_df)

                ######################################################################################################################
                #GRAPHING - PROFIT/LOSS LINE GRAPH
                ######################################################################################################################

                #TOTAL PROFIT & LOSS  GRAPH
                cumulative_profit_loss_fig = calculate_cumulative_profit_loss(filtered_model_tracker=final_model_tracker)

                with st.expander('Total Profit & Loss'):
                        st.write(cumulative_profit_loss_fig)  

                st.divider()
          
                #DEFINE PROFIT & LOSS CATEGORIES
                prop_types = final_model_tracker['Prop_Type'].unique()
                prop_figs = {}

                for prop in prop_types:
                        filtered_data = final_model_tracker[final_model_tracker['Prop_Type'] == prop]
                        prop_figs[prop] = calculate_cumulative_profit_loss(filtered_model_tracker=filtered_data)

                #DISPLAY GRAPHS
                for prop, fig in prop_figs.items():
                        if fig:
                                with st.expander(f'{prop} - Profit & Loss'):
                                        st.write(fig)
                
                #RESET CALCULATE EV BUTTON FOR SUBSEQUENT RUNS
                st.session_state.calculate_backtest_model_tracker = False

        #INFO - CLICK CALCULATE EV
        else:
                with backtest_button_col4:
                        st.info('Calculate EV')
                        st.stop()

######################################################################################################################
######################################################################################################################
#DASHBOARD
######################################################################################################################
######################################################################################################################

if option == 'Results':    
        st.subheader(option)

        #UPLOAD MODEL TRACKER TO DATABASE - TRY/EXCEPT STATEMENT
        #ON FIRST-TIME RUNS WITH A NEW DATABASE INSTANCE, NEED TO CHECK IF THE DATABASE HAS THE TABLE MODEL TRACKER
        try:
                ##############################################################################################################
                #QUERIES
                ##############################################################################################################
        
                #MODEL TRACKER QUERY
                model_tracker = select_table(table_name='model_tracker', engine=engine)
                model_tracker['Net_Return'] = model_tracker['Bet_Return'] - model_tracker['Bet_Wager']

        except:
                with st.expander('Upload Tracker'):
                        uploaded_file = st.file_uploader('Upload CSV', type=['csv'])
        
                        if st.button('Upload to DB'):
                                if uploaded_file:
                                        df = upload_csv_to_db(uploaded_file=uploaded_file, 
                                                              table_name='model_tracker')
        
                                else:
                                        st.warning('Upload CSV - Refresh Dashboard')
                st.stop()

        #NULL BETS QUERY
        model_null_results = get_db_null_table(engine=engine,
                                               table_name='model_tracker',
                                               column_name='Result')     

        ######################################################################################################
        #DELETE PENDING BET RESULTS
        ######################################################################################################

        with st.expander('Pending Bet Results'):
                if not model_null_results.empty:
                        st.markdown(f'**On Bet Deletion Refresh Page**')
                        
                        #INITIALIZE OPTIONS
                        null_bet_options = [f"{row['ID']} - {row['Bet_Date']} - {row['Player_Team']} {row['Prop_Type']}"
                                            if row['Prop_Type'] == 'Moneyline' else
                                            f"{row['ID']} - {row['Bet_Date']} - {row['Player_Team']} {row['Prop']} {row['Prop_Type']}"
                                            if row['Prop_Type'] == 'Spread' else
                                            f"{row['ID']} - {row['Bet_Date']} - {row['Player_Team']} {row['Over_Under']} {row['Prop']} {row['Prop_Type']}" 
                                            for _, row in model_null_results.iterrows()
                                           ]

                        selected_null_bet_option = st.selectbox('Select Invalid Bet', null_bet_options)

                        #EXTRACT THE ID FROM THE SELECTED OPTION
                        selected_null_bet_id = int(selected_null_bet_option.split(' - ')[0])

                        if st.button('Delete Invalid Bet'):
                                st.session_state.delete_null_bet_button_count = True

                                #DELETE THE SELECTED BET
                                delete_db_rows(engine=engine,
                                               table_name='model_tracker',
                                               row_id=selected_null_bet_id)

                                #SHOW SUCCESS
                                st.success(f'Row {selected_null_bet_option} Deleted')

                                #RESET THE SESSION STATE FOR SUBSEQUENT RERUNS
                                st.session_state.delete_null_bet_button_count = False

                else:
                        st.info('Bets Fully Updated')  
  
        ######################################################################################################
        #DELETE BETS FROM MODEL DATABASE - CAUTIONED USAGE
        ######################################################################################################  

        with st.expander('Delete Bets'):
                if not model_tracker.empty:
                        st.markdown(f'**On Bet Deletion Refresh Page**')

                        #INITIALIZE BET OPTIONS
                        bet_options = [f"{row['ID']} - {row['Bet_Date']} - {row['Player_Team']} {row['Prop_Type']}"
                                       if row['Prop_Type'] == 'Moneyline' else
                                       f"{row['ID']} - {row['Bet_Date']} - {row['Player_Team']} {row['Prop']} {row['Prop_Type']}"
                                       if row['Prop_Type'] == 'Spread' else
                                       f"{row['ID']} - {row['Bet_Date']} - {row['Player_Team']} {row['Over_Under']} {row['Prop']} {row['Prop_Type']}" 
                                       for _, row in model_tracker.iterrows()
                                       ]
                
                        selected_bet_option = st.selectbox('Select Bet', bet_options)

                        #EXTRACT THE ID FROM THE SELECTED OPTION
                        selected_bet_id = int(selected_bet_option.split(' - ')[0])
                        
                        if st.button('Delete Bet'):
                                st.session_state.delete_bet_button_count = True

                                #DELETE THE SELECTED BET
                                delete_db_rows(engine=engine,
                                               table_name='model_tracker',
                                               row_id=selected_bet_id)
        
                                #SHOW SUCCESS
                                st.success(f'Row {selected_bet_option} Deleted')
        
                                #RESET THE SESSION STATE FOR SUBSEQUENT RERUNS
                                st.session_state.delete_bet_button_count = False
                        
                else:
                        st.info('No Bets Available')

        st.divider()
  
        st.subheader('Basic Statistics')
  
        #AVERAGE STATISTICS
        with st.expander('Basic Statistics'):
                
                ######################################################################################################
                #WIN/LOSS RATIO
                ######################################################################################################

                win_count = model_tracker[model_tracker['Result'] == 'WON']['Result'].count()
                loss_count = model_tracker[model_tracker['Result'] == 'LOST']['Result'].count()
                win_loss_ratio = round((win_count / (win_count + loss_count)), 3) * 100
                win_loss_colour = 'green' if win_loss_ratio >= 50 else 'red'

                #WIN/LOSS RATIO
                st.markdown(f'**Win-Loss Ratio:** **<span style="color:{win_loss_colour};">{win_loss_ratio}</span> %**', unsafe_allow_html=True)

                #WIN/LOSS DATAFRAME
                win_loss_data = {'Win_Count': [win_count],
                                 'Loss_Count': [loss_count]
                                 }

                win_loss_df = pd.DataFrame(win_loss_data)
                
                #VISUALIZATION FIG
                win_loss_fig = pie_chart_visualization(df=win_loss_df,
                                                       win_column='Win_Count',
                                                       loss_column='Loss_Count',
                                                       chart_title='')

                st.write(win_loss_fig)

                st.divider()

                ######################################################################################################
                #NET RETURN
                ######################################################################################################

                total_wagers = model_tracker['Bet_Wager'].dropna().sum()
                total_returns = model_tracker['Bet_Return'].dropna().sum()
                net_returns = round((model_tracker['Net_Return'].dropna().sum()), 2)
                net_returns_colour = 'green' if net_returns >= 0 else 'red'

                #TOTAL RETURNS
                st.markdown(f'**Net Returns:** **<span style="color:{net_returns_colour};">{net_returns}</span>**', unsafe_allow_html=True)
                st.markdown(f'**Total Wagers:** {round(total_wagers, 2)}')
                st.markdown(f'**Total Returns:** {round(total_returns, 2)}')

                st.divider()
        
                ######################################################################################################
                #AVERAGE WAGER / AVERAGE RETURN / AVERAGE EDGE
                ######################################################################################################

                average_wager = model_tracker['Bet_Wager'].mean()
                average_return = model_tracker['Bet_Return'].mean()
                average_edge = model_tracker['Calculated_Edge'].mean()

                #AVERAGES
                st.markdown(f'**Average Wager:** {round(average_wager, 4)}')
                st.markdown(f'**Average Return:** {round(average_return, 4)}')
                st.markdown(f'**Average Edge:** {round(average_edge, 4)}')

        #ADVANCED STATISTICS - $
        with st.expander('Advanced Statistics - $'):
                
                ######################################################################################################
                #WIN $ BY PROP TYPE
                ######################################################################################################

                #PIVOT TABLE
                prop_type_sum_pt = pd.pivot_table(data=model_tracker,
                                                  index=['Prop_Type'],
                                                  values=['Bet_Wager', 'Bet_Return', 'Net_Return'],
                                                  aggfunc='sum').reset_index()

                #VISUALIZATION FIG
                prop_type_sum_fig = bar_chart_visualization(df=prop_type_sum_pt,
                                                            y_column='Prop_Type',
                                                            x_column='Net_Return',
                                                            chart_title='Net Return by Prop Type',
                                                            y_column_name='Prop Type',
                                                            x_column_name='Net Return')

                #SET INDEX OF PROP TYPE SUM PT
                prop_type_sum_pt.set_index('Prop_Type', inplace=True)
                
                st.write(prop_type_sum_fig)                
                st.dataframe(prop_type_sum_pt)

                st.divider()

                ######################################################################################################
                #CALCULATED EDGE BY PROP TYPE
                ######################################################################################################

                #PIVOT TABLE
                prop_type_avg_edge_pt = pd.pivot_table(data=model_tracker,
                                                       index=['Prop_Type'],
                                                       values=['Calculated_Edge'],
                                                       aggfunc='mean').reset_index()

                #VISUALIZATION FIG
                prop_type_avg_edge_fig = bar_chart_visualization(df=prop_type_avg_edge_pt,
                                                                 y_column='Prop_Type',
                                                                 x_column='Calculated_Edge',
                                                                 chart_title='Avg Calculated Edge by Prop Type',
                                                                 y_column_name='Prop Type',
                                                                 x_column_name='Calculated Edge')
                 
                st.write(prop_type_avg_edge_fig)               
                
                st.divider()
                
                ######################################################################################################
                #WIN $ BY OVER/UNDER
                ######################################################################################################

                #PIVOT TABLE
                over_under_sum_pt = pd.pivot_table(data=model_tracker,
                                                   index=['Over_Under'],
                                                   values=['Bet_Wager', 'Bet_Return', 'Net_Return'],
                                                   aggfunc='sum').reset_index()

                #VISUALIZATION FIG
                over_under_sum_fig = bar_chart_visualization(df=over_under_sum_pt,
                                                             x_column='Over_Under',
                                                             y_column='Net_Return',
                                                             chart_title='Net Return by Over/Under',
                                                             x_column_name='Over/Under',
                                                             y_column_name='Net Return')
                
                st.write(over_under_sum_fig)

        #ADVANCED STATISTICS - %
        with st.expander('Advanced Statistics - %'):
                
                ######################################################################################################
                #WIN % BY PROP TYPE
                ######################################################################################################

                #PIVOT TABLE - WINS
                prop_type_win_count_pt = pd.pivot_table(data=model_tracker,
                                                        index=['Prop_Type'],
                                                        values=['Result'],
                                                        aggfunc=lambda x: (x == 'WON').sum()).reset_index()
                #PIVOT TABLE - LOSSES
                prop_type_loss_count_pt = pd.pivot_table(data=model_tracker,
                                                         index=['Prop_Type'],
                                                         values=['Result'],
                                                         aggfunc=lambda x: (x == 'LOST').sum()).reset_index()

                #RENAME COLUMNS
                prop_type_win_count_pt.columns = ['Prop_Type', 'Win_Count']
                prop_type_loss_count_pt.columns = ['Prop_Type', 'Loss_Count']

                #PIVOT TABLE - MERGED
                prop_type_count_pt = pd.merge(prop_type_win_count_pt, prop_type_loss_count_pt, on='Prop_Type', how='outer')

                #VISUALIZATION FIG
                prop_type_win_loss_fig = pie_chart_visualization(df=prop_type_count_pt,
                                                                 win_column='Win_Count',
                                                                 loss_column='Loss_Count',
                                                                 chart_title='Prop Type Win/Loss Ratio')

                st.write(prop_type_win_loss_fig)                

                st.divider()
                
                ######################################################################################################
                #WIN % BY OVER/UNDER
                ######################################################################################################

                #PIVOT TABLE - WINS
                over_under_win_count_pt = pd.pivot_table(data=model_tracker,
                                                         index=['Over_Under'],
                                                         values=['Result'],
                                                         aggfunc=lambda x: (x == 'WON').sum()).reset_index()
                
                #PIVOT TABLE - LOSS
                over_under_loss_count_pt = pd.pivot_table(data=model_tracker,
                                                          index=['Over_Under'],
                                                          values=['Result'],
                                                          aggfunc=lambda x: (x == 'LOST').sum()).reset_index()

                #RENAME COLUMNS
                over_under_win_count_pt.columns = ['Over_Under', 'Win_Count']
                over_under_loss_count_pt.columns = ['Over_Under', 'Loss_Count']

                #PIVOT TABLE - MERGED
                over_under_count_pt = pd.merge(over_under_win_count_pt, over_under_loss_count_pt, on='Over_Under', how='outer')

                #VISUALIZATION FIG
                over_under_win_loss_fig = pie_chart_visualization(df=over_under_count_pt,
                                                                  win_column='Win_Count',
                                                                  loss_column='Loss_Count',
                                                                  chart_title='Over-Under Win/Loss Ratio')
                                    
                st.write(over_under_win_loss_fig)

        #TOTAL STATISTICS TABLE
        with st.expander('Total Model Tracker'):
                st.dataframe(model_tracker)
        
        st.divider()
  
        ######################################################################################################################
        #PROFIT AND LOSS GRAPHING
        ######################################################################################################################

        st.subheader('Profit & Loss Breakdown')
        
        #SUBSET OF FINAL MODEL TRACKER
        final_model_tracker = model_tracker[['Bet_Date', 'Prop_Type', 'Result', 'Net_Return']]
        final_model_tracker = final_model_tracker.dropna(subset=['Result'])
        final_model_tracker['Original_Profit_Loss'] = final_model_tracker['Net_Return']
  
        ######################################################################################################################
        #GRAPHING - PROFIT/LOSS LINE GRAPH
        ######################################################################################################################

        #TOTAL PROFIT & LOSS  GRAPH
        cumulative_profit_loss_fig = calculate_cumulative_profit_loss(filtered_model_tracker=final_model_tracker,
                                                                      new_cumulative_return=False)

        with st.expander('Total Profit & Loss'):
                st.write(cumulative_profit_loss_fig)  
  
        #DEFINE PROFIT & LOSS CATEGORIES
        prop_types = final_model_tracker['Prop_Type'].unique()
        prop_figs = {}

        for prop in prop_types:
                filtered_data = final_model_tracker[final_model_tracker['Prop_Type'] == prop]
                prop_figs[prop] = calculate_cumulative_profit_loss(filtered_model_tracker=filtered_data,
                                                                   new_cumulative_return=False)

        #DISPLAY GRAPHS
        for prop, fig in prop_figs.items():
                if fig:
                        with st.expander(f'{prop} - Profit & Loss'):
                                st.write(fig)

######################################################################################################################
######################################################################################################################
#TEAMS MODEL
######################################################################################################################
######################################################################################################################

if option == 'Teams':   
        st.subheader(option)

        with st.expander('Disclaimers'):
                st.markdown(disclaimer)
  
        ##############################################################################################################
        #INPUTS
        ##############################################################################################################

        with st.expander('Inputs'):
                #BUTTON COLUMNS
                button_col1, button_col2, button_col3, button_col4 = st.columns(4)
        
                #BUTTON #1 - API - DATA PULL BUTTON
                with button_col1:
                        st.button('Pull API', on_click=teams_api_pull_button) 
                        
                #BUTTON #2 - DATABASE - DATA PULL BUTTON
                with button_col2:
                        st.button('Pull DB', on_click=teams_db_pull_button)

                #PROGRESS COLUMNS
                progress_col = st.columns(1)

                st.divider()
                
                #INPUT - COLUMNS
                col1, col2 = st.columns(2)

                #INPUT - LEAGUE
                with col1:
                        nba_ncaab = st.session_state.league
                        st.markdown(f'**League**: \n\n{nba_ncaab}')
                        
                #INPUT - SEASON SELECTION
                with col2:
                        season = st.session_state.season
                        st.markdown(f'**Season**: \n\n{season}')
          
                ######################################################################################################
                #BUTTON #1 - SESSION STATE - DATA PULL
                ######################################################################################################
        
                if st.session_state.teams_api_pull_button_count > 0:  
                        st.session_state.teams_db_pull_button_count = 0

                        with progress_col[0]:
                                api_pull_progress_bar = st.progress(0, 'Pulling API Data')    

                        #API - DATA PULL
                        bb_results = get_teams_data(league_selection=league_selection_dict[nba_ncaab], 
                                                    bb_teams_drop_cols=bb_teams_drop_cols,
                                                    bb_col_headers=bb_col_headers,
                                                    bb_calc_cols=bb_calc_cols,
                                                    season=season)   

                        #STORING THE RESULTS IN SESSION STATE TO AVOID REPEATED API PULLS
                        st.session_state.teams_data = bb_results

                        #UPDATE PROGRESS BAR
                        api_pull_progress_bar.progress(1 / 7)
                            
                        #DATA 
                        teams_list = bb_results['teams_list']
                        teams_df = bb_results['teams_df']
                        gamelog = bb_results['gamelogs']
                        box_scores = bb_results['boxscores']
                        avg_away_def = bb_results['avg_away_def']
                        avg_home_def = bb_results['avg_home_def']
                        avg_away_off = bb_results['avg_away_off']
                        avg_home_off = bb_results['avg_home_off']
                        df_home_def = bb_results['df_home_def']
                        df_away_def = bb_results['df_away_def']
                        df_home_off = bb_results['df_home_off']
                        df_away_off = bb_results['df_away_off']
                        away_gamelogs = bb_results['away_gamelogs']
                        home_gamelogs = bb_results['home_gamelogs']

                        #APPEND ROWS FROM API PULL TO DATABASE
                        try:
                                
                                append_db_table_rows(new_df=teams_df, 
                                                     table_name=f'{league_selection_dict[nba_ncaab]}_teams_table_{season}', 
                                                     key_column_name='Team_ID',                                                     
                                                     engine=engine)

                                #UPDATE PROGRESS BAR
                                api_pull_progress_bar.progress(2 / 7)
                                
                                append_db_table_rows(new_df=gamelog, 
                                                     table_name=f'{league_selection_dict[nba_ncaab]}_gamelog_{season}', 
                                                     key_column_name='Game_ID',                                                     
                                                     engine=engine)
                          
                                #UPDATE PROGRESS BAR
                                api_pull_progress_bar.progress(3 / 7)
                          
                                append_db_table_rows(new_df=away_gamelogs, 
                                                     table_name=f'{league_selection_dict[nba_ncaab]}_away_gamelogs_{season}', 
                                                     key_column_name='Game_ID',                                                     
                                                     engine=engine)
                          
                                #UPDATE PROGRESS BAR
                                api_pull_progress_bar.progress(4 / 7)
                          
                                append_db_table_rows(new_df=home_gamelogs, 
                                                     table_name=f'{league_selection_dict[nba_ncaab]}_home_gamelogs_{season}', 
                                                     key_column_name='Game_ID',                                                     
                                                     engine=engine)
                          
                                #UPDATE PROGRESS BAR
                                api_pull_progress_bar.progress(5 / 7)
                          
                                append_db_table_rows(new_df=box_scores, 
                                                     table_name=f'{league_selection_dict[nba_ncaab]}_boxscore_{season}', 
                                                     key_column_name='Game_ID',
                                                     engine=engine)

                                #UPDATE PROGRESS BAR
                                api_pull_progress_bar.progress(6 / 7)
                                
                                #REPLACE DATABASE TABLES FROM API PULL
                                replacement_db_tables = {f'{league_selection_dict[nba_ncaab]}_avg_away_def_{season}': {'dataframe': avg_away_def, 'key_column': 'Team_ID'},
                                                         f'{league_selection_dict[nba_ncaab]}_avg_home_def_{season}': {'dataframe': avg_home_def, 'key_column': 'Team_ID'},
                                                         f'{league_selection_dict[nba_ncaab]}_avg_away_off_{season}': {'dataframe': avg_away_off, 'key_column': 'Team_ID'},
                                                         f'{league_selection_dict[nba_ncaab]}_avg_home_off_{season}': {'dataframe': avg_home_off, 'key_column': 'Team_ID'},
                                                         f'{league_selection_dict[nba_ncaab]}_df_home_def_{season}': {'dataframe': df_home_def, 'key_column': 'Game_ID'},
                                                         f'{league_selection_dict[nba_ncaab]}_df_away_def_{season}': {'dataframe': df_away_def, 'key_column': 'Game_ID'},
                                                         f'{league_selection_dict[nba_ncaab]}_df_home_off_{season}': {'dataframe': df_home_off, 'key_column': 'Game_ID'},
                                                         f'{league_selection_dict[nba_ncaab]}_df_away_off_{season}': {'dataframe': df_away_off, 'key_column': 'Game_ID'}, 
                                                        }
                                
                                replace_multiple_db_tables(table_dict=replacement_db_tables, 
                                                           engine=engine)

                                #UPDATE PROGRESS BAR
                                api_pull_progress_bar.progress(7 / 7)
                        
                        except Exception as e:
                                st.error(f'Error Updating Database: {e}')

                        #RESET SESSION STATE FOR SUBSEQUENT RUNS & DEFINE VARIABLES
                        st.session_state.teams_data = bb_results
                        st.session_state.teams_api_pull_button_count = 0

                        #RESET THE PROGRESS BAR
                        api_pull_progress_bar.empty()
                
                ######################################################################################################
                #BUTTON #2 - SESSION STATE
                ######################################################################################################                

                if st.session_state.teams_db_pull_button_count > 0:
                        st.session_state.teams_api_pull_button_count = 0

                        with progress_col[0]:
                                db_pull_progress_bar = st.progress(0, 'Pulling DB Data')   
                        
                        #TABLE PULL FUNCTION
                        table_names = [f'{league_selection_dict[nba_ncaab]}_teams_table_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_gamelog_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_boxscore_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_avg_away_def_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_avg_home_def_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_avg_away_off_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_avg_home_off_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_df_home_def_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_df_away_def_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_df_home_off_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_df_away_off_{season}',
                                        ]

                        #DATABASE - DATA PULL
                        bb_results = get_db_table(table_names=table_names,
                                                  engine=engine)

                        #UPDATE PROGRESS BAR
                        db_pull_progress_bar.progress(1 / 1)
                        
                        teams_df = bb_results[f'{league_selection_dict[nba_ncaab]}_teams_table_{season}']
                        teams_list = teams_df['Team_Name'].tolist()
                        
                        gamelog = bb_results[f'{league_selection_dict[nba_ncaab]}_gamelog_{season}']
                        box_scores = bb_results[f'{league_selection_dict[nba_ncaab]}_boxscore_{season}']
                        avg_away_def = bb_results[f'{league_selection_dict[nba_ncaab]}_avg_away_def_{season}']
                        avg_home_def = bb_results[f'{league_selection_dict[nba_ncaab]}_avg_home_def_{season}']
                        avg_away_off = bb_results[f'{league_selection_dict[nba_ncaab]}_avg_away_off_{season}']
                        avg_home_off = bb_results[f'{league_selection_dict[nba_ncaab]}_avg_home_off_{season}']
                        df_home_def = bb_results[f'{league_selection_dict[nba_ncaab]}_df_home_def_{season}']
                        df_away_def = bb_results[f'{league_selection_dict[nba_ncaab]}_df_away_def_{season}']
                        df_home_off = bb_results[f'{league_selection_dict[nba_ncaab]}_df_home_off_{season}']
                        df_away_off = bb_results[f'{league_selection_dict[nba_ncaab]}_df_away_off_{season}']

                        #RESET SESSION STATE FOR SUBSEQUENT RUNS & DEFINE VARIABLES
                        st.session_state.teams_database_data = bb_results
                        st.session_state.teams_db_pull_button_count = 0

                        #RESET THE PROGRESS BAR
                        db_pull_progress_bar.empty()
                
                ######################################################################################################
                #ACCESS SESSION STATE - TEAMS DATA    
                ######################################################################################################

                try:
                        #API PULL - TEAMS DATA
                        if 'teams_data' in st.session_state and st.session_state.teams_data is not None:
                                
                                teams_list = st.session_state.teams_data['teams_list']
                                teams_df = st.session_state.teams_data['teams_df']
                                gamelog = st.session_state.teams_data['gamelogs']
                                box_scores = st.session_state.teams_data['boxscores']
                                avg_away_def = st.session_state.teams_data['avg_away_def']
                                avg_home_def = st.session_state.teams_data['avg_home_def']
                                avg_away_off = st.session_state.teams_data['avg_away_off']
                                avg_home_off = st.session_state.teams_data['avg_home_off']
                                df_home_def = st.session_state.teams_data['df_home_def']
                                df_away_def = st.session_state.teams_data['df_away_def']
                                df_home_off = st.session_state.teams_data['df_home_off']
                                df_away_off = st.session_state.teams_data['df_away_off']
        
                        #DB PULL - TEAMS DATA
                        elif 'teams_database_data' in st.session_state and st.session_state.teams_database_data is not None:
                                teams_df = st.session_state.teams_database_data[f'{league_selection_dict[nba_ncaab]}_teams_table_{season}']
                                teams_list = teams_df['Team_Name'].tolist()
                                
                                gamelog = st.session_state.teams_database_data[f'{league_selection_dict[nba_ncaab]}_gamelog_{season}']
                                box_scores = st.session_state.teams_database_data[f'{league_selection_dict[nba_ncaab]}_boxscore_{season}']
                                avg_away_def = st.session_state.teams_database_data[f'{league_selection_dict[nba_ncaab]}_avg_away_def_{season}']
                                avg_home_def = st.session_state.teams_database_data[f'{league_selection_dict[nba_ncaab]}_avg_home_def_{season}']
                                avg_away_off = st.session_state.teams_database_data[f'{league_selection_dict[nba_ncaab]}_avg_away_off_{season}']
                                avg_home_off = st.session_state.teams_database_data[f'{league_selection_dict[nba_ncaab]}_avg_home_off_{season}']
                                df_home_def = st.session_state.teams_database_data[f'{league_selection_dict[nba_ncaab]}_df_home_def_{season}']
                                df_away_def = st.session_state.teams_database_data[f'{league_selection_dict[nba_ncaab]}_df_away_def_{season}']
                                df_home_off = st.session_state.teams_database_data[f'{league_selection_dict[nba_ncaab]}_df_home_off_{season}']
                                df_away_off = st.session_state.teams_database_data[f'{league_selection_dict[nba_ncaab]}_df_away_off_{season}']
        
                        #WARNING - PULL DATA
                        else:
                                st.warning('Pull Data')
                                st.stop()

                except KeyError:
                        st.warning('Pull Data')
                        st.stop()

                ######################################################################################################
                #BUTTON #3 - SESSION STATE & BUTTON INITIALIZATION
                ######################################################################################################

                if 'teams_data' in st.session_state and st.session_state.teams_data is not None:
                        #BUTTON #3 - DATABASE/API - UPDATE BETS FROM API PULL
                        with button_col3:
                                st.button('[+] Bets', on_click=teams_update_api_db_bets_button) 
                    
                if (st.session_state.teams_update_api_db_bets_button_count > 0 and box_scores is not None):

                        with progress_col[0]:
                                update_bets_progress_bar = st.progress(0, 'Updating Bets') 
                        
                        update_bets_results(team_api_df=box_scores, 
                                            engine=engine,
                                            progress_col=progress_col,
                                            today=today)

                        #UPDATE PROGRESS BAR
                        update_bets_progress_bar.progress(1 / 1)
                        
                        #RESET SESSION STATE FOR SUBSEQUENT RUNS
                        st.session_state.teams_update_api_db_bets_button_count = 0

                        #RESET THE PROGRESS BAR
                        update_bets_progress_bar.empty()
                
                ######################################################################################################
                #INITIATE AUTOMATED ODDS AFTER THE DB OR API DATA IS PULLED
                ###################################################################################################### 

                if ('teams_data' in st.session_state and st.session_state.teams_data is not None) or \
                   ('teams_database_data' in st.session_state and st.session_state.teams_database_data is not None):
                        with button_col4:
                                auto_odds = st.toggle('Auto Odds')
                                
                                if auto_odds:
                                        summary_toggle = st.toggle('Summary', value=True)
                    
                ######################################################################################################
                #AUTOMATED REMAINING INPUTS - CALCULATIONS
                ###################################################################################################### 

                #INITIALIZE COLUMNS
                col1, col2 = st.columns(2)
                
                if auto_odds:           
                        
                        ##############################################################################################
                        #AUTOMATED INPUTS #1
                        ##############################################################################################
                        
                        with col1:
                                #BANKROLL SIZE FOR optimal BETTING SIZE - PARTIAL KELLY CRITERION
                                bankroll = float(st.number_input("Bankroll", value=bankroll_lever))       
        
                        with col2:   
                                #NUMBER OF SIMULATIONS
                                num_simulations = int(st.number_input("Simulations", min_value=1000, max_value=1000000, value=1000000))

                        ##############################################################################################
                        #PULLING ODDS IN SESSION STATE
                        ##############################################################################################
                        
                        if (st.session_state.teams_odds_results is None or
                            st.session_state.teams_league_selection is None or
                            st.session_state.teams_league_selection != nba_ncaab):
                                
                                try:
                                        for key, api_key in odds_api_key_dict.items():
                                                
                                                #PULL TEAMS ODDS DATA
                                                teams_odds_results = get_odds(sport_key=odds_league_selection_dict[nba_ncaab],
                                                                                  regions='us',
                                                                                  odds_api_key=api_key,
                                                                                  odds_type=odds_dict['Teams'])

                                                if isinstance(teams_odds_results, dict):
                                                        break
                                
                                except Exception as e:
                                        st.error(f'Error Pulling Odds')
                                        st.stop()

                                #DEFINE SESSION STATE VARIABLES FOR SUBSEQUENT RUNS
                                st.session_state.teams_odds_results = teams_odds_results
                                st.session_state.teams_league_selection = nba_ncaab
                            
                        #PULLING THE DATA IN CACHE
                        teams_odds_df = st.session_state.teams_odds_results['odds_df']
                        teams_odds_list = st.session_state.teams_odds_results['odds_results_list']

                        #REPLACING THE NAMES IN THE TEAMS ODDS DATAFRAME
                        teams_odds_df['home_team'] = teams_odds_df['home_team'].replace(teams_names_replacement_dict)
                        teams_odds_df['away_team'] = teams_odds_df['away_team'].replace(teams_names_replacement_dict)
                  
                        #RENAME THE TEAM NAMES IN THE DICTIONARY TO MATCH THE SPORTSDATAVERSE DATA (HOME TEAM)
                        teams_odds_list = replace_list_dict_names(data_list=teams_odds_list, 
                                                                  selected_player_key='home_team', 
                                                                  replace_dict=teams_names_replacement_dict) 
                            
                        #RENAME THE TEAM NAMES IN THE DICTIONARY TO MATCH THE SPORTSDATAVERSE DATA (AWAY TEAM)
                        teams_odds_list = replace_list_dict_names(data_list=teams_odds_list, 
                                                                  selected_player_key='away_team', 
                                                                  replace_dict=teams_names_replacement_dict) 
                 
                        ##############################################################################################
                        #AUTOMATED INPUTS #2
                        ##############################################################################################
                        
                        #CHECK IF THERE ARE EVEN ODDS AVAILABLE
                        if not teams_odds_df.empty: 
                                pass
                        
                        #IF THERE IS AN EMPTY DATAFRAME
                        else:
                                st.warning('No Odds Available')
                                st.stop()   
                        
                        #BOOKMAKER SELECTION
                        bookmaker_list = teams_odds_df['bookmaker'].drop_duplicates().tolist()
                        selected_bookmaker = st.selectbox('Select Bookmaker', options=bookmaker_list, on_change=reset_teams_page_number)

                        #SELECTION OF ODDS
                        bookmaker_odds_list = [odds for odds in teams_odds_list if odds['bookmaker'] == selected_bookmaker]
                                                            
                        ##############################################################################################
                        #CALCULATE START & END INDICES FOR CURRENT PAGE & ROWS TO DISPLAY PER PAGE
                        ##############################################################################################

                        if summary_toggle:
                                teams_calculation_odds_list = bookmaker_odds_list
                                
                        else:
                                #NUMBER OF ROWS TO DISPLAY PER PAGE
                                rows_per_page = 10
        
                                #INITIALIZE THE PAGE NUMBER FOR SESSION STATES
                                start_index = (st.session_state.teams_page_number - 1) * rows_per_page
                                end_index = start_index + rows_per_page
        
                                #CHECK FOR END_INDEX AND START_INDEX AND BOOKMAKER_ODDS_LIST
                                if end_index > len(bookmaker_odds_list):
                                        end_index = len(bookmaker_odds_list)
        
                                if start_index < 0:
                                        start_index = 0
        
                                #ENSURE INDICES ARE WITHIN THE BOUNDS OF THE DATAFRAME & THE LIST
                                teams_calculation_odds_list = bookmaker_odds_list[start_index:end_index]
                 
                ######################################################################################################
                #MANUAL REMAINING INPUTS - CALCULATIONS
                ###################################################################################################### 

                else:
                        #INITIALIZE AN EMPTY LIST AND DICTIONARY OF PLAYER PROPS TO WORK FROM
                        teams_calculation_odds_list = []
                
                        ##############################################################################################
                        #REMAINING INPUTS - CALCULATIONS
                        ##############################################################################################
                        
                        with col1:
                                #INPUT - ODDS SELECTION
                                odds = st.selectbox("Odds Type", ['American', 'Decimal'])  
                                
                                #INPUT - HOME TEAM
                                home_team = st.selectbox('Home Team', teams_list)
        
                        with col2:
                                #INPUT - NUMBER OF SIMULATIONS
                                num_simulations = int(st.number_input("Simulations", min_value=1000, max_value=1000000, value=1000000))
                                
                                #INPUT - AWAY TEAM
                                away_team = st.selectbox('Away Team', teams_list, index=1)
        
                        #INPUT - FAVORITE OR AWAY TEAM
                        with col1:
                                fav_team = st.selectbox('Favorite Team (-)', [home_team, away_team])           
                                
                        with col2:
                                ud_team = st.selectbox('Underdog Team (+)', [away_team, home_team])
                        
                        #INPUT - ODDS - AMERICAN
                        if odds == "American":
                                with col1:
                                        home_money_line = int(st.number_input(f"Home - {home_team} Odds", value=100))
                                        fav_cover_spread_line = int(st.number_input(f"Favourite to Cover Spread Odds", value=-100))
                                        
                                with col2:
                                        away_money_line = int(st.number_input(f"Away - {away_team} Odds", value=-200))
                                        ud_cover_spread_line = int(st.number_input(f"Underdog to Cover Spread Odds", value=-200))
        
                        #INPUT - ODDS - DECIMAL
                        elif odds == "Decimal":
                                with col1:
                                        home_money_line = float(st.number_input(f"Home - {home_team} Odds", value=1.1))
                                        fav_cover_spread_line = float(st.number_input(f"Favourite to Cover Spread Odds", value=1.2))
                                        
                                with col2:
                                        away_money_line = float(st.number_input(f"Away - {away_team} Odds:", value=2.1))
                                        ud_cover_spread_line = float(st.number_input(f"Underdog to Cover Spread Odds", value=2.2))
        
                        with col1:     
                                #INPUT - SPREAD SELECTION
                                spread_selection = float(st.number_input("Points Spread", value=1.5))  
                                
                        with col2:
                                #INPUT - BANKROLL SIZE FOR OPTIMAL BETTING SIZE - PARTIAL KELLY CRITERION
                                bankroll = float(st.number_input("Bankroll", value=bankroll_lever))              
                        
                        ######################################################################################################
                        #ODDS CONVERSION
                        ######################################################################################################
        
                        #AMERICAN ODDS
                        if odds == "American":
                                #HOME MONEY LINE
                                if home_money_line > 0:
                                        home_ml_decimal_odds = (home_money_line/100)+1
                                elif home_money_line < 0:
                                        home_ml_decimal_odds = (100/abs(home_money_line))+1
                                else:
                                        st.error('Odds Invalid')
        
                                #AWAY MONEY LINE
                                if away_money_line > 0:
                                        away_ml_decimal_odds = (away_money_line/100)+1
                                elif away_money_line < 0:
                                        away_ml_decimal_odds = (100/abs(away_money_line))+1
                                else:
                                        st.error('Odds Invalid')
        
                                #HOME SPREAD LINE
                                if fav_cover_spread_line > 0:
                                        fav_cover_spread_decimal_odds = (fav_cover_spread_line/100)+1
                                elif fav_cover_spread_line < 0:
                                        fav_cover_spread_decimal_odds = (100/abs(fav_cover_spread_line))+1
                                else:
                                        st.error('Odds Invalid')
        
                                #AWAY SPREAD LINE
                                if ud_cover_spread_line > 0:
                                        ud_cover_spread_decimal_odds = (ud_cover_spread_line/100)+1
                                elif ud_cover_spread_line < 0:
                                        ud_cover_spread_decimal_odds = (100/abs(ud_cover_spread_line))+1
                                else:
                                        st.error('Odds Invalid')
        
                        #DECIMAL ODDS
                        elif odds == "Decimal":
                                home_ml_decimal_odds = home_money_line
                                away_ml_decimal_odds = away_money_line
                                fav_cover_spread_decimal_odds = fav_cover_spread_line
                                ud_cover_spread_decimal_odds = ud_cover_spread_line    

                        #ZIP THE FUNCTIONS INTO A DICTIONARY
                        teams_calculation_odds_dict = {'odds_selection': odds,
                                                       'home_team': home_team,
                                                       'away_team': away_team,
                                                       'fav_team': fav_team,
                                                       'ud_team': ud_team,
                                                       'home_ml_decimal_odds': home_ml_decimal_odds,
                                                       'away_ml_decimal_odds': away_ml_decimal_odds,
                                                       'fav_cover_spread_decimal_odds': fav_cover_spread_decimal_odds,
                                                       'ud_cover_spread_decimal_odds': ud_cover_spread_decimal_odds,
                                                       'spread_selection': spread_selection,
                                                       'num_simulations': num_simulations,      
                                                       'bankroll': bankroll
                                                        }

                        #APPEND THE DICTIONARY TO THE LIST 
                        teams_calculation_odds_list.append(teams_calculation_odds_dict)

        ######################################################################################################
        #ITERATION OVER THE TEAMS_PROP_CALCULATION_ODDS_LIST TO EXTRACT ODDS & CALCULATE
        ###################################################################################################### 

        #IF THE TEAMS RESULTS/AUTO ODDS/BOOKMAKER FROM THE CURRENT SESSION STATE ACTIVE, THEN RETURN RESULTS
        if (auto_odds and
            st.session_state.teams_bet_results is not None and
            st.session_state.teams_bet_results and
            st.session_state.teams_bankroll == bankroll and
            st.session_state.teams_summary_toggle == summary_toggle and
            st.session_state.simulations == num_simulations and
            st.session_state.bookmaker == selected_bookmaker):

                teams_calculation_results = st.session_state.teams_bet_results
                error_logs = st.session_state.teams_error_logs

        #ELSE RERUN THE CODE
        else:
                
                with progress_col[0]:
                        teams_progress_bar = st.progress(0, text='Calculating EV')
                        teams_progress_placeholder = st.empty()      
                        
                #INITIALIZE AN EMPTY LIST TO STORE THE EXPECTED VALUES
                teams_calculation_results = []
                error_logs = []

                #ITERATE OVER THE TEAMS_CALCULATION_ODDS_LIST TO PERFORM CALCULATIONS
                for idx, teams_dict in enumerate(teams_calculation_odds_list):
        
                        ######################################################################################################
                        #INITIATE TRY/EXCEPT STATEMENT TO HANDLE INCORRECTLY NAMED TEAMS
                        ###################################################################################################### 
        
                        try:
                            
                                home_team = teams_dict['home_team']
                                away_team = teams_dict['away_team']
                                home_ml_decimal_odds = teams_dict['home_ml_decimal_odds']
                                away_ml_decimal_odds = teams_dict['away_ml_decimal_odds']
                                
                                if auto_odds:
                                        odds = 'Decimal'    
                                        game_date = teams_dict['game_date']
                                        bookmaker = teams_dict['bookmaker']
                
                                        #FAVORITE & UNDERDOG TEAM
                                        if teams_dict['home_spread'] is not None and teams_dict['home_spread'] < 0:
                                                fav_team = teams_dict['home_team']
                                                fav_cover_spread_decimal_odds = teams_dict['home_spread_price']
                                                
                                                ud_team = teams_dict['away_team']
                                                ud_cover_spread_decimal_odds = teams_dict['away_spread_price']  
                                                
                                        elif teams_dict['away_spread'] is not None and teams_dict['away_spread'] < 0:
                                                fav_team = teams_dict['away_team']
                                                fav_cover_spread_decimal_odds = teams_dict['away_spread_price']
                                                
                                                ud_team = teams_dict['home_team']
                                                ud_cover_spread_decimal_odds = teams_dict['home_spread_price'] 
                
                                        else:
                                                fav_team = None
                                                fav_cover_spread_decimal_odds = None
                
                                                ud_team = None
                                                ud_cover_spread_decimal_odds = None
                
                                        try:
                                                #SPREAD SELECTION
                                                spread_selection = abs(teams_dict['home_spread'])
                                                
                                        except TypeError:
                                                spread_selection = None
                                    
                                else:                      
                                        odds = teams_dict['odds_selection']
                                        game_date = today 
                                        num_simulations = teams_dict['num_simulations']
                                        bankroll = teams_dict['bankroll']
                                        fav_team = teams_dict['fav_team']
                                        ud_team = teams_dict['ud_team']
                                        spread_selection = teams_dict['spread_selection']
                                        fav_cover_spread_decimal_odds = teams_dict['fav_cover_spread_decimal_odds']
                                        ud_cover_spread_decimal_odds = teams_dict['ud_cover_spread_decimal_odds']
                                    
                                ######################################################################################################
                                #BOX SCORES CALCULATION
                                ######################################################################################################
                                
                                #RUNNING THE SCORES SIMULATION FUNCTION AND 
                                scores_simulation_dict = scores_simulation(#AVERAGES
                                                                           avg_away_def=avg_away_def,
                                                                           avg_home_def=avg_home_def,
                                                                           avg_away_off=avg_away_off,
                                                                           avg_home_off=avg_home_off,
                                                        
                                                                           #GAMELOGS
                                                                           df_home_def=df_home_def,
                                                                           df_away_def=df_away_def,
                                                                           df_home_off=df_home_off,
                                                                           df_away_off=df_away_off,
                                                        
                                                                           #INPUTS
                                                                           num_simulations=num_simulations,
                                                                           home_team=home_team,
                                                                           away_team=away_team,
                                                        
                                                                           #LEVERS
                                                                           adj_ob_tips=adj_ob_tips,
                                                                           adj_ft_poss=adj_ft_poss,
                                                                           )
                                
                                #DEFINING VARIABLES FROM FUNCTION FOR REMAINING CALCULATION
                                home_team_off_gamelog_adj = scores_simulation_dict['home_team_off_gamelog_adj']
                                away_team_off_gamelog_adj = scores_simulation_dict['away_team_off_gamelog_adj']
                                home_team_def_gamelog_adj = scores_simulation_dict['home_team_def_gamelog_adj']
                                away_team_def_gamelog_adj = scores_simulation_dict['away_team_def_gamelog_adj']
                        
                                offensive_efficiency = scores_simulation_dict['offensive_efficiency']
                                defensive_efficiency = scores_simulation_dict['defensive_efficiency']
                        
                                home_total_pts_array = scores_simulation_dict['home_total_pts_array']
                                away_total_pts_array = scores_simulation_dict['away_total_pts_array']
                        
                                simulation_df = scores_simulation_dict['simulation_df']
                                spread = scores_simulation_dict['spread']
                        
                                home_wins_count = scores_simulation_dict['home_wins_count']
                                away_wins_count = scores_simulation_dict['away_wins_count']
                        
                                average_spread = scores_simulation_dict['average_spread']
                                average_home_pts = scores_simulation_dict['average_home_pts']
                                average_away_pts = scores_simulation_dict['average_away_pts']
                        
                                average_home_diametric_off_efficiency = scores_simulation_dict['average_home_diametric_off_efficiency']
                                average_away_diametric_off_efficiency = scores_simulation_dict['average_away_diametric_off_efficiency']
                                
                                ######################################################################################################
                                #HOME & AWAY WIN % / SPREAD COVERAGE - CALCULATION
                                ###################################################################################################### 
                                
                                #MONEYLINE WIN PERCENTAGE
                                home_win_per = home_wins_count / num_simulations
                                away_win_per = away_wins_count / num_simulations
                
                                #SPREADS - TRY/EXCEPT STATEMENT
                                try:
                                        #SPREAD COVERAGE COUNT
                                        fav_cover_spread_count = np.sum(spread > spread_selection)
                                        ud_cover_spread_count = np.sum(spread < spread_selection)
                                
                                        #SPREAD COVERAGE PERCENTAGE                
                                        fav_cover_spread_per = fav_cover_spread_count / num_simulations
                                        ud_cover_spread_per = ud_cover_spread_count / num_simulations
                
                                except (TypeError, ZeroDivisionError):
                                        fav_cover_spread_count = None
                                        ud_cover_spread_count = None
                
                                        fav_cover_spread_per = None
                                        ud_cover_spread_per = None
                                
                                ######################################################################################################
                                #EXPECTED VALUE (EV) / KELLY CRITERION - CALCULATION
                                ######################################################################################################  
        
                                #EXPECTED VALUE OF BETS - CONVERTING ODDS
                                #MONEYLINES - TRY/EXCEPT FOR TYPE ERRORS WHERE VALUE IS NULL WHEN RETURNED
                                try:
                                        #KELLY CRITERION
                                        home_team_kelly = ((home_ml_decimal_odds - 1) * home_win_per - (1 - home_win_per)) / (home_ml_decimal_odds - 1)
                                        away_team_kelly = ((away_ml_decimal_odds - 1) * away_win_per - (1 - away_win_per)) / (away_ml_decimal_odds - 1)
        
                                        #EXPECTED VALUE MONEYLINE
                                        home_expected_value = (home_win_per * home_ml_decimal_odds) - (away_win_per)
                                        away_expected_value = (away_win_per * away_ml_decimal_odds) - (home_win_per)
        
                                        #OPTIMAL BETTING SIZES
                                        if home_team_kelly > 0 and home_expected_value > 0:
                                                optimal_home_kelly = partial_kelly_factor * home_team_kelly * bankroll
                                        else:
                                                optimal_home_kelly = 0
        
                                        if away_team_kelly > 0 and away_expected_value > 0:
                                                optimal_away_kelly = partial_kelly_factor * away_team_kelly * bankroll
        
                                        else:
                                                optimal_away_kelly = 0
                          
                                except (TypeError, ZeroDivisionError):
                                        home_expected_value = None
                                        away_expected_value = None
                                        home_team_kelly = None
                                        away_team_kelly = None
                                        optimal_home_kelly = None
                                        optimal_away_kelly = None
                
                                #SPREADS - TRY/EXCEPT FOR TYPE ERRORS WHERE VALUE IS NULL WHEN RETURNED                
                                try:
                                        #KELLY CRITERION
                                        fav_cover_spread_kelly = ((fav_cover_spread_decimal_odds - 1) * fav_cover_spread_per - (1 - fav_cover_spread_per)) / (fav_cover_spread_decimal_odds - 1)
                                        ud_cover_spread_kelly = ((ud_cover_spread_decimal_odds - 1) * ud_cover_spread_per - (1 - ud_cover_spread_per)) / (ud_cover_spread_decimal_odds - 1)
        
                                        #EXPECTED VALUE SPREAD - TRY/EXCEPT FOR TYPE ERRORS WHERE VALUE IS NULL WHEN RETURNED
                                        fav_cover_spread_expected_value = (fav_cover_spread_per * fav_cover_spread_decimal_odds) - (ud_cover_spread_per)
                                        ud_cover_spread_expected_value = (ud_cover_spread_per * ud_cover_spread_decimal_odds) - (fav_cover_spread_per)
        
                                        #OPTIMAL BETTING SIZES
                                        if fav_cover_spread_kelly > 0 and fav_cover_spread_expected_value > 0:
                                                optimal_fav_cov_kelly = partial_kelly_factor * fav_cover_spread_kelly * bankroll
                                        else:
                                                optimal_fav_cov_kelly = 0
        
                                        if ud_cover_spread_kelly > 0 and ud_cover_spread_expected_value > 0:
                                                optimal_ud_cov_kelly = partial_kelly_factor * ud_cover_spread_kelly * bankroll
                                        else:
                                                optimal_ud_cov_kelly = 0
                                
                                except (TypeError, ZeroDivisionError):
                                        fav_cover_spread_expected_value = None
                                        ud_cover_spread_expected_value = None                        
                                        fav_cover_spread_kelly = None
                                        ud_cover_spread_kelly = None
                                        optimal_fav_cov_kelly = None
                                        optimal_ud_cov_kelly = None
                                
                                ######################################################################################################
                                #RESULTS DICTIONARY - CONSOLIDATION
                                ###################################################################################################### 
                                
                                if auto_odds:
                                        teams_results_dict = {                                   
                                                               #SELECTED GAME BOOKMAKER
                                                               'game_date': game_date,
                                                               'bookmaker': bookmaker,
                
                                                               #HOME / AWAY / FAVOURITE / UNDERDOG TEAM
                                                               'home_team': home_team,
                                                               'away_team': away_team,
                                                               'fav_team': fav_team,
                                                               'ud_team': ud_team,
                
                                                               #MONEYLINE & SPREAD ODDS
                                                               'spread': spread_selection,
                                                               'home_ml_decimal_odds': home_ml_decimal_odds,
                                                               'away_ml_decimal_odds': away_ml_decimal_odds,
                                                               'fav_cover_spread_decimal_odds': fav_cover_spread_decimal_odds,
                                                               'ud_cover_spread_decimal_odds': ud_cover_spread_decimal_odds,
                                                
                                                               #EXPECTED VALUE RESULTS
                                                               'home_expected_value': home_expected_value,
                                                               'away_expected_value': away_expected_value,
                                                               'fav_cover_spread_expected_value': fav_cover_spread_expected_value,
                                                               'ud_cover_spread_expected_value': ud_cover_spread_expected_value,
                
                                                               #AVERAGES
                                                               'average_spread': average_spread,
                                                               'average_home_pts': average_home_pts,
                                                               'average_away_pts': average_away_pts,                                             
                        
                                                               #KELLY CRITERION RESULTS
                                                               'optimal_home_kelly': optimal_home_kelly,
                                                               'optimal_away_kelly': optimal_away_kelly,
                                                               'optimal_fav_cov_kelly': optimal_fav_cov_kelly,
                                                               'optimal_ud_cov_kelly': optimal_ud_cov_kelly,                                                                 
                                                                }
                                        
                                        #APPEND THE DICTIONARY TO THE LIST            
                                        teams_calculation_results.append(teams_results_dict)    
                                
                        except (TypeError, IndexError) as e:
                                if isinstance(e, IndexError):
                                        error_logs.append(f'Name Error for {away_team} @ {home_team} per Odds API - Update')
                                        continue
                                
                                elif isinstance(e, TypeError):
                                        error_logs.append(f'N/A Error for {away_team} @ {home_team}')
                                        continue
                                  
                        #SHOW PROGRESS COMPLETED
                        teams_progress_bar.progress((idx + 1) / len(teams_calculation_odds_list))  
                        teams_progress_placeholder.write(f'{idx + 1} of {len(teams_calculation_odds_list)}')
        
                #RESET THE PROGRESS BAR WHEN COMPLETED
                teams_progress_bar.empty()
                teams_progress_placeholder.empty()

                #SET THE SESSION STATE FOR SUBSEQUENT RERUNS
                st.session_state.teams_bet_results = teams_calculation_results
                st.session_state.teams_error_logs = error_logs
                st.session_state.teams_bankroll = bankroll
                st.session_state.simulations = num_simulations

                if auto_odds:
                        st.session_state.bookmaker = selected_bookmaker
                        st.session_state.teams_summary_toggle = summary_toggle  
                  
        ######################################################################################################  
        #RESULTS - AUTOMATED ODDS
        ######################################################################################################  

        if auto_odds:
                #DISPLAY THE ERROR LOGS
                if error_logs:
                        with st.expander('Error Logs'):
                                #LISTING OUT THE ODDS TEAM NAMES FOR EASY FIX AND CORRECTION
                                st.markdown(f'**Home Team Names from Database**')
                                teams_names_df = pd.DataFrame(teams_df['Team_Name'].unique(), columns=["Team_Name"])
                                st.dataframe(teams_names_df)

                                st.divider()
                          
                                for error in error_logs:
                                        st.warning(error)
                
                #RESULTS
                with st.expander('Results'):
                        st.markdown(f'**{selected_bookmaker} Odds**')
                        
                        ######################################################################################
                        #PAGINTATION ADJUSTMENTS
                        ######################################################################################

                        if summary_toggle:
                                pass

                        else:
                                #DEFINE COLUMNS
                                page_col1, page_col2, page_col3 = st.columns([1, 1, 3])
        
                                #PREVIOUS PAGE BUTTON
                                if st.session_state.teams_page_number > 1:
                                        page_col1.button('Previous', key='previous_button', 
                                                         on_click=lambda: st.session_state.update({'teams_page_number': st.session_state.teams_page_number - 1}))
                                else:
                                        page_col1.button('Previous', disabled=True, key='previous_button_disabled')
        
                                #NEXT PAGE BUTTON
                                if end_index < len(bookmaker_odds_list):
                                        page_col2.button('Next', key='next_button',
                                                         on_click=lambda: st.session_state.update({'teams_page_number': st.session_state.teams_page_number + 1}))
                                else:
                                        page_col2.button('Next', disabled=True, key='next_button_disabled')                                
        
                                st.divider()                       
                        
                        for idx, teams_data in enumerate(teams_calculation_results):
                                with st.container():
                                        
                                        #DEFINE COLUMNS
                                        calculated_data_col, calculated_button_col = st.columns([3, 1])

                                        ######################################################################
                                        #EXTRACTING VARIABLES FROM RESULTS
                                        ######################################################################
                                            
                                        #SELECTED BASIC VARIABLES
                                        home_team = teams_data['home_team']
                                        away_team = teams_data['away_team']
                                        fav_team = teams_data['fav_team']
                                        ud_team = teams_data['ud_team']
                                        game_date_unadj = teams_data['game_date']

                                        #GENERATING A UNIQUE KEY FOR SESSION TEAMS
                                        button_key_home = f'home_button_{home_team}_{idx}'
                                        button_key_away = f'away_button_{away_team}_{idx}'
                                        button_key_fav = f'fav_button_{fav_team}_{idx}'
                                        button_key_ud = f'ud_button_{ud_team}_{idx}'
                                        
                                        #EXPECTED VALUE RESULTS
                                        spread_selection = teams_data['spread']
                                        home_expected_value = teams_data['home_expected_value']
                                        away_expected_value = teams_data['away_expected_value']
                                        fav_cover_spread_expected_value = teams_data['fav_cover_spread_expected_value']
                                        ud_cover_spread_expected_value = teams_data['ud_cover_spread_expected_value']

                                        #ODDS
                                        home_ml_decimal_odds = teams_data['home_ml_decimal_odds']
                                        away_ml_decimal_odds = teams_data['away_ml_decimal_odds']
                                        fav_cover_spread_decimal_odds = teams_data['fav_cover_spread_decimal_odds']
                                        ud_cover_spread_decimal_odds = teams_data['ud_cover_spread_decimal_odds']

                                        #AVERAGES - PTS & SPREADS
                                        average_spread = teams_data['average_spread']
                                        average_home_pts = teams_data['average_home_pts']
                                        average_away_pts = teams_data['average_away_pts']                                       
                                        
                                        #KELLY CRITERION RESULTS
                                        optimal_home_kelly = teams_data['optimal_home_kelly']
                                        optimal_away_kelly = teams_data['optimal_away_kelly']
                                        optimal_fav_cov_kelly = teams_data['optimal_fav_cov_kelly']
                                        optimal_ud_cov_kelly = teams_data['optimal_ud_cov_kelly']

                                        #ADJUSTING GAME_DATE FORMAT TO FIT DATABASE FORMAT & IN EST
                                        game_date_utc = datetime.strptime(game_date_unadj, '%Y-%m-%dT%H:%M:%SZ')
                                        game_date_utc_time = pytz.utc.localize(game_date_utc)
                                        game_date_est = game_date_utc_time.astimezone(est)
                                        game_date = game_date_est.strftime('%Y-%m-%d')
                                        
                                        #EV & KELLY CRITERION CONDITIONAL FORMATTING
                                        home_colour = ("green" if home_expected_value is not None 
                                                               and home_expected_value > 0 
                                                               and optimal_home_kelly is not None
                                                               and optimal_home_kelly > 0
                                                        else "red")
                                        
                                        away_colour = ("green" if away_expected_value is not None 
                                                               and away_expected_value > 0
                                                               and optimal_away_kelly is not None
                                                               and optimal_away_kelly > 0
                                                        else "red")
                                        
                                        fav_cover_spread_colour = ("green" if fav_cover_spread_expected_value is not None 
                                                                           and fav_cover_spread_expected_value > 0 
                                                                           and optimal_fav_cov_kelly is not None
                                                                           and optimal_fav_cov_kelly > 0
                                                                    else "red")
                                        
                                        ud_cover_spread_colour = ("green" if ud_cover_spread_expected_value is not None 
                                                                          and ud_cover_spread_expected_value > 0
                                                                          and optimal_ud_cov_kelly is not None
                                                                          and optimal_ud_cov_kelly > 0
                                                                   else "red") 

                                        ######################################################################
                                        #DATA COLUMN - DISPLAY PLAYER DATA
                                        ######################################################################
                                        
                                        with calculated_data_col:
                                                st.markdown(f'**{away_team} @ {home_team} | {game_date}**')

                                                #MONEYLINES - TRY/EXCEPT MARKDOWNS
                                                try:
                                                        st.markdown(f'**{home_team} ML EV (Odds - {home_ml_decimal_odds}):** **<span style="color:{home_colour};">{round(home_expected_value, 4)}</span>**', 
                                                                                unsafe_allow_html=True)
                                                        st.markdown(f'**{away_team} ML EV (Odds - {away_ml_decimal_odds}):** **<span style="color:{away_colour};">{round(away_expected_value, 4)}</span>**', 
                                                                                unsafe_allow_html=True)   

                                                        st.markdown(f'**{home_team} ML Bet Size**: ${round(optimal_home_kelly, 2)}')
                                                        st.markdown(f'**{away_team} ML Bet Size**: ${round(optimal_away_kelly, 2)}')  
                                                
                                                except (TypeError, ZeroDivisionError):
                                                        st.markdown(f'**{home_team} ML EV:** {None}')     
                                                        st.markdown(f'**{away_team} ML EV:** {None}')
   

                                                #SPREADS - TRY/EXCEPT MARKDOWNS
                                                try:
                                                        st.markdown(f'**{fav_team} +{spread_selection} EV (Odds - {fav_cover_spread_decimal_odds}):** **<span style="color:{fav_cover_spread_colour};">{round(fav_cover_spread_expected_value, 4)}</span>**', 
                                                                                unsafe_allow_html=True)              
                                                        st.markdown(f'**{ud_team} -{spread_selection} EV (Odds - {ud_cover_spread_decimal_odds}):** **<span style="color:{ud_cover_spread_colour};">{round(ud_cover_spread_expected_value, 4)}</span>**', 
                                                                                unsafe_allow_html=True)   

                                                        st.markdown(f'**{fav_team} Spread Bet Size**: ${round(optimal_fav_cov_kelly, 2)}')
                                                        st.markdown(f'**{ud_team} Spread Bet Size**: ${round(optimal_ud_cov_kelly, 2)}') 
                                                
                                                except (TypeError, ZeroDivisionError):
                                                        st.markdown(f'**{fav_team} Spread EV:** {None}')
                                                        st.markdown(f'**{ud_team} Spread EV:** {None}')                                                         
                                        
                                        ######################################################################
                                        #BUTTON COLUMN - APPEND DATA
                                        ######################################################################
                                        
                                        with calculated_button_col:

                                                ##############################################################################
                                                #HANDLE BUTTON PRESS - HOME TEAM
                                                ##############################################################################
                                                
                                                #INITIALIZE HOME BUTTON
                                                if st.button(f'{home_team} ML', key=button_key_home):
                                                        st.session_state['teams_button_press_states'][button_key_home] = True
                                                        
                                                        if ((home_expected_value is not None and home_expected_value < 0) or
                                                            (optimal_home_kelly is not None and optimal_home_kelly < 0)):
                                                                st.warning(f'{home_team} ML EV and/or Kelly < 0 - Bet Not Added')

                                                        elif home_expected_value is None:
                                                                st.warning(f'{home_team} ML Unavailable - Bet Not Added')
                
                                                        else:
                                                                id = get_max_id(table_name='model_tracker', id_column='ID', engine=engine) + 1
                                                                bet_date = game_date
                                                                prop_category = 'Moneyline'
                                                                player_team = home_team
                                                                prop_type = 'Moneyline'
                                                                prop = 1
                                                                over_under = away_team
                                                                bet_wager = optimal_home_kelly
                                                                bet_return = None
                                                                result = None
                                                                odds_type = 'Decimal'
                                                                odds = home_ml_decimal_odds
                                                                calculated_edge = home_expected_value
                                                
                                                                bet_data = {'ID': [id],
                                                                            'Bet_Date': [bet_date],
                                                                            'Prop_Category': [prop_category],
                                                                            'Player_Team': [player_team],
                                                                            'Prop_Type': [prop_type],
                                                                            'Prop': [prop],
                                                                            'Over_Under': [over_under],
                                                                            'Bet_Wager': [bet_wager],
                                                                            'Bet_Return': [bet_return],
                                                                            'Result': [result],
                                                                            'Odds_Type': [odds_type],
                                                                            'Odds': [odds],
                                                                            'Calculated_Edge': [calculated_edge],
                                                                            'League': [nba_ncaab]                                                                                
                                                                            }
                                                
                                                                bet_df = pd.DataFrame(bet_data)   
                                                                
                                                                append_db_table_rows(new_df=bet_df,
                                                                                     table_name='model_tracker',
                                                                                     key_column_name='ID',
                                                                                     engine=engine)
                        
                                                                st.success(f'Added {home_team} ML Bet')
                
                                                        #RESET SESSION STATE FOR SUBSEQUENT RUNS
                                                        st.session_state['teams_button_press_states'][button_key_home] = False

                                                ##############################################################################
                                                #HANDLE BUTTON PRESS - AWAY TEAM
                                                ##############################################################################
                                                
                                                #INITIALIZE AWAY BUTTON
                                                if st.button(f'{away_team} ML', key=button_key_away):
                                                        st.session_state['teams_button_press_states'][button_key_away] = True
                
                                                        if ((away_expected_value is not None and away_expected_value < 0) or
                                                            (optimal_away_kelly is not None and optimal_away_kelly < 0)):
                                                                st.warning(f'{away_team} ML EV and/or Kelly < 0 - Bet Not Added')
                                                                
                                                        elif away_expected_value is None:
                                                                st.warning(f'{away_team} ML Unavailable - Bet Not Added')                
                                                        else:
                                                                id = get_max_id(table_name='model_tracker', id_column='ID', engine=engine) + 1
                                                                bet_date = game_date
                                                                prop_category = 'Moneyline'
                                                                player_team = away_team
                                                                prop_type = 'Moneyline'
                                                                prop = 1
                                                                over_under = home_team
                                                                bet_wager = optimal_away_kelly
                                                                bet_return = None
                                                                result = None
                                                                odds_type = 'Decimal'
                                                                odds = away_ml_decimal_odds
                                                                calculated_edge = away_expected_value
                                                
                                                                bet_data = {'ID': [id],
                                                                            'Bet_Date': [bet_date],
                                                                            'Prop_Category': [prop_category],
                                                                            'Player_Team': [player_team],
                                                                            'Prop_Type': [prop_type],
                                                                            'Prop': [prop],
                                                                            'Over_Under': [over_under],
                                                                            'Bet_Wager': [bet_wager],
                                                                            'Bet_Return': [bet_return],
                                                                            'Result': [result],
                                                                            'Odds_Type': [odds_type],
                                                                            'Odds': [odds],
                                                                            'Calculated_Edge': [calculated_edge],
                                                                            'League': [nba_ncaab]                                                                                
                                                                            }
                                                
                                                                bet_df = pd.DataFrame(bet_data)
                                
                                                                append_db_table_rows(new_df=bet_df,
                                                                                     table_name='model_tracker',
                                                                                     key_column_name='ID',
                                                                                     engine=engine)
                        
                                                                st.success(f'Added {away_team} ML Bet') 
                
                                                        #RESET SESSION STATE FOR SUBSEQUENT RUNS
                                                        st.session_state['teams_button_press_states'][button_key_away] = False

                                                ##############################################################################
                                                #HANDLE BUTTON PRESS - FAVORITE COVER
                                                ##############################################################################
                                                
                                                #INITIALIZE AWAY BUTTON
                                                if st.button(f'{fav_team} Spread', key=button_key_fav):
                                                        st.session_state['teams_button_press_states'][button_key_fav] = True
                
                                                        if ((fav_cover_spread_expected_value is not None and fav_cover_spread_expected_value < 0) or
                                                            (optimal_fav_cov_kelly is not None and optimal_fav_cov_kelly < 0)):
                                                                st.warning(f'{fav_team} Spread EV and/or Kelly < 0 - Bet Not Added')

                                                        elif fav_cover_spread_expected_value is None:
                                                                st.warning(f'{fav_team} Spread Unavailable - Bet Not Added')
            
                                                        else:
                                                                id = get_max_id(table_name='model_tracker', id_column='ID', engine=engine) + 1
                                                                bet_date = game_date
                                                                prop_category = 'Spread'
                                                                player_team = fav_team
                                                                prop_type = 'Spread'
                                                                prop = spread_selection
                                                                over_under = 'Favorite'
                                                                bet_wager = optimal_fav_cov_kelly
                                                                bet_return = None
                                                                result = None
                                                                odds_type = 'Decimal'
                                                                odds = fav_cover_spread_decimal_odds
                                                                calculated_edge = fav_cover_spread_expected_value
                                                
                                                                bet_data = {'ID': [id],
                                                                            'Bet_Date': [bet_date],
                                                                            'Prop_Category': [prop_category],
                                                                            'Player_Team': [player_team],
                                                                            'Prop_Type': [prop_type],
                                                                            'Prop': [prop],
                                                                            'Over_Under': [over_under],
                                                                            'Bet_Wager': [bet_wager],
                                                                            'Bet_Return': [bet_return],
                                                                            'Result': [result],
                                                                            'Odds_Type': [odds_type],
                                                                            'Odds': [odds],
                                                                            'Calculated_Edge': [calculated_edge],
                                                                            'League': [nba_ncaab]                                                                                
                                                                            }
                                                
                                                                bet_df = pd.DataFrame(bet_data)      
                                                                
                                                                append_db_table_rows(new_df=bet_df,
                                                                                     table_name='model_tracker',
                                                                                     key_column_name='ID',
                                                                                     engine=engine)
                        
                                                                st.success(f'Added {fav_team} Spread Bet') 
                
                                                        #RESET SESSION STATE FOR SUBSEQUENT RUNS
                                                        st.session_state['teams_button_press_states'][button_key_fav] = False

                                                ##############################################################################
                                                #HANDLE BUTTON PRESS - UNDERDOG COVER
                                                ##############################################################################
                                                
                                                #INITIALIZE AWAY BUTTON
                                                if st.button(f'{ud_team} Spread', key=button_key_ud):
                                                        st.session_state['teams_button_press_states'][button_key_ud] = True
                
                                                        if ((ud_cover_spread_expected_value is not None and ud_cover_spread_expected_value < 0) or
                                                            (optimal_ud_cov_kelly is not None and optimal_ud_cov_kelly < 0)):
                                                                st.warning(f'{ud_team} Spread EV and/or Kelly < 0 - Bet Not Added')
                                                                
                                                        elif ud_cover_spread_expected_value is None:
                                                                st.warning(f'{ud_team} Spread Unavailable - Bet Not Added')  
                                                                
                                                        else:
                                                                id = get_max_id(table_name='model_tracker', id_column='ID', engine=engine) + 1
                                                                bet_date = game_date
                                                                prop_category = 'Spread'
                                                                player_team = ud_team
                                                                prop_type = 'Spread'
                                                                prop = spread_selection
                                                                over_under = 'Underdog'
                                                                bet_wager = optimal_ud_cov_kelly
                                                                bet_return = None
                                                                result = None
                                                                odds_type = 'Decimal'
                                                                odds = ud_cover_spread_decimal_odds
                                                                calculated_edge = ud_cover_spread_expected_value
                                                
                                                                bet_data = {'ID': [id],
                                                                            'Bet_Date': [bet_date],
                                                                            'Prop_Category': [prop_category],
                                                                            'Player_Team': [player_team],
                                                                            'Prop_Type': [prop_type],
                                                                            'Prop': [prop],
                                                                            'Over_Under': [over_under],
                                                                            'Bet_Wager': [bet_wager],
                                                                            'Bet_Return': [bet_return],
                                                                            'Result': [result],
                                                                            'Odds_Type': [odds_type],
                                                                            'Odds': [odds],
                                                                            'Calculated_Edge': [calculated_edge],
                                                                            'League': [nba_ncaab]                                                                                
                                                                            }
                                                
                                                                bet_df = pd.DataFrame(bet_data)     
                                
                                                                append_db_table_rows(new_df=bet_df,
                                                                                     table_name='model_tracker',
                                                                                     key_column_name='ID',
                                                                                     engine=engine)
                        
                                                                st.success(f'Added {ud_team} Spread Bet') 
                
                                                        #RESET SESSION STATE FOR SUBSEQUENT RUNS
                                                        st.session_state['teams_button_press_states'][button_key_ud] = False

                                st.divider() 

                        if summary_toggle:
                                pass

                        else:
                                #DISPLAY CURRENT PAGE STATUS
                                if len(bookmaker_odds_list) <= rows_per_page:
                                        st.write(f'**Page {st.session_state.teams_page_number}**')                                    
                            
                                elif start_index == 0:
                                        st.write(f'**Page 1**')
        
                                elif end_index >= len(bookmaker_odds_list):
                                        st.write(f'**Page {st.session_state.teams_page_number}**')  
        
                                else:
                                        st.write(f'**Page {st.session_state.teams_page_number}**')  
    
        ######################################################################################################  
        #RESULTS - INDIVIDUAL TEAM MATCHUPS
        ######################################################################################################  

        else:        
        
                ######################################################################################################
                #RESULTS
                ######################################################################################################  
                
                with st.expander('Results'):
                        st.markdown('**EV**')               
                        
                        #EV & KELLY CRITERION CONDITIONAL FORMATTING
                        home_colour = ("green" if home_expected_value is not None 
                                               and home_expected_value > 0 
                                               and optimal_home_kelly is not None
                                               and optimal_home_kelly > 0
                                        else "red")
                        
                        away_colour = ("green" if away_expected_value is not None 
                                               and away_expected_value > 0
                                               and optimal_away_kelly is not None
                                               and optimal_away_kelly > 0
                                        else "red")
                        
                        fav_cover_spread_colour = ("green" if fav_cover_spread_expected_value is not None 
                                                           and fav_cover_spread_expected_value > 0 
                                                           and optimal_fav_cov_kelly is not None
                                                           and optimal_fav_cov_kelly > 0
                                                    else "red")
                        
                        ud_cover_spread_colour = ("green" if ud_cover_spread_expected_value is not None 
                                                          and ud_cover_spread_expected_value > 0
                                                          and optimal_ud_cov_kelly is not None
                                                          and optimal_ud_cov_kelly > 0
                                                   else "red")                      
        
                        #BET COLUMNS
                        ml_spread_col1, ml_spread_col2, ml_spread_col3 = st.columns(3)
        
                        #MARKDOWN EV - MONEYLINE HOME
                        with st.container():
                                with ml_spread_col1:
                                        st.markdown(f'{home_team} Moneyline EV: **<span style="color:{home_colour};">{round(home_expected_value, 4)}</span>**', unsafe_allow_html=True)
                
                                with ml_spread_col2:
                                        
                                        ######################################################################################
                                        #BUTTON #7 - ADD HOME MONEYLINE BET TO DATABASE
                                        ######################################################################################
                                        
                                        st.button(f'{home_team} ML', on_click=append_db_home_ml_bets_button)
                                        
                                        #SESSION STATE
                                        if st.session_state.append_db_home_ml_bets_button_count > 0:
                                                st.session_state.append_db_away_ml_bets_button_count = 0
                                                st.session_state.append_db_fav_cov_bets_button_count = 0
                                                st.session_state.append_db_ud_cov_bets_button_count = 0
        
                                                if ((home_expected_value is not None and home_expected_value < 0) or
                                                    (optimal_home_kelly is not None and optimal_home_kelly < 0)):
                                                        st.warning(f'{home_team} ML EV and/or Kelly < 0 - Bet Not Added')
                                                        
                                                else:
                                                        id = get_max_id(table_name='model_tracker', id_column='ID', engine=engine) + 1
                                                        bet_date = today
                                                        prop_category = 'Moneyline'
                                                        player_team = home_team
                                                        prop_type = 'Moneyline'
                                                        prop = 1
                                                        over_under = away_team
                                                        bet_wager = optimal_home_kelly
                                                        bet_return = None
                                                        result = None
                                                        odds_type = 'Decimal'
                                                        odds = home_ml_decimal_odds
                                                        calculated_edge = home_expected_value
                                        
                                                        bet_data = {'ID': [id],
                                                                    'Bet_Date': [bet_date],
                                                                    'Prop_Category': [prop_category],
                                                                    'Player_Team': [player_team],
                                                                    'Prop_Type': [prop_type],
                                                                    'Prop': [prop],
                                                                    'Over_Under': [over_under],
                                                                    'Bet_Wager': [bet_wager],
                                                                    'Bet_Return': [bet_return],
                                                                    'Result': [result],
                                                                    'Odds_Type': [odds_type],
                                                                    'Odds': [odds],
                                                                    'Calculated_Edge': [calculated_edge],
                                                                    'League': [nba_ncaab]                                                                        
                                                                    }
                                        
                                                        bet_df = pd.DataFrame(bet_data)   
                                                        
                                                        append_db_table_rows(new_df=bet_df,
                                                                             table_name='model_tracker',
                                                                             key_column_name='ID',
                                                                             engine=engine)
                
                                                        with ml_spread_col3:
                                                                st.success(f'Added {home_team} ML Bet')
        
                                                #RESET SESSION STATE FOR SUBSEQUENT RUNS
                                                st.session_state.append_db_home_ml_bets_button_count = 0
                        
                        #MARKDOWN EV - MONEYLINE AWAY
                        with st.container():
                                with ml_spread_col1:
                                        st.markdown(f'{away_team} Moneyline EV: **<span style="color:{away_colour};">{round(away_expected_value, 4)}</span>**', unsafe_allow_html=True)                                                
                
                                with ml_spread_col2:
                                        
                                        ######################################################################################
                                        #BUTTON #6 - ADD AWAY MONEYLINE BET TO DATABASE
                                        ######################################################################################
                                        
                                        st.button(f'{away_team} ML', on_click=append_db_away_ml_bets_button)
                                        
                                        #SESSION STATE
                                        if st.session_state.append_db_away_ml_bets_button_count > 0:
                                                st.session_state.append_db_home_ml_bets_button_count = 0
                                                st.session_state.append_db_fav_cov_bets_button_count = 0
                                                st.session_state.append_db_ud_cov_bets_button_count = 0
        
                                                if ((away_expected_value is not None and away_expected_value < 0) or
                                                    (optimal_away_kelly is not None and optimal_away_kelly < 0)):
                                                        st.warning(f'{away_team} ML EV and/or Kelly < 0 - Bet Not Added')
        
                                                else:
                                                        id = get_max_id(table_name='model_tracker', id_column='ID', engine=engine) + 1
                                                        bet_date = today
                                                        prop_category = 'Moneyline'
                                                        player_team = away_team
                                                        prop_type = 'Moneyline'
                                                        prop = 1
                                                        over_under = home_team
                                                        bet_wager = optimal_away_kelly
                                                        bet_return = None
                                                        result = None
                                                        odds_type = 'Decimal'
                                                        odds = away_ml_decimal_odds
                                                        calculated_edge = away_expected_value
                                        
                                                        bet_data = {'ID': [id],
                                                                    'Bet_Date': [bet_date],
                                                                    'Prop_Category': [prop_category],
                                                                    'Player_Team': [player_team],
                                                                    'Prop_Type': [prop_type],
                                                                    'Prop': [prop],
                                                                    'Over_Under': [over_under],
                                                                    'Bet_Wager': [bet_wager],
                                                                    'Bet_Return': [bet_return],
                                                                    'Result': [result],
                                                                    'Odds_Type': [odds_type],
                                                                    'Odds': [odds],
                                                                    'Calculated_Edge': [calculated_edge],
                                                                    'League': [nba_ncaab]                                                                        
                                                                    }
                                        
                                                        bet_df = pd.DataFrame(bet_data)
                        
                                                        append_db_table_rows(new_df=bet_df,
                                                                             table_name='model_tracker',
                                                                             key_column_name='ID',
                                                                             engine=engine)
                
                                                        with ml_spread_col3:
                                                                st.success(f'Added {away_team} ML Bet') 
        
                                                #RESET SESSION STATE FOR SUBSEQUENT RUNS
                                                st.session_state.append_db_away_ml_bets_button_count = 0
                                        
                        #MARKDOWN EV - FAVORITE SPREAD
                        with st.container():
                                with ml_spread_col1:
                                        st.markdown(f'Favorite +{spread_selection} EV: **<span style="color:{fav_cover_spread_colour};">{round(fav_cover_spread_expected_value, 4)}</span>**', 
                                                    unsafe_allow_html=True)  
                
                                with ml_spread_col2:
                                        
                                        ######################################################################################
                                        #BUTTON #8 - ADD FAVORITE COVER SPREAD BET TO DATABASE
                                        ######################################################################################
                                        
                                        st.button(f'{fav_team} Spread', on_click=append_db_fav_cov_bets_button)
                                        
                                        #SESSION STATE
                                        if st.session_state.append_db_fav_cov_bets_button_count > 0:
                                                st.session_state.append_db_away_ml_bets_button_count = 0
                                                st.session_state.append_db_home_ml_bets_button_count = 0
                                                st.session_state.append_db_ud_cov_bets_button_count = 0
        
                                                if ((fav_cover_spread_expected_value is not None and fav_cover_spread_expected_value < 0) or
                                                    (optimal_fav_cov_kelly is not None and optimal_fav_cov_kelly < 0)):
                                                        st.warning(f'{fav_team} Spread EV and/or Kelly < 0 - Bet Not Added')
        
                                                else:
                                                        id = get_max_id(table_name='model_tracker', id_column='ID', engine=engine) + 1
                                                        bet_date = today
                                                        prop_category = 'Spread'
                                                        player_team = fav_team
                                                        prop_type = 'Spread'
                                                        prop = spread_selection
                                                        over_under = 'Favorite'
                                                        bet_wager = optimal_fav_cov_kelly
                                                        bet_return = None
                                                        result = None
                                                        odds_type = 'Decimal'
                                                        odds = fav_cover_spread_decimal_odds
                                                        calculated_edge = fav_cover_spread_expected_value
                                        
                                                        bet_data = {'ID': [id],
                                                                    'Bet_Date': [bet_date],
                                                                    'Prop_Category': [prop_category],
                                                                    'Player_Team': [player_team],
                                                                    'Prop_Type': [prop_type],
                                                                    'Prop': [prop],
                                                                    'Over_Under': [over_under],
                                                                    'Bet_Wager': [bet_wager],
                                                                    'Bet_Return': [bet_return],
                                                                    'Result': [result],
                                                                    'Odds_Type': [odds_type],
                                                                    'Odds': [odds],
                                                                    'Calculated_Edge': [calculated_edge],
                                                                    'League': [nba_ncaab]                                                                    
                                                                    }
                                        
                                                        bet_df = pd.DataFrame(bet_data)      
                                                        
                                                        append_db_table_rows(new_df=bet_df,
                                                                             table_name='model_tracker',
                                                                             key_column_name='ID',
                                                                             engine=engine)
                
                                                        with ml_spread_col3:
                                                                st.success(f'Added {fav_team} Spread Bet') 
        
                                                #RESET SESSION STATE FOR SUBSEQUENT RUNS
                                                st.session_state.append_db_fav_cov_bets_button_count = 0
        
                        #MARKDOWN EV - UNDERDOG SPREAD
                        with st.container():
                                with ml_spread_col1:                   
                                        st.markdown(f'Underdog -{spread_selection} EV: **<span style="color:{ud_cover_spread_colour};">{round(ud_cover_spread_expected_value, 4)}</span>**', unsafe_allow_html=True)                            
                
                                with ml_spread_col2:            
                                        
                                        ######################################################################################
                                        #BUTTON #9 - ADD UNDERDOG COVER SPREAD TO DATABASE
                                        ######################################################################################
                                        
                                        st.button(f'{ud_team} Spread', on_click=append_db_ud_cov_bets_button)
                                        
                                        #SESSION STATE
                                        if st.session_state.append_db_ud_cov_bets_button_count > 0:
                                                st.session_state.append_db_away_ml_bets_button_count = 0
                                                st.session_state.append_db_home_ml_bets_button_count = 0
                                                st.session_state.append_db_fav_cov_bets_button_count = 0
        
                                                if ((ud_cover_spread_expected_value is not None and ud_cover_spread_expected_value < 0) or
                                                    (optimal_ud_cov_kelly is not None and optimal_ud_cov_kelly < 0)):
                                                        st.warning(f'{ud_team} Spread EV and/or Kelly < 0 - Bet Not Added')
        
                                                else:
                                                        id = get_max_id(table_name='model_tracker', id_column='ID', engine=engine) + 1
                                                        bet_date = today
                                                        prop_category = 'Spread'
                                                        player_team = ud_team
                                                        prop_type = 'Spread'
                                                        prop = spread_selection
                                                        over_under = 'Underdog'
                                                        bet_wager = optimal_ud_cov_kelly
                                                        bet_return = None
                                                        result = None
                                                        odds_type = 'Decimal'
                                                        odds = ud_cover_spread_decimal_odds
                                                        calculated_edge = ud_cover_spread_expected_value
                                        
                                                        bet_data = {'ID': [id],
                                                                    'Bet_Date': [bet_date],
                                                                    'Prop_Category': [prop_category],
                                                                    'Player_Team': [player_team],
                                                                    'Prop_Type': [prop_type],
                                                                    'Prop': [prop],
                                                                    'Over_Under': [over_under],
                                                                    'Bet_Wager': [bet_wager],
                                                                    'Bet_Return': [bet_return],
                                                                    'Result': [result],
                                                                    'Odds_Type': [odds_type],
                                                                    'Odds': [odds],
                                                                    'Calculated_Edge': [calculated_edge],
                                                                    'League': [nba_ncaab]
                                                                    }
                                        
                                                        bet_df = pd.DataFrame(bet_data)     
                        
                                                        append_db_table_rows(new_df=bet_df,
                                                                             table_name='model_tracker',
                                                                             key_column_name='ID',
                                                                             engine=engine)
                
                                                        with ml_spread_col3:
                                                                st.success(f'Added {ud_team} Spread Bet') 
        
                                                #RESET SESSION STATE FOR SUBSEQUENT RUNS
                                                st.session_state.append_db_ud_cov_bets_button_count = 0
                        
                        st.divider()  
                        
                        #HOME TEAM STATS
                        st.markdown(f'**{home_team} Stats**')
                        st.write(f'{home_team} Diametric Offensive Efficiency: {round(average_home_diametric_off_efficiency,4)}')
                        st.write(f'{home_team} Wins Count: {home_wins_count}')
                        st.write(f'{home_team} Win %: {round(home_win_per*100,4)}%')    
                        st.divider() 
        
                        #AWAY TEAM STATS
                        st.markdown(f'**{away_team} Stats**')    
                        st.write(f'{away_team} Diametric Offensive Efficiency: {round(average_away_diametric_off_efficiency,4)}')                       
                        st.write(f'{away_team} Wins Count: {away_wins_count}')  
                        st.write(f'{away_team} Win %: {round(away_win_per*100,4)}%')                            
                        st.divider()   
                        
                        #AVERAGE SPREAD
                        st.markdown('**Average Stats**')
                        st.write(f'{home_team} Projected Points: {round(average_home_pts,2)}')                        
                        st.write(f'{away_team} Projected Points: {round(average_away_pts,2)}')                         
                        st.write(f'Average Spread: {round(average_spread,2)}')
                        st.divider()     
                        
                        #KELLY CRITERION
                        st.markdown('**Optimal Bet Size (Kelly Criterion)**')
                        st.write(f'{home_team} Bet Size: ${round(optimal_home_kelly, 2)}')
                        st.write(f'{away_team} Bet Size: ${round(optimal_away_kelly, 2)}')
                        st.write(f'Cover Spread Bet Size: ${round(optimal_fav_cov_kelly, 2)}')
                        st.write(f'Not Cover Spread Bet Size: ${round(optimal_ud_cov_kelly, 2)}')
                
                with st.expander('Team Tables'):
                        st.write('Home vs. Away Offensive Efficiency:')
                        st.dataframe(offensive_efficiency)
                        st.divider()
                        
                        st.write('Home vs. Away Defensive Efficiency:')
                        st.dataframe(defensive_efficiency)
        
                with st.expander('Gamelogs'):
                        st.markdown(f'**{home_team} Off Gamelogs**')
                        st.dataframe(home_team_off_gamelog_adj)
                        st.divider()
        
                        st.markdown(f'**{home_team} Def Gamelogs**')
                        st.dataframe(home_team_def_gamelog_adj)
                        st.divider()
                        
                        st.markdown(f'**{away_team} Off Gamelogs**')                        
                        st.dataframe(away_team_off_gamelog_adj)
                        st.divider()
        
                        st.markdown(f'**{away_team} Def Gamelogs**')                        
                        st.dataframe(away_team_def_gamelog_adj)
        
                with st.expander('Simulation'):
                        st.write('Spread Simulation')
                        st.dataframe(simulation_df)             

######################################################################################################################
######################################################################################################################
#PLAYER PROPS
######################################################################################################################
######################################################################################################################

elif option == 'Players':    
        st.subheader(option)

        with st.expander('Disclaimers'):
                st.markdown(disclaimer)
  
        ##############################################################################################################
        #INPUTS
        ##############################################################################################################

        with st.expander('Inputs'):
                
                #BUTTON COLUMNS
                button_col1, button_col2, button_col3, button_col4 = st.columns(4)
        
                #BUTTON #1 - API - DATA PULL BUTTON
                with button_col1:
                        st.button('Pull API', on_click=players_api_pull_button) 
                        
                #BUTTON #2 - DATABASE - DATA PULL BUTTON
                with button_col2:
                        st.button('Pull DB', on_click=players_db_pull_button)

                #PROGRESS COLUMNS
                progress_col = st.columns(1)
                
                st.divider()
                
                #INPUT - COLUMNS
                col1, col2 = st.columns(2)
                
                with col1:
                        #INPUT - LEAGUE
                        nba_ncaab = st.session_state.league
                        st.markdown(f'**League**: \n\n{nba_ncaab}')
                            
                        #INPUT - PLAYER PROPS SELECTION
                        player_prop = st.selectbox('Player Prop', options=props, on_change=reset_players_page_number)                    
                        
                with col2:
                        season = st.session_state.season
                        st.markdown(f'**Season**: \n\n{season}')    
                        
                        #INPUT - NUMBER OF SIMULATIONS
                        num_simulations = int(st.number_input("Simulations", min_value=1000, max_value=1000000, value=1000000)) 

                st.divider()
                    
                ######################################################################################################
                #BUTTON #1 - SESSION STATE - DATA PULL
                ######################################################################################################
        
                if st.session_state.players_api_pull_button_count > 0:  
                        st.session_state.players_db_pull_button_count = 0

                        with progress_col[0]:
                                api_pull_progress_bar = st.progress(0, 'Pulling API Data')    
                                
                        #API - TEAMS DATA PULL
                        bb_results = get_teams_data(league_selection=league_selection_dict[nba_ncaab], 
                                                    bb_teams_drop_cols=bb_teams_drop_cols,
                                                    bb_col_headers=bb_col_headers,
                                                    bb_calc_cols=bb_calc_cols,
                                                    season=season)   

                        #UPDATE PROGRESS BAR
                        api_pull_progress_bar.progress(1 / 10)

                        #API - PLAYERS DATA PULL
                        bb_players_results = get_players_data(league_selection=league_selection_dict[nba_ncaab], 
                                                              player_drop_cols=player_drop_cols,
                                                              player_col_headers=player_col_headers,
                                                              season=season)                        

                        #UPDATE PROGRESS BAR
                        api_pull_progress_bar.progress(2 / 10)
                        
                        #TEAMS DATA 
                        teams_list = bb_results['teams_list']
                        teams_df = bb_results['teams_df']
                        gamelog = bb_results['gamelogs']
                        box_scores = bb_results['boxscores']
                        avg_away_def = bb_results['avg_away_def']
                        avg_home_def = bb_results['avg_home_def']
                        avg_away_off = bb_results['avg_away_off']
                        avg_home_off = bb_results['avg_home_off']
                        df_home_def = bb_results['df_home_def']
                        df_away_def = bb_results['df_away_def']
                        df_home_off = bb_results['df_home_off']
                        df_away_off = bb_results['df_away_off']
                        away_gamelogs = bb_results['away_gamelogs']
                        home_gamelogs = bb_results['home_gamelogs']

                        #PLAYERS DATA
                        adjusted_players_stats = bb_players_results['players_stats']
                        players_roster = bb_players_results['players_roster']
                        players_list = bb_players_results['players_list']

                        #NBA - SPECIFIC FILTERS
                        if st.session_state.league == 'NBA':
                                try:
                                        #INJURIES DATA IF NBA SELECTION FOR LEAGUE SELECTION
                                        injury_report = get_injury_data(headers_list=headers_list)
                                except:
                                        injury_report = pd.DataFrame()
                                        st.info('Injury Report Unavailable')
                                        pass

                                #REMOVE ALL STAR GAMES / SHOWCASE GAMES                              
                                players_stats = adjusted_players_stats[
                                        adjusted_players_stats['Team_Name'].isin(nba_team_names)
                                ]
                                
                        elif st.session_state.league == 'NCAAB':
                                #INJURIES DATA
                                injury_report = pd.DataFrame()

                                #PLAYER STATS DATAFRAME 
                                players_stats = adjusted_players_stats
                                
                        #UPDATE PROGRESS BAR
                        api_pull_progress_bar.progress(3 / 10)
                        
                        try:
                                #APPEND ROWS FROM API PULL TO DATABASE
                                append_db_table_rows(new_df=teams_df, 
                                                     table_name=f'{league_selection_dict[nba_ncaab]}_teams_table_{season}',
                                                     key_column_name='Team_ID',
                                                     engine=engine)

                                #UPDATE PROGRESS BAR
                                api_pull_progress_bar.progress(4 / 10)
                                
                                append_db_table_rows(new_df=gamelog, 
                                                     table_name=f'{league_selection_dict[nba_ncaab]}_gamelog_{season}', 
                                                     key_column_name='Game_ID',
                                                     engine=engine)

                                #UPDATE PROGRESS BAR
                                api_pull_progress_bar.progress(5 / 10)
                          
                                append_db_table_rows(new_df=away_gamelogs, 
                                                     table_name=f'{league_selection_dict[nba_ncaab]}_away_gamelogs_{season}', 
                                                     key_column_name='Game_ID',                                                     
                                                     engine=engine)
                          
                                #UPDATE PROGRESS BAR
                                api_pull_progress_bar.progress(6 / 10)
                          
                                append_db_table_rows(new_df=home_gamelogs, 
                                                     table_name=f'{league_selection_dict[nba_ncaab]}_home_gamelogs_{season}', 
                                                     key_column_name='Game_ID',                                                     
                                                     engine=engine)
                          
                                #UPDATE PROGRESS BAR
                                api_pull_progress_bar.progress(7 / 10)
                                
                                append_db_table_rows(new_df=box_scores, 
                                                     table_name=f'{league_selection_dict[nba_ncaab]}_boxscore_{season}', 
                                                     key_column_name='Game_ID',
                                                     engine=engine)

                                #UPDATE PROGRESS BAR
                                api_pull_progress_bar.progress(8 / 10)
                                
                                append_db_table_rows(new_df=players_stats, 
                                                     table_name=f'{league_selection_dict[nba_ncaab]}_players_stats_{season}',
                                                     key_column_name='Game_ID_Player_ID',
                                                     engine=engine)

                                #UPDATE PROGRESS BAR
                                api_pull_progress_bar.progress(9 / 10)
                                
                                #REPLACE DATABASE TABLES FROM API PULL
                                replacement_db_tables = {#TEAM STATISTICS
                                                         f'{league_selection_dict[nba_ncaab]}_avg_away_def_{season}': {'dataframe': avg_away_def, 'key_column': 'Team_ID'},
                                                         f'{league_selection_dict[nba_ncaab]}_avg_home_def_{season}': {'dataframe': avg_home_def, 'key_column': 'Team_ID'},
                                                         f'{league_selection_dict[nba_ncaab]}_avg_away_off_{season}': {'dataframe': avg_away_off, 'key_column': 'Team_ID'},
                                                         f'{league_selection_dict[nba_ncaab]}_avg_home_off_{season}': {'dataframe': avg_home_off, 'key_column': 'Team_ID'},
                                                         f'{league_selection_dict[nba_ncaab]}_df_home_def_{season}': {'dataframe': df_home_def, 'key_column': 'Game_ID'},
                                                         f'{league_selection_dict[nba_ncaab]}_df_away_def_{season}': {'dataframe': df_away_def, 'key_column': 'Game_ID'},
                                                         f'{league_selection_dict[nba_ncaab]}_df_home_off_{season}': {'dataframe': df_home_off, 'key_column': 'Game_ID'},
                                                         f'{league_selection_dict[nba_ncaab]}_df_away_off_{season}': {'dataframe': df_away_off, 'key_column': 'Game_ID'}, 
        
                                                         #PLAYER STATISTICS
                                                         f'{league_selection_dict[nba_ncaab]}_players_roster_{season}': {'dataframe': players_roster, 'key_column': 'Player_ID'},
                                                         f'{league_selection_dict[nba_ncaab]}_injuries_{season}': {'dataframe': injury_report, 'key_column': 'Player_ID'},
                                                         }
                                
                                replace_multiple_db_tables(table_dict=replacement_db_tables, 
                                                           engine=engine)

                                #UPDATE PROGRESS BAR
                                api_pull_progress_bar.progress(10 / 10)
                        
                        except Exception as e:
                                st.error(f'Error Executing Query: {e}')
                                        
                        #RESET SESSION STATE FOR SUBSEQUENT RUNS & DEFINE VARIABLES
                        st.session_state.teams_data = bb_results
                        st.session_state.players_data = bb_players_results
                        st.session_state.injury_data = injury_report
                        st.session_state.players_api_pull_button_count = 0

                        #RESET THE PROGRESS BAR
                        api_pull_progress_bar.empty()
                
                ######################################################################################################
                #BUTTON #2 - SESSION STATE
                ######################################################################################################                

                if st.session_state.players_db_pull_button_count > 0:
                        st.session_state.players_api_pull_button_count = 0

                        with progress_col[0]:
                                db_pull_progress_bar = st.progress(0, 'Pulling DB Data')  
                                
                        #TABLE PULL FUNCTION
                        table_names = [#TEAMS TABLE NAMES
                                       f'{league_selection_dict[nba_ncaab]}_teams_table_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_gamelog_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_boxscore_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_avg_away_def_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_avg_home_def_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_avg_away_off_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_avg_home_off_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_df_home_def_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_df_away_def_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_df_home_off_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_df_away_off_{season}',

                                       #PLAYERS TABLE NAMES
                                       f'{league_selection_dict[nba_ncaab]}_players_stats_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_players_roster_{season}',
                                       f'{league_selection_dict[nba_ncaab]}_injuries_{season}',
                                        ]

                        #DATABASE - DATA PULL
                        bb_results = get_db_table(table_names=table_names,
                                                  engine=engine)

                        #UPDATE PROGRESS BAR
                        db_pull_progress_bar.progress(1 / 1)
                        
                        #INJURIES DATA
                        injury_report = bb_results[f'{league_selection_dict[nba_ncaab]}_injuries_{season}']
                        
                        #TEAMS DATA
                        teams_df = bb_results[f'{league_selection_dict[nba_ncaab]}_teams_table_{season}']
                        teams_list = teams_df['Team_Name'].tolist()
                        
                        gamelog = bb_results[f'{league_selection_dict[nba_ncaab]}_gamelog_{season}']
                        box_scores = bb_results[f'{league_selection_dict[nba_ncaab]}_boxscore_{season}']
                        avg_away_def = bb_results[f'{league_selection_dict[nba_ncaab]}_avg_away_def_{season}']
                        avg_home_def = bb_results[f'{league_selection_dict[nba_ncaab]}_avg_home_def_{season}']
                        avg_away_off = bb_results[f'{league_selection_dict[nba_ncaab]}_avg_away_off_{season}']
                        avg_home_off = bb_results[f'{league_selection_dict[nba_ncaab]}_avg_home_off_{season}']
                        df_home_def = bb_results[f'{league_selection_dict[nba_ncaab]}_df_home_def_{season}']
                        df_away_def = bb_results[f'{league_selection_dict[nba_ncaab]}_df_away_def_{season}']
                        df_home_off = bb_results[f'{league_selection_dict[nba_ncaab]}_df_home_off_{season}']
                        df_away_off = bb_results[f'{league_selection_dict[nba_ncaab]}_df_away_off_{season}']
        
                        #PLAYERS DATA
                        players_stats = bb_results[f'{league_selection_dict[nba_ncaab]}_players_stats_{season}']
                        players_roster = bb_results[f'{league_selection_dict[nba_ncaab]}_players_roster_{season}']  
                        players_list = players_roster['Player'].tolist()

                        #RESET SESSION STATE FOR SUBSEQUENT RUNS & DEFINE VARIABLES
                        st.session_state.players_database_data = bb_results
                        st.session_state.players_db_pull_button_count = 0

                        #RESET THE PROGRESS BAR
                        db_pull_progress_bar.empty()
                
                ######################################################################################################
                #ACCESS SESSION STATE - TEAMS DATA    
                ######################################################################################################

                try:
                        #API PULL - TEAMS & PLAYERS DATA
                        if (('teams_data' in st.session_state and st.session_state.teams_data is not None) and
                           ('players_data' in st.session_state and st.session_state.players_data is not None) and
                           ('injury_data' in st.session_state and st.session_state.injury_data is not None)):
                                
                                #ACCESS SESSION STATE - TEAMS DATA
                                teams_list = st.session_state.teams_data['teams_list']
                                teams_df = st.session_state.teams_data['teams_df']
                                gamelog = st.session_state.teams_data['gamelogs']
                                box_scores = st.session_state.teams_data['boxscores']
                                avg_away_def = st.session_state.teams_data['avg_away_def']
                                avg_home_def = st.session_state.teams_data['avg_home_def']
                                avg_away_off = st.session_state.teams_data['avg_away_off']
                                avg_home_off = st.session_state.teams_data['avg_home_off']
                                df_home_def = st.session_state.teams_data['df_home_def']
                                df_away_def = st.session_state.teams_data['df_away_def']
                                df_home_off = st.session_state.teams_data['df_home_off']
                                df_away_off = st.session_state.teams_data['df_away_off']
                                
                                #ACCESS SESSION STATE - PLAYERS DATA
                                players_stats = st.session_state.players_data['players_stats']
                                players_roster = st.session_state.players_data['players_roster']
                                players_list = st.session_state.players_data['players_list']
                
                                #ACCESS SESSION STATE - INJURY DATA
                                injury_report = st.session_state.injury_data
        
                        #DB PULL - TEAMS & PLAYERS DATA
                        elif 'players_database_data' in st.session_state and st.session_state.players_database_data is not None:
                                
                                #ACCESS SESSION STATE - TEAMS DATA
                                teams_df = st.session_state.players_database_data[f'{league_selection_dict[nba_ncaab]}_teams_table_{season}']
                                teams_list = teams_df['Team_Name'].tolist()
                                
                                gamelog = st.session_state.players_database_data[f'{league_selection_dict[nba_ncaab]}_gamelog_{season}']
                                box_scores = st.session_state.players_database_data[f'{league_selection_dict[nba_ncaab]}_boxscore_{season}']
                                avg_away_def = st.session_state.players_database_data[f'{league_selection_dict[nba_ncaab]}_avg_away_def_{season}']
                                avg_home_def = st.session_state.players_database_data[f'{league_selection_dict[nba_ncaab]}_avg_home_def_{season}']
                                avg_away_off = st.session_state.players_database_data[f'{league_selection_dict[nba_ncaab]}_avg_away_off_{season}']
                                avg_home_off = st.session_state.players_database_data[f'{league_selection_dict[nba_ncaab]}_avg_home_off_{season}']
                                df_home_def = st.session_state.players_database_data[f'{league_selection_dict[nba_ncaab]}_df_home_def_{season}']
                                df_away_def = st.session_state.players_database_data[f'{league_selection_dict[nba_ncaab]}_df_away_def_{season}']
                                df_home_off = st.session_state.players_database_data[f'{league_selection_dict[nba_ncaab]}_df_home_off_{season}']
                                df_away_off = st.session_state.players_database_data[f'{league_selection_dict[nba_ncaab]}_df_away_off_{season}']
        
                                #HANDLE CASES WHERE DATABASE DATA WAS PULLED FOR TEAMS DATA BUT NOT FOR PLAYERS DATA YET
                                try:
                                        #ACCESS SESSION STATE - PLAYERS DATA
                                        players_stats = st.session_state.players_database_data[f'{league_selection_dict[nba_ncaab]}_players_stats_{season}']
                                        players_roster = st.session_state.players_database_data[f'{league_selection_dict[nba_ncaab]}_players_roster_{season}']  
                                        players_list = players_roster['Player'].tolist()
                                        
                                        #ACCESS SESSION STATE - INJURIES DATA
                                        injury_report = st.session_state.players_database_data[f'{league_selection_dict[nba_ncaab]}_injuries_{season}']
                                        
                                except KeyError:
                                        st.warning('Pull Data')
                                        st.stop()
        
                        #WARNING - PULL TEAMS & PLAYERS DATA
                        else:
                                st.warning('Pull Data')
                                st.stop()
                                
                except KeyError:
                        st.warning('Pull Data')
                        st.stop()
                
                ######################################################################################################
                #BUTTON #3 - SESSION STATE & BUTTON INITIALIZATION
                ######################################################################################################

                if (('teams_data' in st.session_state and st.session_state.teams_data is not None) and
                   ('players_data' in st.session_state and st.session_state.players_data is not None) and
                   ('injury_data' in st.session_state and st.session_state.injury_data is not None)):
                        #BUTTON #3 - DATABASE/API - UPDATE BETS FROM API PULL
                        with button_col3:
                                st.button('[+] Bets', on_click=players_update_api_db_bets_button) 
                
                if (st.session_state.players_update_api_db_bets_button_count > 0 and 
                    box_scores is not None):
                            
                        with progress_col[0]:         
                                update_bets_progress_bar = st.progress(0, 'Updating Bets')
                                
                        update_bets_results(team_api_df=box_scores, 
                                            player_api_df=players_stats,
                                            engine=engine,
                                            progress_col=progress_col,
                                            today=today)

                        #UPDATE PROGRESS BAR
                        update_bets_progress_bar.progress(1 / 1)
                            
                        #RESET SESSION STATE FOR SUBSEQUENT RUNS
                        st.session_state.players_update_api_db_bets_button_count = 0

                        #RESET THE PROGRESS BAR
                        update_bets_progress_bar.empty()
                
                ######################################################################################################
                #INITIATE AUTOMATED ODDS AFTER THE DB OR API DATA IS PULLED
                ###################################################################################################### 

                if (('teams_data' in st.session_state and st.session_state.teams_data is not None) and
                   ('players_data' in st.session_state and st.session_state.players_data is not None) and
                   ('injury_data' in st.session_state and st.session_state.injury_data is not None)) or \
                   ('players_database_data' in st.session_state and st.session_state.players_database_data is not None):
                        with button_col4:
                                auto_odds = st.toggle('Auto Odds')

                                if auto_odds:
                                        summary_toggle = st.toggle('Summary', value=True)
                
                ######################################################################################################
                #AUTOMATED REMAINING INPUTS - CALCULATIONS
                ###################################################################################################### 

                #INITIALIZE COLUMNS
                col1, col2 = st.columns(2)
                
                if auto_odds:           

                        ##############################################################################################
                        #PULLING ODDS IN SESSION STATE
                        ##############################################################################################
                        
                        if (st.session_state.player_prop != player_prop or 
                            st.session_state.players_odds_results is None or
                            st.session_state.players_league_selection is None or
                            st.session_state.players_league_selection != nba_ncaab):  
                                
                                try:
                                        for key, api_key in odds_api_key_dict.items():
                                                
                                                #PULL ODDS DATA
                                                players_odds_results = get_odds(sport_key=odds_league_selection_dict[nba_ncaab],
                                                                        regions='us',
                                                                        odds_api_key=api_key,
                                                                        odds_type=odds_dict[player_prop])

                                                if isinstance(players_odds_results, dict):
                                                        break             
                                                        
                                except Exception as e:
                                        st.error(f'Error Pulling Odds')
                                        st.stop()

                                #DEFINE SESSION STATE VARIABLES FOR SUBSEQUENT RUNS
                                st.session_state.players_odds_results = players_odds_results
                                st.session_state.player_prop = player_prop
                                st.session_state.players_league_selection = nba_ncaab
                                
                
                        #PULLING THE DATA IN CACHE
                        players_odds_df = st.session_state.players_odds_results['odds_df']
                            
                        #EXTRACT THE ODDS AND RETURN IN A LIST AND DATAFRAME
                        extracted_odds = extract_player_odds(odds_df=players_odds_df,
                                                             odds_dict=odds_dict,
                                                             selected_odds_type=player_prop)

                        #INITIALIZING PLAYER PROP ODDS DATAFRAME AND LIST OF DICTIONARIES AND REPLACE THE NAMES OF THE HOME TEAM, AWAY TEAM AND PLAYERS
                        extracted_odds_df = extracted_odds['odds_df_updated']
                        extracted_odds_df['selected_player'] = extracted_odds_df['selected_player'].replace(player_names_replacement_dict)
                        extracted_odds_df['home_team'] = extracted_odds_df['home_team'].replace(teams_names_replacement_dict)
                        extracted_odds_df['away_team'] = extracted_odds_df['away_team'].replace(teams_names_replacement_dict)

                        extracted_odds_list = extracted_odds['odds_data_list']   
                  
                        #RENAME THE PLAYER NAMES IN THE DICTIONARY TO MATCH THE SPORTSDATAVERSE DATA
                        extracted_odds_list = replace_list_dict_names(data_list=extracted_odds_list, 
                                                                      selected_player_key='selected_player', 
                                                                      replace_dict=player_names_replacement_dict)    

                        #RENAME THE TEAM NAMES IN THE DICTIONARY TO MATCH THE SPORTSDATAVERSE DATA (HOME TEAM)
                        extracted_odds_list = replace_list_dict_names(data_list=extracted_odds_list, 
                                                                      selected_player_key='home_team', 
                                                                      replace_dict=teams_names_replacement_dict) 
                  
                        #RENAME THE TEAM NAMES IN THE DICTIONARY TO MATCH THE SPORTSDATAVERSE DATA (AWAY TEAM)
                        extracted_odds_list = replace_list_dict_names(data_list=extracted_odds_list, 
                                                                      selected_player_key='away_team', 
                                                                      replace_dict=teams_names_replacement_dict) 

                        #OBTAIN THE LIST OF PLAYERS FROM THE EXTRACTED ODDS
                        players_odds_names_list = list(set([name['selected_player'] for name in extracted_odds_list]))
                  
                        ##############################################################################################
                        #AUTOMATED INPUTS #2
                        ##############################################################################################

                        #CHECK IF THERE ARE EVEN ODDS AVAILABLE
                        if not extracted_odds_df.empty:  
                                pass
                        
                        #IF THERE IS AN EMPTY DATAFRAME
                        else:
                                st.warning('No Odds Available')
                                st.stop()   
                                
                        with col1:
                                #BOOKMAKER SELECTION
                                bookmaker_list = extracted_odds_df['bookmaker'].drop_duplicates().tolist()
                                selected_bookmaker = st.selectbox('Select Bookmaker', bookmaker_list, on_change=reset_players_page_number)
                                
                                #BOOKMAKER GAMES
                                bookmaker_odds_df = extracted_odds_df[extracted_odds_df['bookmaker'] == selected_bookmaker].copy()
                                bookmaker_odds_list = [odds for odds in extracted_odds_list if odds['bookmaker'] == selected_bookmaker] 

                                #GAMES LIST - MATCH KEY TO LIST OF DICTIONARIES
                                for game in bookmaker_odds_list:
                                        game['match'] = f"{game['away_team']} at {game['home_team']}"

                                #GAMES LIST - MATCH COLUMN TO DATAFRAME
                                bookmaker_odds_df['match'] = bookmaker_odds_df.apply(lambda row: f"{row['away_team']} at {row['home_team']}", axis=1)

                                #GAME SELECTION - DROP DUPLICATES
                                match_unique_games = bookmaker_odds_df['match'].drop_duplicates().tolist()

                                if summary_toggle:
                                        bookmaker_odds_list_summary = bookmaker_odds_df.to_dict(orient='records')

                                else:
                                        match_selected_game = st.selectbox('Select Game', match_unique_games)
                                        match_odds_df = bookmaker_odds_df[bookmaker_odds_df['match'] == match_selected_game].copy()
                                        match_odds_list = [game for game in bookmaker_odds_list if game['match'] == match_selected_game]    
                            
                        with col2:            
                                #BANKROLL SIZE FOR OPTIMAL BETTING SIZE - PARTIAL KELLY CRITERION
                                bankroll = float(st.number_input("Bankroll", value=bankroll_lever))          

                        ##############################################################################################
                        #CALCULATE START & END INDICES FOR CURRENT PAGE & ROWS TO DISPLAY PER PAGE
                        ##############################################################################################

                        if summary_toggle:
                                odds_df_updated = bookmaker_odds_df
                                player_prop_calculation_odds_list = bookmaker_odds_list_summary
                                
                        else:
                                #NUMBER OF ROWS TO DISPLAY PER PAGE
                                rows_per_page = 10
        
                                #INITIALIZE THE PAGE NUMBER FOR SESSION STATES
                                start_index = (st.session_state.players_page_number - 1) * rows_per_page
                                end_index = start_index + rows_per_page
        
                                #CHECK FOR END_INDEX AND START_INDEX AND MATCH_ODDS_LIST
                                if end_index > len(match_odds_list):
                                        end_index = len(match_odds_list)
        
                                if start_index < 0:
                                        start_index = 0
                        
                                #ENSURE INDICES ARE WITHIN THE BOUNDS OF THE DATAFRAME & THE LIST
                                odds_df_updated = match_odds_df.iloc[start_index:end_index]
                                player_prop_calculation_odds_list = match_odds_list[start_index:end_index]
                
                ######################################################################################################
                #MANUAL REMAINING INPUTS - CALCULATIONS
                ###################################################################################################### 

                else:
                        #INITIALIZE AN EMPTY LIST AND DICTIONARY OF PLAYER PROPS TO WORK FROM
                        player_prop_calculation_odds_list = []
                        
                        with col1:
                                #ODDS TYPE
                                odds = st.selectbox("Odds Type", ['American', 'Decimal'])
                                
                                #SELECTED PLAYER - OBTAIN ONLY GAMES THE PLAYER PLAYED
                                selected_player = st.selectbox('Select Player', players_list)
                                selected_player_stats_df = players_stats[players_stats['Player'] == selected_player]
                                selected_player_stats_df = selected_player_stats_df[selected_player_stats_df['Did_Not_Play'] != True]
                                
                                #PROP LINES
                                try:
                                        selected_props = float(st.text_input("Player Prop Line", value="10"))
                                except:
                                        st.error('Player Prop Inputted Invalid')
        
                        with col2:   
                                #BANKROLL SIZE FOR optimal BETTING SIZE - PARTIAL KELLY CRITERION
                                bankroll = float(st.number_input("Bankroll", value=bankroll_lever))
        
                                #TRY/EXCEPT - ERROR IF PLAYER IS NO LONGER ACTIVE
                                try:
                                        #FINDING THE LATEST GAME DATE AND ROW
                                        latest_game_date = selected_player_stats_df['Game_Date'].max()
                                        latest_game_row = selected_player_stats_df[selected_player_stats_df['Game_Date'] == latest_game_date]
                                        team = latest_game_row['Team_Name'].iloc[0]
                                except IndexError as e:
                                        st.warning('Player Not Active')
                                        st.stop()
                                
                                st.write("Team")
                                st.write(team) 
        
                                #OPPONENT
                                opponent = st.selectbox("Opponent", teams_list)
                                
                                #HOME OR AWAY TEAM
                                home_or_away = st.selectbox("Home or Away", ['Home', 'Away'])
                                if home_or_away == 'Home':
                                        home_team = team
                                        away_team = opponent
                                elif home_or_away == 'Away':
                                        home_team = opponent
                                        away_team = team
        
                                #WARNING TAGS
                                #TOTAL GAMES PLAYED < 15
                                if len(selected_player_stats_df) < 15:
                                        st.warning('Player has played < 15 games.')
        
                                #INJURY REPORT
                                if not injury_report.empty:
                                        
                                        #INJURY TAG                        
                                        injury_tag = search_and_return(df = injury_report, 
                                                                       search_column = 'Player',
                                                                       search_value = selected_player,
                                                                       return_column = 'Status'
                                                                      )
                                        if injury_tag is not None:
                                                st.warning(f'Injury: {injury_tag}')
                
                                        else:
                                                st.info(f'Injury: {injury_tag}')
                        
                        #ODDS SELECTION
                        if odds == "American":
                                with col1:
                                        over_line = int(st.number_input("Over Odds", value=100))
                                        under_line = int(st.number_input("Under Odds", value=100))
                                
                        elif odds == "Decimal":
                                with col1:
                                        over_line = float(st.number_input("Over Odds", value=1.1))
                                        under_line = float(st.number_input("Under Odds", value=2.1))

                        #INJURY REPORT - IF PLAYER SELECTED HAS AN INJURY, STOP RUNNING 
                        if not injury_report.empty:
                                if injury_tag is not None:
                                        st.stop()
                        
                        #ZIP THE FUNCTIONS INTO A DICTIONARY
                        player_prop_calculation_odds_dict = {'odds_selection': odds,
                                                             'player_prop': player_prop,
                                                             'selected_player': selected_player,
                                                             'selected_player_stats_df': selected_player_stats_df,
                                                             'selected_props': selected_props,
                                                             'num_simulations': num_simulations,
                                                             'bankroll': bankroll,
                                                             'home_team': home_team,
                                                             'home_or_away': home_or_away,
                                                             'away_team': away_team,
                                                             'over_line': over_line,
                                                             'under_line': under_line
                                                            }
                  
                        #APPEND THE DICTIONARY TO THE LIST 
                        player_prop_calculation_odds_list.append(player_prop_calculation_odds_dict)

        ######################################################################################################
        #ITERATION OVER THE PLAYER_PROP_CALCULATION_ODDS_LIST TO EXTRACT ODDS & CALCULATE
        ###################################################################################################### 

        #SUMMARY TOGGLE LIVE
        #IF THE PLAYERS RESULTS/AUTO ODDS/PROP BET/BOOKMAKER FROM THE CURRENT SESSION STATE ARE NOT NONE, THEN RETURN RESULTS
        if (auto_odds and
            summary_toggle and
            st.session_state.players_bet_results is not None and
            st.session_state.players_bet_results and
            st.session_state.player_prop_session == player_prop and
            st.session_state.simulations == num_simulations and
            st.session_state.players_summary_toggle == summary_toggle and
            st.session_state.players_bankroll == bankroll and
            st.session_state.bookmaker == selected_bookmaker):
                
                player_prop_calculation_results = st.session_state.players_bet_results
                error_logs = st.session_state.players_error_logs    

        #SUMMARY TOGGLE NOT LIVE
        #IF THE PLAYERS RESULTS/AUTO ODDS/PROP BET/BOOKMAKER FROM THE CURRENT SESSION STATE ARE NOT NONE, THEN RETURN RESULTS
        elif (auto_odds and
              not summary_toggle and
              st.session_state.players_bet_results is not None and
              st.session_state.players_bet_results and
              st.session_state.player_prop_session == player_prop and
              st.session_state.simulations == num_simulations and
              st.session_state.selected_game == match_selected_game and
              st.session_state.players_bankroll == bankroll and
              st.session_state.bookmaker == selected_bookmaker):
                
                player_prop_calculation_results = st.session_state.players_bet_results
                error_logs = st.session_state.players_error_logs    
        
        #ELSE RERUN THE CODE
        else:
          
                with progress_col[0]:
                        player_prop_progress_bar = st.progress(0, 'Calculating EV')
                        player_prop_progress_placeholder = st.empty()
        
                #INITIALIZE AN EMPTY LIST TO STORE THE EXPECTED VALUES
                player_prop_calculation_results = []
                error_logs = []
        
                #ITERATE OVER THE PLAYER_PROP_CALCULATION_ODDS_LIST TO PERFORM CALCULATIONS
                for idx, player_prop_dict in enumerate(player_prop_calculation_odds_list):
                            
                        ######################################################################################################
                        #INITIATE TRY/EXCEPT STATEMENT TO HANDLE INCORRECTLY NAMED INDIVIDUALS
                        ###################################################################################################### 
        
                        try:
                                        
                                selected_player = player_prop_dict['selected_player']  
                                player_prop = player_prop_dict['player_prop']
                                selected_props = player_prop_dict['selected_props']
                                home_team = player_prop_dict['home_team']
                                away_team = player_prop_dict['away_team']
                                over_line = player_prop_dict['over_line']
                                under_line = player_prop_dict['under_line']
                
                                if auto_odds:
                                        selected_player_stats_df = players_stats[players_stats['Player'] == selected_player]
        
                                        #FINDING THE LATEST GAME DATE AND ROW
                                        latest_game_date = selected_player_stats_df['Game_Date'].max()
                                        latest_game_row = selected_player_stats_df[selected_player_stats_df['Game_Date'] == latest_game_date]
                                        team = latest_game_row['Team_Name'].iloc[0]
        
                                        #ADDING WARNING TAGS FOR PLAYERS
                                        current_team_player_stats_df = selected_player_stats_df[selected_player_stats_df['Team_Name'] == team]
                                        
                                        if len(selected_player_stats_df) < 15:
                                                warning_tag = '< 15 Games Played Total'
        
                                        elif len(selected_player_stats_df) >= 15 and len(current_team_player_stats_df) < 15:
                                                warning_tag = 'Recently Traded'
        
                                        else:
                                                warning_tag = None
        
                                        #DEFINING ADDITIONAL VARIABLES
                                        bookmaker = player_prop_dict['bookmaker']
                                        odds = 'Decimal'
                                        game_date = player_prop_dict['game_date']
                
                                        #SEARCHING FOR HOME OR AWAY TEAM
                                        home_or_away_search = odds_df_updated[(odds_df_updated['home_team'] == team) &
                                                                              (odds_df_updated['selected_player'] == selected_player) &
                                                                              (odds_df_updated['game_date'] == game_date)]
                
                                        #BOOLEAN SEARCH FOR IF HOME IF DATAFRAME IS NOT EMPTY AND AWAY IF THE DATAFRAME IS EMPTY
                                        if not home_or_away_search.empty:
                                                home_or_away = 'Home'
                                        else:
                                                home_or_away = 'Away'
                                        
                                else:
                                        selected_player_stats_df = player_prop_dict['selected_player_stats_df']                        
                                        odds = player_prop_dict['odds_selection']
                                        bankroll = player_prop_dict['bankroll']
                                        num_simulations = player_prop_dict['num_simulations']   
                                        home_or_away = player_prop_dict['home_or_away']
                                        game_date = today  
                                
                                ######################################################################################################
                                #BOX SCORES CALCULATION
                                ######################################################################################################       
                                        
                                #RUNNING THE SCORES SIMULATION FUNCTION AND 
                                scores_simulation_dict = scores_simulation(#AVERAGES
                                                                           avg_away_def=avg_away_def,
                                                                           avg_home_def=avg_home_def,
                                                                           avg_away_off=avg_away_off,
                                                                           avg_home_off=avg_home_off,
                                                        
                                                                           #GAMELOGS
                                                                           df_home_def=df_home_def,
                                                                           df_away_def=df_away_def,
                                                                           df_home_off=df_home_off,
                                                                           df_away_off=df_away_off,
                                                        
                                                                           #INPUTS
                                                                           num_simulations=num_simulations,
                                                                           home_team=home_team,
                                                                           away_team=away_team,
                                                        
                                                                           #LEVERS
                                                                           adj_ob_tips=adj_ob_tips,
                                                                           adj_ft_poss=adj_ft_poss,
                                                                           )
                        
                                #OFFENSIVE & DEFENSIVE EFFICIENCY
                                offensive_efficiency = scores_simulation_dict['offensive_efficiency']
                                defensive_efficiency = scores_simulation_dict['defensive_efficiency']
                        
                                #HOME TOTAL POINTS ARRAY ACROSS SIMULATIONS AND AWAY TOTAL POINTS ARRAY ACROSS SIMULATIONS
                                home_total_pts_array = scores_simulation_dict['home_total_pts_array']
                                away_total_pts_array = scores_simulation_dict['away_total_pts_array']
                        
                                #SIMULATION DATAFRAME
                                simulation_df = scores_simulation_dict['simulation_df']
                        
                                #SPREAD AND AVERAGE SPREAD OF SCORES
                                spread = scores_simulation_dict['spread']
                                average_spread = scores_simulation_dict['average_spread']
                                
                                #HOME WINS AND AWAY WINS
                                home_wins_count = scores_simulation_dict['home_wins_count']
                                away_wins_count = scores_simulation_dict['away_wins_count']
                        
                                #AVERAGE HOME AND AWAY POINTS
                                average_home_pts = scores_simulation_dict['average_home_pts']
                                average_away_pts = scores_simulation_dict['average_away_pts']
                        
                                #AVERAGE HOME AND AWAY DIAMETRIC OFFENSIVE EFFICIENCY
                                average_home_diametric_off_efficiency = scores_simulation_dict['average_home_diametric_off_efficiency']
                                average_away_diametric_off_efficiency = scores_simulation_dict['average_away_diametric_off_efficiency']
                        
                                #AVERAGE LEAGUE PER POSSESSION OFFENSIVE AND DEFENSIVE STATISTICS 
                                avg_home_off_adj = scores_simulation_dict['avg_home_off_adj']
                                avg_home_def_adj = scores_simulation_dict['avg_home_def_adj']
                                avg_away_off_adj = scores_simulation_dict['avg_away_off_adj']
                                avg_away_def_adj = scores_simulation_dict['avg_away_def_adj']
                                
                                #DEFINING VARIABLES FROM FUNCTION FOR REMAINING CALCULATION
                                home_team_off_gamelog_adj = scores_simulation_dict['home_team_off_gamelog_adj']
                                home_team_def_gamelog_adj = scores_simulation_dict['home_team_def_gamelog_adj']
                                away_team_off_gamelog_adj = scores_simulation_dict['away_team_off_gamelog_adj']
                                away_team_def_gamelog_adj = scores_simulation_dict['away_team_def_gamelog_adj']
                        
                                ######################################################################################################
                                #PACE & MINUTES PLAYED - DEFINED VARIABLES
                                ######################################################################################################   
                               
                                #LEAGUE AVERAGE PACE - OFFENSE & DEFENSE
                                avg_home_off_pace = avg_home_off_adj['Possessions'].median()
                                avg_home_def_pace = avg_home_def_adj['Possessions'].median()                 
                                avg_away_off_pace = avg_away_off_adj['Possessions'].median()
                                avg_away_def_pace = avg_away_def_adj['Possessions'].median()
                                
                                ######################################################################################################
                                #INJURIES - DEFINED VARIABLES
                                ###################################################################################################### 
                        
                                if not injury_report.empty:

                                        #REMOVE THE PLAYERS IN THE INJURY DATAFRAME IF ODDS ARE PROVIDED FOR THOSE PLAYERS
                                        if auto_odds:
                                                injury_report = injury_report[~injury_report['Player'].isin(players_odds_names_list)]
                                        
                                        #OBTAIN THE POSITIONS FOR ALL PLAYERS
                                        player_positions = players_stats[['Player', 'Position']].drop_duplicates()
                                  
                                        #INJURY REPORT - HOME & AWAY TEAMS
                                        home_injury_report = injury_report[injury_report['Team'] == home_team] 
                                        home_injury_report.rename(columns={'Name': 'Player'}, inplace=True)
                                  
                                        away_injury_report = injury_report[injury_report['Team'] == away_team]
                                        away_injury_report.rename(columns={'Name': 'Player'}, inplace=True)

                                        ######################################################################################################
                                        #HOME AVERAGE STATS BY PLAYER
                                        ######################################################################################################
                                  
                                        #OBTAIN LATEST ROSTER & GAMELOGS FOR PLAYERS FROM HOME TEAM
                                        home_players_gamelog_full_season = players_stats[players_stats['Team_Name'] == home_team]
                                        home_latest_game_date = home_players_gamelog_full_season['Game_Date'].max()
                                        home_latest_roster_df = home_players_gamelog_full_season[home_players_gamelog_full_season['Game_Date'] == home_latest_game_date]
                                        home_latest_roster = home_latest_roster_df['Player'].unique().tolist()
                                        home_players_gamelog = players_stats[players_stats['Player'].isin(home_latest_roster)]

                                        #CALCULATE THE AVERAGE STATS FOR PLAYERS
                                        home_stats_to_avg = home_players_gamelog[relevant_columns] 
                                        home_avg_stats_by_player_without_position = home_stats_to_avg.groupby('Player', as_index=False)[relevant_stats].mean() 
                                  
                                        #MERGE THE PLAYER POSITION BACK IN - HOME PLAYERS
                                        home_avg_stats_by_player = home_avg_stats_by_player_without_position.merge(player_positions, on='Player', how='left')

                                        ######################################################################################################
                                        #AWAY AVERAGE STATS BY PLAYER
                                        ######################################################################################################
                                        
                                        #OBTAIN LATEST ROSTER & GAMELOGS FOR PLAYERS FROM AWAY TEAM
                                        away_players_gamelog_full_season = players_stats[players_stats['Team_Name'] == away_team]
                                        away_latest_game_date = away_players_gamelog_full_season['Game_Date'].max()
                                        away_latest_roster_df = away_players_gamelog_full_season[away_players_gamelog_full_season['Game_Date'] == away_latest_game_date]
                                        away_latest_roster = away_latest_roster_df['Player'].unique().tolist()
                                        away_players_gamelog = players_stats[players_stats['Player'].isin(away_latest_roster)]

                                        #CALCULATE THE AVERAGE STATS FOR PLAYERS
                                        away_stats_to_avg = away_players_gamelog[relevant_columns] 
                                        away_avg_stats_by_player_without_position = away_stats_to_avg.groupby('Player', as_index=False)[relevant_stats].mean()                                                 

                                        #MERGE THE PLAYER POSITION BACK IN - AWAY PLAYERS
                                        away_avg_stats_by_player = away_avg_stats_by_player_without_position.merge(player_positions, on='Player', how='left')
                                        
                                        #LIST OF INJURED PLAYERS
                                        home_injured_list = home_injury_report['Player'].tolist()
                                        away_injured_list = away_injury_report['Player'].tolist()
                                        
                                        #REDISTRIBUTE INJURY STATISTICS FOR PLAYERS - HOME & AWAY
                                        home_roster_injuries = redistribute_stats(injury_df=home_avg_stats_by_player,
                                                                                  relevant_stats=relevant_stats,
                                                                                  player_column='Player',
                                                                                  general_pos_column='Position',
                                                                                  stat_weights=stat_pos_weights,
                                                                                  injured_players=home_injured_list
                                                                                 )
                                
                                        away_roster_injuries = redistribute_stats(injury_df=away_avg_stats_by_player,
                                                                                  relevant_stats=relevant_stats,
                                                                                  player_column='Player',
                                                                                  general_pos_column='Position',
                                                                                  stat_weights=stat_pos_weights,
                                                                                  injured_players=away_injured_list
                                                                                 )
                        
                                        #SETTING THE PLAYER ROSTER FOR INJURIES
                                        if team == home_team:
                                                player_injury_df = home_roster_injuries
                                
                                        elif team == away_team:
                                                player_injury_df = away_roster_injuries
                        
                                else:
                                        player_injury_df = injury_report
                                
                                ######################################################################################################
                                #PLAYER PROP - CALCULATION
                                ###################################################################################################### 
        
                                try:
                                        #PLAYER PROP PASSED AS A VARIABLE
                                        result = player_prop_calculation(#PLAYER & INJURY DATAFRAMES
                                                                         selected_player_stats_df=selected_player_stats_df,
                                                                         injury_df=player_injury_df,
                                                                         avg_home_off_adj=avg_home_off_adj,
                                                                         avg_home_def_adj=avg_home_def_adj,
                                                                         avg_away_off_adj=avg_away_off_adj,
                                                                         avg_away_def_adj=avg_away_def_adj,
                                
                                                                         #SCORES SIMULATION ARRAYS
                                                                         home_total_pts_array=home_total_pts_array,
                                                                         away_total_pts_array=away_total_pts_array,   
                                
                                                                         #INPUTS
                                                                         home_or_away=home_or_away, 
                                                                         home_team=home_team,
                                                                         away_team=away_team,
                                                                         num_simulations=num_simulations, 
                                                                         stat=player_prop,
                                                                         selected_player=selected_player,
                                                                         selected_props=selected_props,
                
                                                                         #LEVERS
                                                                         base_alpha=base_alpha,
                                                                         league_avg_per=league_avg_per,    
                                                                         decay_factor=decay_factor,
                                                                         min_alpha=min_alpha,
                                                                         max_alpha=max_alpha,
                                                                         last_three_weighting=last_three_weighting,
                                                                         injury_weighting=injury_weighting,
                                                                         game_density_factor_threshold=game_density_factor_threshold,
                                                                         fatigue_effects=fatigue_effects,
                                                                         min_threshold_30=min_threshold_30,
                                                                         min_ranges=min_ranges,
                                                                         min_adj=min_adj,
                                                                         rolling_games=rolling_games,
                                                                         teams_stat_factor=teams_stat_factor,
                                                                         max_team_factor=max_team_factor,
                                                                         min_team_factor=min_team_factor
                                                                         )
        
                                except (NameError, ValueError) as e:
                                  
                                        #TRADED PLAYER ERROR
                                        error_logs.append(f'{selected_player} Recently Traded or Injured/DTD - {away_team} @ {home_team}')
                                                
                                        #SHOW PROGRESS COMPLETED
                                        player_prop_progress_bar.progress((idx + 1) / len(player_prop_calculation_odds_list))
                                        
                                        continue
                                
                                count_above_threshold = result['count_above_threshold']
                                count_below_threshold = result['count_below_threshold']
                                stat_mean = result['stat_mean']
                                min_mean = result['min_mean']
                                final_game_simulation_array = result['final_game_simulation_array']
                                pace_adj_array = result['pace_adj_array']
                                player_stats = result['player_stats']    
                                team_pace = result['team_pace']
                                unadj_per = result['unadj_per']
                                league_adj_per = result['league_adj_per']
                                calculated_alpha = result['calculated_alpha']
                                
                                ######################################################################################################
                                #EXPECTED VALUE (EV) / KELLY CRITERION - CALCULATIONS
                                ######################################################################################################                         
                                
                                #EXPECTED VALUE (EV) CALCULATIONS
                                over_per = count_above_threshold / num_simulations
                                under_per = count_below_threshold / num_simulations
                                     
                                #EXPECTED VALUE OF BETS - CONVERTING OVER ODDS
                                if odds == "American":
                                        if over_line > 0:
                                                ol_decimal_odds = (over_line/100)+1
                                        elif over_line < 0:
                                                ol_decimal_odds = (100/abs(over_line))+1
                                        else:
                                                st.error('Odds Invalid')
                                
                                elif odds == "Decimal":
                                        ol_decimal_odds = over_line
        
                                #KELLY CRITERION OVER - TRY/EXCEPT STATEMENT
                                try:                        
                                        #KELLY CRITERION/EXPECTED VALUE & OPTIMAL OVER BET SIZE - OVER ODDS
                                        kelly_criterion_over = ((ol_decimal_odds - 1) * over_per - (1 - over_per)) / (ol_decimal_odds - 1)
                                        over_expected_value = (over_per * ol_decimal_odds) - (under_per)
        
                                        #CALCULATE OPTIMAL BET SIZE - ONLY IF EV AND KELLY CRITERION ARE POSITIVE
                                        if over_expected_value > 0 and kelly_criterion_over > 0:
                                                optimal_over_kelly = partial_kelly_factor * kelly_criterion_over * bankroll
                                        else:
                                                optimal_over_kelly = 0
        
        
                                #IN CASES WHERE THE LINES RETURNED ARE NONE TYPE
                                except (TypeError, ZeroDivisionError):
                                        kelly_criterion_over = None
                                        over_expected_value = 0
                                        optimal_over_kelly = 0
                                
                                #EXPECTED VALUE OF BETS - CONVERTING UNDER ODDS
                                if odds == "American":
                                        if under_line > 0:
                                                ul_decimal_odds = (under_line/100)+1
                                        elif under_line < 0:
                                                ul_decimal_odds = (100/abs(under_line))+1
                                        else:
                                                st.error('Odds Invalid')
                                
                                elif odds == "Decimal":
                                        ul_decimal_odds = under_line
                                        
                                #KELLY CRITERION UNDER - TRY/EXCEPT STATEMENT
                                try:
                                        #KELLY CRITERION
                                        kelly_criterion_under = ((ul_decimal_odds - 1) * under_per - (1 - under_per)) / (ul_decimal_odds - 1)
                                        under_expected_value = (under_per * ul_decimal_odds) - (over_per)
        
                                        #CALCULATE OPTIMAL BET SIZE - ONLY IF EV AND KELLY CRITERION ARE POSITIVE
                                        if under_expected_value > 0 and kelly_criterion_under > 0:
                                                optimal_under_kelly = partial_kelly_factor * kelly_criterion_under * bankroll
                                        else:
                                                optimal_under_kelly = 0
        
                                #IN CASES WHERE THE LINES RETURNED ARE NONE TYPE
                                except (TypeError, ZeroDivisionError):
                                        kelly_under_over = None
                                        under_expected_value = 0
                                        optimal_under_kelly = 0                        
                
                                ######################################################################################################
                                #RESULTS DICTIONARY - CONSOLIDATION
                                ###################################################################################################### 
                                
                                if auto_odds:
                                        player_results_dict = {                                   
                                                                #SELECTED PLAYER & PROPS
                                                               'selected_player': selected_player,
                                                               'player_prop': player_prop,
                                                               'selected_props': selected_props,
                                                               'game_date': game_date,
                                                               'bookmaker': bookmaker,
                                                               'over_line': over_line,
                                                               'under_line': under_line,
        
                                                               #HOME & AWAY TEAM
                                                               'home_team': home_team,
                                                               'away_team': away_team,
                                                               'home_injury_report': home_injury_report,
                                                               'away_injury_report': away_injury_report,
                                                
                                                               #EXPECTED VALUE RESULTS
                                                               'over_expected_value': over_expected_value,
                                                               'under_expected_value': under_expected_value,
                        
                                                               #KELLY CRITERION RESULTS
                                                               'optimal_over_kelly': optimal_over_kelly,
                                                               'optimal_under_kelly': optimal_under_kelly,
                        
                                                               #MEDIAN STATS
                                                               'stat_mean': stat_mean,
                                                               'min_mean': min_mean, 
        
                                                               #WARNING TAGS
                                                               'warning_tag': warning_tag                                                        
                                                                }                                                
                                
                                        #APPEND THE DICTIONARY TO THE LIST            
                                        player_prop_calculation_results.append(player_results_dict)               
                                        
                        
                        except (TypeError, IndexError) as e:
                          
                                if isinstance(e, IndexError):
                                        error_logs.append(f'Name Error for {selected_player} - {away_team} @ {home_team} per Odds API - Update')
                                        continue
                     
                                elif isinstance(e, TypeError):
                                        error_logs.append(f'N/A Stats Error for {selected_player} - {away_team} @ {home_team}')
                                        continue
                        
                        #SHOW PROGRESS COMPLETED
                        player_prop_progress_bar.progress((idx + 1) / len(player_prop_calculation_odds_list))
                        player_prop_progress_placeholder.write(f'{idx + 1} of {len(player_prop_calculation_odds_list)}')
        
                #RESET THE PROGRESS BAR WHEN COMPLETED
                player_prop_progress_bar.empty()
                player_prop_progress_placeholder.empty()

                st.session_state.players_bet_results = player_prop_calculation_results
                st.session_state.players_error_logs = error_logs
                st.session_state.players_bankroll = bankroll
                st.session_state.player_prop_session = player_prop
                st.session_state.simulations = num_simulations
                
                if auto_odds:
                        st.session_state.bookmaker = selected_bookmaker
                        st.session_state.players_summary_toggle = summary_toggle  

                        if not summary_toggle:
                                st.session_state.selected_game = match_selected_game

        ######################################################################################################  
        #RESULTS - AUTOMATED ODDS
        ######################################################################################################  
  
        if auto_odds:
                
                #DISPLAY THE ERROR LOGS
                if error_logs:
                        with st.expander('Error Logs'):
                                #LISTING OUT THE ODDS PLAYERS NAMES FOR EASY FIX AND CORRECTION
                                st.markdown(f'**Player Names from Database**')
                                players_names_df = pd.DataFrame(players_stats['Player'].unique(), columns=['Player'])
                                st.dataframe(players_names_df)

                                st.divider()
                          
                                for error in error_logs:
                                        st.warning(error)          
                                        
                #INJURY REPORT FOR REFERENCE
                with st.expander('Injuries'):
                        if summary_toggle:                                
                                injury_report_splice = injury_report[['Player', 'Team', 'Description', 'Date']]
                                
                                injury_report_splice['Injury Tag'] = extract_delimiter_dataframe(df = injury_report_splice, 
                                                                                                 column_name = 'Description', 
                                                                                                 delimiter = ' -'
                                                                                                 )    

                                injury_report_splice_final = injury_report_splice[['Player', 'Team', 'Injury Tag', 'Date']]
                                
                                st.dataframe(injury_report_splice_final)
                        
                        else:
                                #EXTRACT THE HOME INJURIES FROM RESULTS
                                home_injury_report = player_prop_calculation_results[0]['home_injury_report']                                
                                home_team = player_prop_calculation_results[0]['home_team']
                                st.markdown(f'**{home_team} Injuries**') 

                                #HOME INJURY REPORT EXTRACT INJURY TAG
                                if not home_injury_report.empty:
                                        home_injury_report['Injury Tag'] = extract_delimiter_dataframe(df = home_injury_report, 
                                                                                                       column_name = 'Description', 
                                                                                                       delimiter = ' -'
                                                                                                       )
                                  
                                        home_injury_splice = home_injury_report[['Player', 'Injury Tag', 'Date']]
                                        st.dataframe(home_injury_splice)
                                        
                                else:
                                        st.markdown(f'**No Injuries**')      
                                
                                st.divider()
                                
                                #EXTRACT THE AWAY INJURIES FROM RESULTS                                
                                away_injury_report = player_prop_calculation_results[0]['away_injury_report']                                  
                                away_team = player_prop_calculation_results[0]['away_team']
                                st.markdown(f'**{away_team} Injuries**')
                                
                                #AWAY INJURY REPORT EXTRACT INJURY TAG
                                if not away_injury_report.empty:
                                        away_injury_report['Injury Tag'] = extract_delimiter_dataframe(df = away_injury_report, 
                                                                                                       column_name = 'Description', 
                                                                                                       delimiter = ' -'
                                                                                                       )                                

                                        #AWAY INJURY SPLICE
                                        away_injury_splice = away_injury_report[['Player', 'Injury Tag', 'Date']]
                                        st.dataframe(away_injury_splice)    
                                        
                                else:
                                        st.markdown(f'**No Injuries**')                                          
          
                #RESULTS
                with st.expander('Results'):
                        st.markdown(f'**{selected_bookmaker} Odds**')
                        
                        ######################################################################################
                        #PAGINTATION ADJUSTMENTS
                        ######################################################################################

                        if summary_toggle == False:
                                #DEFINE COLUMNS
                                page_col1, page_col2, page_col3 = st.columns([1, 1, 3])
        
                                #PREVIOUS PAGE BUTTON
                                if st.session_state.players_page_number > 1:
                                        page_col1.button('Previous', key='previous_button', 
                                                         on_click=lambda: st.session_state.update({'players_page_number': st.session_state.players_page_number - 1}))
                                else:
                                        page_col1.button('Previous', disabled=True, key='previous_button_disabled')
        
                                #NEXT PAGE BUTTON
                                if end_index < len(match_odds_list):
                                        page_col2.button('Next', key='next_button',
                                                         on_click=lambda: st.session_state.update({'players_page_number': st.session_state.players_page_number + 1}))
                                else:
                                        page_col2.button('Next', disabled=True, key='next_button_disabled')
                                
                                st.divider()             

                        else:
                                pass
                        
                        for idx, player_data in enumerate(player_prop_calculation_results):
                                with st.container():
                                        
                                        #DEFINE COLUMNS
                                        calculated_data_col, calculated_button_col = st.columns([3, 1])

                                        ######################################################################
                                        #EXTRACTING VARIABLES FROM RESULTS
                                        ######################################################################

                                        #GENERATING A UNIQUE KEY FOR SESSION PLAYER
                                        selected_player = player_data['selected_player']
                                        button_key_over = f'over_button_{selected_player}_{idx}'
                                        button_key_under = f'under_button_{selected_player}_{idx}'
                                            
                                        #SELECTED BASIC VARIABLES
                                        player_prop = player_data['player_prop']
                                        selected_props = player_data['selected_props']
                                        game_date_unadj = player_data['game_date']
                                        home_team = player_data['home_team']
                                        away_team = player_data['away_team']
                                        over_line = player_data['over_line']
                                        under_line = player_data['under_line']
                                        
                                        #EXPECTED VALUE RESULTS
                                        over_expected_value = player_data['over_expected_value']
                                        under_expected_value = player_data['under_expected_value']

                                        #KELLY CRITERION RESULTS
                                        optimal_over_kelly = player_data['optimal_over_kelly']
                                        optimal_under_kelly = player_data['optimal_under_kelly']
                                        
                                        #MEDIAN STATS
                                        stat_mean = player_data['stat_mean']
                                        min_mean = player_data['min_mean']

                                        #EV & KELLY CRITERION - CONDITIONAL FORMATTING FOR THE COLOURS
                                        over_colour = ("green" if over_expected_value > 0 
                                                               and over_expected_value is not None 
                                                               and optimal_over_kelly > 0 
                                                               and optimal_over_kelly is not None
                                                        else "red")
                                        
                                        under_colour = ("green" if under_expected_value > 0 
                                                                and under_expected_value is not None 
                                                                and optimal_under_kelly > 0
                                                                and optimal_under_kelly is not None
                                                         else "red")

                                        #WARNING TAGS
                                        warning_tag = player_data['warning_tag']
                                        
                                        #ADJUSTING GAME_DATE FORMAT TO FIT DATABASE FORMAT & IN EST
                                        game_date_utc = datetime.strptime(game_date_unadj, '%Y-%m-%dT%H:%M:%SZ')
                                        game_date_utc_time = pytz.utc.localize(game_date_utc)
                                        game_date_est = game_date_utc_time.astimezone(est)
                                        game_date = game_date_est.strftime('%Y-%m-%d')

                                        ######################################################################
                                        #DATA COLUMN - DISPLAY PLAYER DATA
                                        ######################################################################
                                        
                                        with calculated_data_col:
                                                st.markdown(f'**{selected_player} | {selected_props} {player_prop}**')
                                                st.markdown(f'**{away_team} @ {home_team} | {game_date}**')

                                                if warning_tag is not None:
                                                        st.warning(warning_tag)

                                                try:                                                
                                                        st.markdown(f'**Over EV (Odds - {over_line}):** **<span style="color:{over_colour};">{round(over_expected_value, 4)}</span>**', 
                                                                            unsafe_allow_html=True)
                                                        st.markdown(f'**Under EV (Odds - {under_line}):** **<span style="color:{under_colour};">{round(under_expected_value, 4)}</span>**', 
                                                                            unsafe_allow_html=True)

                                                        st.markdown(f'**Over Bet Size: {round(optimal_over_kelly, 2)} | Under Bet Size: {round(optimal_under_kelly, 2)}**')

                                                
                                                except (TypeError, ZeroDivisionError):
                                                        st.markdown(f'**Over EV**: {None}')
                                                        st.markdown(f'**Under EV**: {None}')
                                                        st.markdown(f'**Over Bet Size: 0 | Under Bet Size: 0**')
                                                        
                                                st.markdown(f'**{player_prop} Mean: {round(stat_mean, 2)} | Min Mean: {round(min_mean, 2)}**')                                                

                                        ######################################################################
                                        #BUTTON COLUMN - APPEND DATA
                                        ######################################################################
                                        
                                        with calculated_button_col:

                                                ##############################################################################
                                                #HANDLE BUTTON PRESS - OVER
                                                ##############################################################################
                                                
                                                #INITIALIZE OVER BUTTON
                                                if st.button(f'{selected_player} Over {player_prop} {selected_props}', key=button_key_over):
                                                        st.session_state['players_button_press_states'][button_key_over] = True
                                                        
                                                        if ((over_expected_value is not None and over_expected_value < 0) or 
                                                            (optimal_over_kelly is not None and optimal_over_kelly < 0)):
                                                                st.warning(f'{selected_player} Over {player_prop} {selected_props} EV and/or Kelly < 0 - Bet Not Added')
                
                                                        else:
                                                                id = get_max_id(table_name='model_tracker', id_column='ID', engine=engine) + 1
                                                                bet_date = game_date
                                                                prop_category = 'Player Prop'
                                                                player_team = selected_player
                                                                prop_type = player_prop
                                                                prop = selected_props
                                                                over_under = 'Over'
                                                                bet_wager = optimal_over_kelly
                                                                bet_return = None
                                                                result = None
                                                                odds_type = 'Decimal'
                                                                odds = over_line
                                                                calculated_edge = over_expected_value
                                                
                                                                bet_data = {'ID': [id],
                                                                            'Bet_Date': [bet_date],
                                                                            'Prop_Category': [prop_category],
                                                                            'Player_Team': [player_team],
                                                                            'Prop_Type': [prop_type],
                                                                            'Prop': [prop],
                                                                            'Over_Under': [over_under],
                                                                            'Bet_Wager': [bet_wager],
                                                                            'Bet_Return': [bet_return],
                                                                            'Result': [result],
                                                                            'Odds_Type': [odds_type],
                                                                            'Odds': [odds],
                                                                            'Calculated_Edge': [calculated_edge],
                                                                            'League': [nba_ncaab]
                                                                            }
                                                
                                                                bet_df = pd.DataFrame(bet_data)
                                
                                                                append_db_table_rows(new_df=bet_df,
                                                                                     table_name='model_tracker',
                                                                                     key_column_name='ID',
                                                                                     engine=engine)
                                                                
                                                                st.success(f'Added {selected_player} Over {selected_props} {player_prop} Bet')  
                
                                                        #RESET SESSION STATE FOR SUBSEQUENT RUNS
                                                        st.session_state['players_button_press_states'][button_key_over] = False

                                                ##############################################################################
                                                #HANDLE BUTTON PRESS - UNDER
                                                ##############################################################################
                                                
                                                #INITIALIZE UNDER BUTTON
                                                if st.button(f'{selected_player} Under {player_prop} {selected_props}', key=button_key_under):
                                                        st.session_state['players_button_press_states'][button_key_under] = True
                
                                                        if ((under_expected_value is not None and under_expected_value < 0) or
                                                            (optimal_under_kelly is not None and optimal_under_kelly < 0)):
                                                                st.warning(f'{selected_player} Under {player_prop} {selected_props} EV and/or Kelly < 0 - Bet Not Added')
                
                                                        else:
                                                                id = get_max_id(table_name='model_tracker', id_column='ID', engine=engine) + 1
                                                                bet_date = game_date
                                                                prop_category = 'Player Prop'
                                                                player_team = selected_player
                                                                prop_type = player_prop
                                                                prop = selected_props
                                                                over_under = 'Under'
                                                                bet_wager = optimal_under_kelly
                                                                bet_return = None
                                                                result = None
                                                                odds_type = 'Decimal'
                                                                odds = over_line
                                                                calculated_edge = under_expected_value
                                                
                                                                bet_data = {'ID': [id],
                                                                            'Bet_Date': [bet_date],
                                                                            'Prop_Category': [prop_category],
                                                                            'Player_Team': [player_team],
                                                                            'Prop_Type': [prop_type],
                                                                            'Prop': [prop],
                                                                            'Over_Under': [over_under],
                                                                            'Bet_Wager': [bet_wager],
                                                                            'Bet_Return': [bet_return],
                                                                            'Result': [result],
                                                                            'Odds_Type': [odds_type],
                                                                            'Odds': [odds],
                                                                            'Calculated_Edge': [calculated_edge],
                                                                            'League': [nba_ncaab]
                                                                            }
                                                
                                                                bet_df = pd.DataFrame(bet_data)                     
                                
                                                                append_db_table_rows(new_df=bet_df,
                                                                                     table_name='model_tracker',
                                                                                     key_column_name='ID',
                                                                                     engine=engine)
                                                                
                                                                st.success(f'Added {selected_player} Under {selected_props} {player_prop} Bet') 
                
                                                        #RESET SESSION STATE FOR SUBSEQUENT RUNS
                                                        st.session_state['players_button_press_states'][button_key_under] = False

                                st.divider()    

                        if summary_toggle == False:
                                #DISPLAY CURRENT PAGE STATUS
                                if len(match_odds_list) <= rows_per_page:
                                        st.write(f'**Page {st.session_state.players_page_number}**')                                    
                            
                                elif start_index == 0:
                                        st.write('**Page 1**')
                                        
                                elif end_index >= len(match_odds_list):
                                        st.write(f'**Page {st.session_state.players_page_number}**')  
        
                                else:
                                        st.write(f'**Page {st.session_state.players_page_number}**')
                                        
                        else:
                                pass
        
        ######################################################################################################  
        #RESULTS - INDIVIDUAL PLAYER
        ######################################################################################################  

        else:   
                #DISPLAY THE ERROR LOGS
                if error_logs:
                  
                        with st.expander('Error Logs'):
                                for error in error_logs:
                                        st.warning(error)  
                                        
                        st.stop()
          
                with st.expander('Results'):
                        st.markdown('**EV**')
                        
                        #EV & KELLY CRITERION - CONDITIONAL FORMATTING FOR THE COLOURS
                        over_colour = ("green" if over_expected_value > 0 
                                               and over_expected_value is not None 
                                               and optimal_over_kelly > 0 
                                               and optimal_over_kelly is not None
                                        else "red")
                        
                        under_colour = ("green" if under_expected_value > 0 
                                                and under_expected_value is not None 
                                                and optimal_under_kelly > 0
                                                and optimal_under_kelly is not None
                                         else "red")
        
                        #BET COLUMNS
                        bet_col1, bet_col2, bet_col3 = st.columns(3)
        
                        #MARKDOWN EV - OVER
                        with st.container():
                                with bet_col1:
                                        st.markdown(f'**Over EV:** **<span style="color:{over_colour};">{round(over_expected_value, 4)}</span>**', 
                                                    unsafe_allow_html=True)
                
                                with bet_col2:
                                        
                                        ######################################################################################
                                        #BUTTON #4 - ADD OVER TO DATABASE
                                        ######################################################################################
                                        
                                        st.button('Add Over Bet', on_click=append_db_over_bets_button)
                                        
                                        #SESSION STATE
                                        if st.session_state.append_db_over_bets_button_count > 0:
                                                st.session_state.append_db_under_bets_button_count = 0
        
                                                if ((over_expected_value is not None and over_expected_value < 0) or
                                                    (optimal_over_kelly is not None and optimal_over_kelly < 0)):
                                                        st.warning(f'{selected_player} Over {player_prop} {selected_props} EV and/or Kelly < 0 - Bet Not Added')
        
                                                else:
                                                        id = get_max_id(table_name='model_tracker', id_column='ID', engine=engine) + 1
                                                        bet_date = game_date
                                                        prop_category = 'Player Prop'
                                                        player_team = selected_player
                                                        prop_type = player_prop
                                                        prop = selected_props
                                                        over_under = 'Over'
                                                        bet_wager = optimal_over_kelly
                                                        bet_return = None
                                                        result = None
                                                        odds_type = odds
                                                        odds = over_line
                                                        calculated_edge = over_expected_value
                                        
                                                        bet_data = {'ID': [id],
                                                                    'Bet_Date': [bet_date],
                                                                    'Prop_Category': [prop_category],
                                                                    'Player_Team': [player_team],
                                                                    'Prop_Type': [prop_type],
                                                                    'Prop': [prop],
                                                                    'Over_Under': [over_under],
                                                                    'Bet_Wager': [bet_wager],
                                                                    'Bet_Return': [bet_return],
                                                                    'Result': [result],
                                                                    'Odds_Type': [odds_type],
                                                                    'Odds': [odds],
                                                                    'Calculated_Edge': [calculated_edge],
                                                                    'League': [nba_ncaab]
                                                                    }
                                        
                                                        bet_df = pd.DataFrame(bet_data)
                        
                                                        append_db_table_rows(new_df=bet_df,
                                                                             table_name='model_tracker',
                                                                             key_column_name='ID',
                                                                             engine=engine)
                                                        
                                                        with bet_col3:
                                                                st.success(f'Added {selected_player} Over {selected_props} {player_prop} Bet')  
        
                                                #RESET SESSION STATE FOR SUBSEQUENT RUNS
                                                st.session_state.append_db_over_bets_button_count = 0
                                        
                        #MARKDOWN EV - UNDER
                        with st.container():
                                with bet_col1:
                                        st.markdown(f'**Under EV:** **<span style="color:{under_colour};">{round(under_expected_value, 4)}</span>**', 
                                                    unsafe_allow_html=True)
                
                                with bet_col2:
                                        
                                        ######################################################################################
                                        #BUTTON #5 - ADD UNDER TO DATABASE
                                        ######################################################################################
                                        
                                        st.button('Add Under Bet', on_click=append_db_under_bets_button)
                                        
                                        #SESSION STATE
                                        if st.session_state.append_db_under_bets_button_count > 0:
                                                st.session_state.append_db_over_bets_button_count = 0
        
                                                if ((under_expected_value is not None and under_expected_value < 0) or
                                                    (optimal_under_kelly is not None and optimal_under_kelly < 0)):
                                                        st.warning(f'{selected_player} Under {player_prop} {selected_props} EV and/or Kelly < 0 - Bet Not Added')
        
                                                else:
                                                        id = get_max_id(table_name='model_tracker', id_column='ID', engine=engine) + 1
                                                        bet_date = game_date
                                                        prop_category = 'Player Prop'
                                                        player_team = selected_player
                                                        prop_type = player_prop
                                                        prop = selected_props
                                                        over_under = 'Under'
                                                        bet_wager = optimal_under_kelly
                                                        bet_return = None
                                                        result = None
                                                        odds_type = odds
                                                        odds = over_line
                                                        calculated_edge = under_expected_value
                                        
                                                        bet_data = {'ID': [id],
                                                                    'Bet_Date': [bet_date],
                                                                    'Prop_Category': [prop_category],
                                                                    'Player_Team': [player_team],
                                                                    'Prop_Type': [prop_type],
                                                                    'Prop': [prop],
                                                                    'Over_Under': [over_under],
                                                                    'Bet_Wager': [bet_wager], 
                                                                    'Bet_Return': [bet_return],
                                                                    'Result': [result],
                                                                    'Odds_Type': [odds_type],
                                                                    'Odds': [odds],
                                                                    'Calculated_Edge': [calculated_edge],
                                                                    'League': [nba_ncaab]
                                                                    }
                                        
                                                        bet_df = pd.DataFrame(bet_data)                     
                        
                                                        append_db_table_rows(new_df=bet_df,
                                                                             table_name='model_tracker',
                                                                             key_column_name='ID',
                                                                             engine=engine)
                                                        
                                                        with bet_col3:
                                                                st.success(f'Added {selected_player} Under {selected_props} {player_prop} Bet') 
        
                                                #RESET SESSION STATE FOR SUBSEQUENT RUNS
                                                st.session_state.append_db_under_bets_button_count = 0
                        
                        st.divider()
                        
                        st.markdown('**Over/Under %**')
                        st.write(f"Over %: {round(over_per*100,4)}%")
                        st.write(f"Under %: {round(under_per*100,4)}%")
                        st.divider()        
                        
                        st.markdown('**Median Player Props & Minutes**')
                        st.write(f"{player_prop} Mean: {round(stat_mean,4)}")
                        st.write(f"Minutes Mean: {round(min_mean,4)}")
                        st.divider()  
                        
                        st.markdown('**Optimal Bet Size (Partial Kelly Criterion)**')
                        st.write(f"Optimal Bet Size Over: ${round(optimal_over_kelly, 2)}")
                        st.write(f"Optimal Bet Size Under: ${round(optimal_under_kelly, 2)}")
                        st.divider()
                        
                        st.markdown('**Pace**')
                        st.write(f"Team Pace Adjustment: {round(team_pace,4)}")
                        st.write(f"League Avg Home Team Off Pace: {round(avg_home_off_pace,2)}")
                        st.write(f"League Avg Home Team Def Pace: {round(avg_home_def_pace,2)}")
                        st.write(f"League Avg Away Team Off Pace: {round(avg_away_off_pace,2)}") 
                        st.write(f"League Avg Away Team Def Pace: {round(avg_away_def_pace,2)}")
                        st.divider()
        
                        st.markdown('**Player Efficiency Rating (PER)**')
                        st.write(f'Unadjusted PER: {round(unadj_per,4)}')
                        st.write(f'League Average PER: {league_avg_per}')
                        st.write(f'League Adjusted PER: {round(league_adj_per,4)}')
                        st.write(f'Decay Alpha: {round(calculated_alpha,4)}')
                        st.divider()
                        
                        #AVERAGE SPREAD
                        st.markdown('**Average Stats**')
                        st.write(f'{home_team} Projected Points: {round(average_home_pts,2)}')                        
                        st.write(f'{away_team} Projected Points: {round(average_away_pts,2)}')                         
                        st.write(f'Average Spread: {round(average_spread,2)}')
                        st.divider()     
        
                if not injury_report.empty:
                        with st.expander('Injury Report'):
                                st.markdown(f'**{home_team}**')
                                st.dataframe(home_injury_report)
                                st.divider()
                
                                st.markdown(f'**{away_team}**')
                                st.dataframe(away_injury_report)
                
                with st.expander('Player Table'):
                        st.dataframe(player_stats)
                        
                with st.expander('Simulation'):
                        final_adj_stats_df = pd.DataFrame(final_game_simulation_array, columns=[f'{player_prop} Adj', 'Min', f'{player_prop}/Min', 'Home Pts', 'Away Pts'])
                        final_adj_stats_df_sample = final_adj_stats_df.head(100)
                        st.dataframe(final_adj_stats_df_sample)   

