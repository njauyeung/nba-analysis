#LIBRARIES
from creds import *
from datetime import datetime, timedelta
import datetime as dt
from _basic_functions import *
from io import BytesIO
import json
from levers import *
import numpy as np
import pandas as pd
import polars as pl
from _model_functions import *
from names_props_list import *
import random
import re
import requests
from scipy.stats import zscore
import sportsdataverse as sdv
import sqlalchemy
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
import statistics
import streamlit as st
from streamlit_option_menu import option_menu
import time
from unidecode import unidecode
import zipfile

######################################################################################################
#OPTION MENU BAR
######################################################################################################

with st.sidebar:
        option = option_menu(menu_title = None,
        options = ['Research', 'Teams Model', 'NBA Player Props'],
        icons = ['database-fill-gear', 'boxes', 'person'],
        default_index=2)

######################################################################################################
#RESEARCH & TESTING
######################################################################################################

if option == 'Research':       
        ######################################################################################################
        # STREAMLIT BUTTONS
        ######################################################################################################
        
        #INITIALIZE SESSION STATE FOR TRACKING BUTTON CLICKS
        if 'clicked' not in st.session_state:
                st.session_state.clicked = False

        #TREAMLIT BUTTON
        db_test = st.button('Test DB')

        #TOGGLE THE CLICKED BUTTON
        if db_test:
                #TOGGLE THE CLICKED STATE IN THE SESSION STATE
                st.session_state.clicked = True

        #IF THE SESSION STATE IS CLICKED IN
        if st.session_state.clicked:        
                #TESTING DATABASE
                engine = create_engine(db_url)
                
                #TEST QUERY
                query = 'SELECT * FROM test_table;'
        
                #EXECUTE QUERY
                query_result = execute_query(query=query, 
                                             engine=engine)
                st.write(query_result)

        ######################################################################################################
        # SPORTS DATAVERSE BUILDING FUNCTION
        ######################################################################################################        
        
        col1, col2 = st.columns(2)
        with col1:
                '''
                #TEST DATA
                bb_results = get_teams_data(league_selection='nba', season=2025)
                teams_list = bb_results['teams_list'] 
                teams_df = bb_results['teams_df'] 
                gamelogs = bb_results['gamelogs'] 
                boxscores = bb_results['boxscores'] 
                avg_away_def = bb_results['avg_away_def'] 
                avg_home_def = bb_results['avg_home_def'] 
                avg_away_off = bb_results['avg_away_off'] 
                avg_home_off = bb_results['avg_home_off']
                df_home_def = bb_results['df_home_def']
                df_away_def = bb_results['df_away_def']
                df_home_off = bb_results['df_home_off']
                df_away_off = bb_results['df_away_off']
                
                with st.expander('Sportsdataverse Test Dataframes'):
                        st.write('Teams')
                        st.dataframe(teams_df)
        
                        st.write('Gamelogs')
                        st.dataframe(gamelogs)
        
                        st.write('Boxscores')
                        st.dataframe(boxscores)
        
                        st.write('Average Away Defense')
                        st.dataframe(avg_away_def)
        
                        st.write('Average Home Defense')
                        st.dataframe(avg_home_off)
        
                        st.write('Average Home Defense')
                        st.dataframe(avg_home_def)
        
                        st.write('Average Away Offense')
                        st.dataframe(avg_away_off)

                        st.write('Home Offense')
                        st.dataframe(df_home_off)

                        st.write('Home Defense')
                        st.dataframe(df_home_def)

                        st.write('Away Offense')
                        st.dataframe(df_away_off)

                        st.write('Away Defense')
                        st.dataframe(df_away_def)
                '''
                with st.expander('Player Statistics'):
                        #NBA PLAYER STATS
                        player_stats = sdv.nba.load_nba_player_boxscore(seasons=2025, return_as_pandas=True)
                        player_stats = player_stats.drop(columns=player_drop_cols).rename(columns=player_col_headers)
                        st.write('Player Stats:')
                        st.dataframe(player_stats)
        
                        #NBA PLAYERS
                        players = player_stats[['Player_ID', 'Player', 'Position', 'Team_Name', 'Headshot']]
                        players = players.drop_duplicates()
                        st.write('Players:')
                        st.dataframe(players)
                        
                        #def redistribute_stats(injury_df, 
                         #                      relevant_stats,
                          #                     player_column, 
                           #                    general_pos_column,
                            #                   stat_weights,
                             #                  injured_players):                                      
                        #NCAAB PLAYER STATS
                        #player_stats = sdv.mbb.load_mbb_player_boxscore(seasons=season)
                        #st.dataframe(player_stats)     
        
        with col2:
                #UPLOADING FILES
                with st.expander('Original Excel Model Upload Files'):
                        stats_zip = st.file_uploader('NBA Stats ZIP Folder', type='zip')
                        if stats_zip:
                                #EXTRACTING THE CSV FROM THE ZIP FOLDER
                                stats_zip_files = upload_file(stats_zip)
                                stats_zip_file_names = list(stats_zip_files.keys())
                                
                                #ACCESS DATAFRAME BY POSITION
                                injury_report = stats_zip_files[stats_zip_file_names[0]]                 
                                player_stats = stats_zip_files[stats_zip_file_names[1]]
        
                #REPLACEMENT COLUMNS FOR EASE OF USE                
                injury_report = replace_col_names(injury_report, rename_dict)
                player_stats = replace_col_names(player_stats, rename_dict)
                player_stats = replace_names(player_stats, 'Player', names_replacement_dict)
        
                #ADDING INJURY REPORT TAGS
                injury_report['Injury Tag'] = extract_delimiter_dataframe(df = injury_report, 
                                       column_name = 'Description', 
                                       delimiter = ' -'
                                      )
        
                with st.expander('Original Excel Model Dataframes'):
                        st.write('Player Roster')
                        st.dataframe(players_roster)
        
                        st.write('Injury Report')
                        st.dataframe(injury_report)
        
                        st.write('Player Stats')
                        st.dataframe(player_stats)
        
                        st.write('Gamelogs')
                        st.dataframe(gamelog)
        
                        st.write('Average Home Offense')
                        st.dataframe(avg_def)
        
                        st.write('Average Away Offense')
                        st.dataframe(avg_off)

######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################

######################################################################################################
#TEAMS MODEL
######################################################################################################

if option == 'Teams Model':
        st.subheader(option)

        ######################################################################################################
        #DESCRIPTION
        ######################################################################################################
        
        #README
        with st.expander('Description'):
                st.markdown(
                '''
                This app will be used to deploy a Monte Carlo simulation across box scores and spread that a matchup of basketball teams are projected to record. 
                It will simulate the expected result up to a million times based on the given a median of points, standard deviation of points, and pace-adjusted statistics. 
                Subsequently, the app will seek to display the team's pace compared to the league average pace, the median calculated from the simulation, and the simulated spread lines. 
                The simulation will also provide an expected value of both the over/under lines and will apply a partial Kelly criterion for an optimal bet size.
                
                The option will allow the ability to provide American Odds (+100, -110, etc.) or Decimal Odds (1.2, 2.2, etc.)
        
                This app is not intended to be used to make decisions on the projected statistics of the teams, nor is it intended to be used as financial advice.
                '''
                )

        ######################################################################################################
        #UPLOAD FILES
        ######################################################################################################
        
        #UPLOADING FILES
        with st.expander('Upload Files'):
                upload_format = st.toggle(label='Upload Individual .CSV')

                #CSV UPLOAD FORMAT
                if upload_format:
                        injury_report = st.file_uploader('Injury Report', type='csv')                

                        #READ FILE
                        injury_report = upload_file(injury_report)

                else:
                        #ZIP UPLOAD FORMAT
                        stats_zip = st.file_uploader('NBA Stats ZIP Folder', type='zip')
                        if stats_zip:
                                #EXTRACTING THE CSV FROM THE ZIP FOLDER
                                stats_zip_files = upload_file(stats_zip)
                                stats_zip_file_names = list(stats_zip_files.keys())
                                
                                #READ CSV FROM ZIP FILE
                                injury_report = stats_zip_files[stats_zip_file_names[0]]
        
        try:                 
                ######################################################################################################
                #INPUTS
                ######################################################################################################
                
                #INPUTS   
                with st.expander('Inputs'):
                        #NCAAB OR NBA SELECTION               
                        nba_ncaab = st.toggle('NBA or NCAAB')
                
                        #SEASON SELECTION
                        season = st.number_input('Season', value=2025, step=1)

                        #NCAAB - TEAMS DATA SELECTION
                        if nba_ncaab:
                                bb_results = get_teams_data(league_selection='mbb', season=season)

                        #NBA - TEAMS DATA SELECTION
                        else:  
                                bb_results = get_teams_data(league_selection='nba', season=season)        

                        #TEAMS RESULTS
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
                                           
                        col1, col2 = st.columns(2)
                        with col1:
                                #ODDS SELECTION
                                odds = st.selectbox("Odds Type:", ['American', 'Decimal'])  
                                
                                #HOME TEAM
                                home_team = st.selectbox('Home Team:', teams_list)                         
        
                        with col2:
                                #NUMBER OF SIMULATIONS
                                num_simulations = int(st.number_input("Number of Simulations:", min_value=1000, max_value=1000000, value=1000000))
                                
                                #AWAY TEAM
                                away_team = st.selectbox('Away Team:', teams_list, index=1)
                        
                        if odds == "American":
                                with col1:
                                        home_money_line = int(st.number_input(f"Home - {home_team} Odds:", value=100))
                                        cover_spread_line = int(st.number_input(f"Favourite to Cover Spread Odds:", value=-100))
                                        
                                with col2:
                                        away_money_line = int(st.number_input(f"Away - {away_team} Odds:", value=-200))
                                        not_cover_spread_line = int(st.number_input(f"Underdog to Cover Spread Odds:", value=-200))
                                        
                                #SPREAD SELECTION
                                spread_selection = float(st.number_input("Points Spread:", value=1.5))  
        
                        elif odds == "Decimal":
                                with col1:
                                        home_money_line = float(st.number_input(f"Home - {home_team} Odds:", value=1.1))
                                        cover_spread_line = float(st.number_input(f"Favourite to Cover Spread Odds:", value=1.2))
                                        
                                with col2:
                                        away_money_line = float(st.number_input(f"Away - {away_team} Odds:", value=2.1))
                                        not_cover_spread_line = float(st.number_input(f"Underdog to Cover Spread Odds:", value=2.2))
                                        
                                #SPREAD SELECTION
                                spread_selection = float(st.number_input("Points Spread:", value=1.5))  

                        #BANKROLL SIZE FOR OPTIMUM BETTING SIZE - PARTIAL KELLY CRITERION
                        bankroll = float(st.text_input("Bankroll:", value="100"))
                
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
                	if cover_spread_line > 0:
                		cover_spread_decimal_odds = (cover_spread_line/100)+1
                	elif cover_spread_line < 0:
                		cover_spread_decimal_odds = (100/abs(cover_spread_line))+1
                	else:
                		st.error('Odds Invalid')

                        #AWAY SPREAD LINE
                	if not_cover_spread_line > 0:
                		not_cover_spread_decimal_odds = (not_cover_spread_line/100)+1
                	elif not_cover_spread_line < 0:
                		not_cover_spread_decimal_odds = (100/abs(not_cover_spread_line))+1
                	else:
                		st.error('Odds Invalid')

                #DECIMAL ODDS
                elif odds == "Decimal":
                        home_ml_decimal_odds = home_money_line
                        away_ml_decimal_odds = away_money_line
                        cover_spread_decimal_odds = cover_spread_line
                        not_cover_spread_decimal_odds = not_cover_spread_line                               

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
                                                           adj_home_off_eff=adj_home_off_eff,
                                                           adj_away_off_eff=adj_away_off_eff,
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
                
                home_wins_count = scores_simulation_dict['home_wins_count']
                away_wins_count = scores_simulation_dict['away_wins_count']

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

                #SPREAD COVERAGE COUNT
                spread_covered_count = np.sum(spread > spread_selection)
                spread_not_covered_count = np.sum(spread < spread_selection)

                #SPREAD COVERAGE PERCENTAGE                
                spread_covered_per = spread_covered_count / num_simulations
                spread_not_covered_per = spread_not_covered_count / num_simulations
                
                ######################################################################################################
                #EXPECTED VALUE (EV) / KELLY CRITERION - CALCULATION
                ######################################################################################################  
                
                #EXPECTED VALUE OF BETS - Converting Over Odds
                #EXPECTED VALUE MONEYLINE
                home_expected_value = (home_win_per * home_ml_decimal_odds) - (away_win_per)
                away_expected_value = (away_win_per * away_ml_decimal_odds) - (home_win_per)

                #EXPECTED VALUE SPREAD
                spread_covered_expected_value = (spread_covered_per * cover_spread_decimal_odds) - (not_cover_spread_decimal_odds)
                spread_not_covered_expected_value = (spread_not_covered_per * not_cover_spread_decimal_odds) - (cover_spread_decimal_odds)

                #KELLY CRITERION - Divided by 4 For Optimal Betting Size
                home_team_kelly = ((home_ml_decimal_odds * home_win_per - away_win_per) / home_ml_decimal_odds)/4
                away_team_kelly = ((away_ml_decimal_odds * away_win_per - home_win_per) / away_ml_decimal_odds)/4
                cover_spread_kelly = ((cover_spread_decimal_odds * spread_covered_per - spread_not_covered_per) / cover_spread_decimal_odds)/4
                not_cover_spread_kelly = ((not_cover_spread_decimal_odds * spread_not_covered_per - spread_covered_per) / not_cover_spread_decimal_odds)/4
                
                ######################################################################################################
                #RESULTS
                ######################################################################################################  

                #RESULTS
                with st.expander('Results'):
                        st.markdown('**EV: Higher is Better**')                        
                        #EXPECTED VALUE CALCULATION
                        home_colour = "green" if home_expected_value >= 0 else "red"
                        away_colour = "green" if away_expected_value >= 0 else "red"
                        cover_spread_colour = "green" if spread_covered_expected_value >= 0 else "red"
                        not_cover_spread_colour = "green" if spread_not_covered_expected_value >= 0 else "red"                        

                        #MARKDOWN EFFICIENCIES
                        st.markdown(f'{home_team} Money Line EV (Bet +ve Values): <span style="color:{home_colour};">{round(home_expected_value, 6)}</span>', unsafe_allow_html=True)
                        st.markdown(f'{away_team} Money Line EV (Bet +ve Values): <span style="color:{away_colour};">{round(away_expected_value, 6)}</span>', unsafe_allow_html=True)
                        st.markdown(f'Cover Spread EV (Bet +ve Values): <span style="color:{cover_spread_colour};">{round(spread_covered_expected_value, 6)}</span>', unsafe_allow_html=True)                        
                        st.markdown(f'Not Cover Spread EV (Bet +ve Values): <span style="color:{not_cover_spread_colour};">{round(spread_not_covered_expected_value, 6)}</span>', unsafe_allow_html=True)                            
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
                        st.markdown('**Kelly Criterion**')
                        st.write(f'{home_team} Kelly Criterion: ${round(0.2 * home_team_kelly * bankroll, 2)}')
                        st.write(f'{away_team} Kelly Criterion: ${round(0.2 * away_team_kelly * bankroll, 2)}')
                        st.write(f'Cover Spread Kelly Criterion: ${round(0.2 * cover_spread_kelly * bankroll, 2)}')
                        st.write(f'Not Cover Spread Kelly Criterion: ${round(0.2 * not_cover_spread_kelly * bankroll, 2)}')
                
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

        except (AttributeError, NameError) as e:
                 st.warning(f"Please Upload Files")               

######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################

######################################################################################################
#NBA PLAYER PROPS
######################################################################################################

elif option == 'NBA Player Props':
        st.subheader(option)

        ######################################################################################################
        #DESCRIPTION
        ######################################################################################################  
        
        #README
        with st.expander('Description'):
                st.markdown(
                '''
                This app will be used to deploy a Monte Carlo simulation across the different statistics that an NBA player is projected to record during games. 
                It will simulate the expected result up to a million times based on the given median minutes, standard deviation of minutes, and pace-adjusted statistics. 
                Subsequently, the app will seek to display the team's pace compared to the league average pace, the median calculated from the simulation, and the over/under % based on an inputted player prop line. 
                The simulation will also provide an expected value of both the over/under lines and will apply a partial Kelly criterion for an optimal bet size.
                
                The option will allow the ability to provide American Odds (+100, -110, etc.) or Decimal Odds (1.2, 2.2, etc.)
        
                This app is not intended to be used to make decisions on the projected statistics of the players, nor is it intended to be used as financial advice.
                '''
                )

        ######################################################################################################
        #UPLOAD FILES
        ######################################################################################################
        
        #UPLOADING FILES
        with st.expander('Upload Files'):
                upload_format = st.toggle(label='Upload Individual .CSV')
                if upload_format:
                        injury_report = st.file_uploader('Injury Report', type='csv')                
                        player_stats = st.file_uploader("NBA Player Stats", type="csv")                

                        #PLAYER STATS FOR CALCULATION
                        injury_report = upload_file(injury_report)                   
                        player_stats = upload_file(player_stats)

                else:
                        stats_zip = st.file_uploader('NBA Stats ZIP Folder', type='zip')
                        if stats_zip:
                                #EXTRACTING THE CSV FROM THE ZIP FOLDER
                                stats_zip_files = upload_file(stats_zip)
                                stats_zip_file_names = list(stats_zip_files.keys())
                                
                                #ACCESS DATAFRAME BY POSITION
                                injury_report = stats_zip_files[stats_zip_file_names[0]]                
                                player_stats = stats_zip_files[stats_zip_file_names[1]]

        try:
                #REPLACEMENT COLUMNS FOR EASE OF USE                
                injury_report = replace_col_names(injury_report, rename_dict)
                injury_report['Injury Tag'] = extract_delimiter_dataframe(df = injury_report, 
                                       column_name = 'Description', 
                                       delimiter = ' -'
                                      )
                
                ######################################################################################################
                #INPUTS
                ######################################################################################################

                def get_players_data(league_selection, season):
                        #LEAGUE SELECITON
                        if league_selection == 'mbb':
                                player_stats = sdv.mbb.load_mbb_player_boxscore(seasons=season, return_as_pandas=True)
                        elif league_selection == 'nba':
                                player_stats = sdv.nba.load_nba_player_boxscore(seasons=season, return_as_pandas=True)

                        #PLAYER STATS DATAFRAME
                        player_stats.drop(columns=player_drop_cols).rename(columns=player_col_headers)

                        #PLAYERS DATAFRAME
                        players_df = player_stats[['Player_ID', 'Player', 'Position', 'Team_Name', 'Headshot']]
                        players_df = players.drop_duplicates()

                        #PLAYERS LISTING
                        players_list = players.tolist()

                        results_dict = {'player_stats': player_stats,
                                        'players_df': players_df,
                                        'players_list': players_list,
                                        }

                        return results_dict
                        
                
                #INPUTS
                with st.expander('Inputs'): 
                        #NCAAB OR NBA SELECTION               
                        nba_ncaab = st.toggle('NBA or NCAAB')
                
                        #SEASON SELECTION
                        season = st.number_input('Season', value=2025, step=1)

                        #NCAAB - TEAMS DATA SELECTION
                        if nba_ncaab:
                                bb_results = get_teams_data(league_selection='mbb', season=season)
                                bb_players_results = get_players_data(league_selection='mbb', season=season)

                        #NBA - TEAMS DATA SELECTION
                        else:  
                                bb_results = get_teams_data(league_selection='nba', season=season)  
                                bb_players_results = get_players_data(league_seleciton='nba', season=season)

                        #TEAMS RESULTS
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

                        #PLAYERS RESULTS
                        players_stats = bb_players_results['players_stats']
                        players_df = bb_players_results['players_df']
                        players_list = bb_players_results['players_list']
                        
                        #COLUMNS
                        col1, col2 = st.columns(2)
        
                        with col1:
                                #ODDS TYPE
                                odds = st.selectbox("Odds Type:", ['American', 'Decimal'])
                                
                                #PLAYER PROPS SELECTION
                                player_prop = st.selectbox("Player Prop:", props)
                                
                                #SELECTED PLAYER
                                selected_player = st.selectbox('Select Player:', players_list)
                                selected_player_stats_df = player_stats[player_stats['Player'] == selected_player]
        
                                #PROP LINES
                                try:
                                        selected_props = float(st.text_input("Player Prop Line:", value="10"))
                                except:
                                        st.error('Player Prop Inputted Invalid')
        
                        with col2:   
                                #NUMBER OF SIMULATIONS
                                num_simulations = int(st.number_input("Number of Simulations:", min_value=1000, max_value=1000000, value=1000000))

                                #BANKROLL SIZE FOR OPTIMUM BETTING SIZE - PARTIAL KELLY CRITERION
                                bankroll = float(st.text_input("Bankroll:", value="100"))
                                
                                #TEAM
                                team = selected_player_stats_df['Team_Name'].iloc[-1]
                                st.write("Team:")
                                st.write(team) 

                                #OPPONENT
                                opponent = st.selectbox("Opponent:", teams_list)
                                
                                #HOME OR AWAY TEAM
                                home_or_away = st.selectbox("Home or Away:", ['Home', 'Away'])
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

                                #INJURY TAG
                                injury_tag = search_and_return(df = injury_report, 
                                                               search_column = 'Name',
                                                               search_value = selected_player,
                                                               return_column = 'Injury Tag'
                                                              )
                                if injury_tag is not None:
                                        st.warning(f'Injury: {injury_tag}')

                                else:
                                        st.info(f'Injury: {injury_tag}')
                        
                        #ODDS SELECTION
                        if odds == "American":
                                with col1:
                                        over_line = int(st.number_input("Over Odds:", value=100))
                                        under_line = int(st.number_input("Under Odds:", value=100))
                                
                        elif odds == "Decimal":
                                with col1:
                                        over_line = float(st.number_input("Over Odds:", value=1.1))
                                        under_line = float(st.number_input("Under Odds:", value=2.1))
        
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
                                                           adj_home_off_eff=adj_home_off_eff,
                                                           adj_away_off_eff=adj_away_off_eff,
                                                           adj_ob_tips=adj_ob_tips,
                                                           adj_ft_poss=adj_ft_poss,
                                                           )

                #OFFENSIVE & DEFENSIVE EFFICIENCY
                offensive_efficiency = scores_simulation_dict['offensive_efficiency']
                defensive_efficiency = scores_simulation_dict['defensive_efficiency']

                #HOME WINS AND AWAY WINS COUNT FROM TOTAL NUMBER OF SIMULATIONS
                home_wins_count = scores_simulation_dict['home_wins_count']
                away_wins_count = scores_simulation_dict['away_wins_count']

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

                #HOME TEAM - ROSTERS AND INJURY REPORT
                home_roster = players_roster[players_roster['Current Team'] == home_team]
                home_injury_report = injury_report[injury_report['Team'] == home_team]
                home_injury_report.rename(columns={'Name': 'Player'}, inplace=True)
                home_roster_injuries = home_roster.merge(home_injury_report[['Player', 'Date', 'Description']], on='Player', how='left')
        
                #HOME TEAM - ROSTERS AND INJURY REPORT
                away_roster = players_roster[players_roster['Current Team'] == away_team]
                away_injury_report = injury_report[injury_report['Team'] == away_team]
                away_injury_report.rename(columns={'Name': 'Player'}, inplace=True)
                away_roster_injuries = away_roster.merge(away_injury_report[['Player', 'Date', 'Description']], on='Player', how='left') 
        
                #CALCULATE AVERAGE STATS FOR EACH PLAYER
                relevant_columns = ['Player', 'FG', 'FGA', 'FG%', '3PM', '3PA', '3P%', 'FT', 'FT%', 'ORB', 'DRB', 'TRB', 'AST', 'STL', 'BLK', 'TOV', 'PF', 'PTS', '+/-']
                relevant_stats = ['MP', 'FG', 'FGA', 'FG%', '3PM', '3PA', '3P%', 'FT', 'FT%', 'ORB', 'DRB', 'TRB', 'AST', 'STL', 'BLK', 'TOV', 'PF', 'PTS', '+/-']
                stats_to_avg = player_stats[relevant_columns]
                stats_to_avg['MP'] = player_stats['MP'].apply(minutes_played)        
                avg_stats_by_player = stats_to_avg.groupby('Player', as_index=False).median()
        
                #MERGE AVG STATS TO ROSTERS
                home_roster_injuries = home_roster_injuries.merge(avg_stats_by_player, on='Player', how='left')
                away_roster_injuries = away_roster_injuries.merge(avg_stats_by_player, on='Player', how='left')

                #LIST OF INJURED PLAYERS
                home_injured = home_roster_injuries[home_roster_injuries['Description'].notna()]
                away_injured = away_roster_injuries[away_roster_injuries['Description'].notna()]

                home_injured_list = home_injured['Player'].tolist()
                away_injured_list = away_injured['Player'].tolist()
                
                #REDISTRIBUTE INJURY STATISTICS FOR PLAYERS - HOME & AWAY
                home_roster_injuries = redistribute_stats(injury_df=home_roster_injuries,
                                                          relevant_stats=relevant_stats,
                                                          player_column='Player',
                                                          general_pos_column='Pos',
                                                          stat_weights=stat_pos_weights,
                                                          injured_players=home_injured_list
                                                         )

                away_roster_injuries = redistribute_stats(injury_df=away_roster_injuries,
                                                          relevant_stats=relevant_stats,
                                                          player_column='Player',
                                                          general_pos_column='Pos',
                                                          stat_weights=stat_pos_weights,
                                                          injured_players=away_injured_list
                                                         )

                #SETTING THE PLAYER ROSTER FOR INJURIES
                if team == home_team:
                        player_injury_df = home_roster_injuries

                elif team == away_team:
                        player_injury_df = away_roster_injuries
                
                ######################################################################################################
                #PLAYER PROP - CALCULATION
                ###################################################################################################### 

                #PLAYER PROP PASSED AS A VARIABLE
                result = player_prop_calculation(selected_player_stats_df=selected_player_stats_df,
                                                 injury_df=player_injury_df,
                                                 home_total_pts_array=home_total_pts_array,
                                                 away_total_pts_array=away_total_pts_array,                                                         
                                                 home_or_away=home_or_away, 
                                                 home_team_pace=home_team_pace, 
                                                 away_team_pace=away_team_pace,
                                                 num_simulations=num_simulations, 
                                                 selected_props=selected_props, 
                                                 selected_player=selected_player,
                                                 stat=player_prop)
                
                count_above_threshold = result['count_above_threshold']
                count_below_threshold = result['count_below_threshold']
                stat_median = result['stat_median']
                min_median = result['min_median']
                final_game_simulation_array = result['final_game_simulation_array']
                pace_adj_array = result['pace_adj_array']
                player_stats = result['player_stats']                        
                
                ######################################################################################################
                #EXPECTED VALUE (EV) / KELLY CRITERION - CALCULATIONS
                ######################################################################################################                         
                
                #EXPECTED VALUE (EV) CALCULATIONS
                over_per = count_above_threshold / num_simulations
                under_per = count_below_threshold / num_simulations
                     
                #EXPECTED VALUE OF BETS - Converting Over Odds
                if odds == "American":
                	if over_line > 0:
                		ol_decimal_odds = (over_line/100)+1
                	elif over_line < 0:
                		ol_decimal_odds = (100/abs(over_line))+1
                	else:
                		st.error('Odds Invalid')
                
                elif odds == "Decimal":
                	ol_decimal_odds = over_line
                
                #KELLY CRITERION - Over Odds (Divided by 4 For Optimal Betting Size)
                kelly_criterion_over = ((ol_decimal_odds * over_per - under_per) / ol_decimal_odds)/4
                over_expected_value = (over_per * ol_decimal_odds) - (under_per)
                
                #EXPECTED VALUE OF BETS - Converting Under Odds
                if odds == "American":
                	if under_line > 0:
                		ul_decimal_odds = (under_line/100)+1
                	elif under_line < 0:
                		ul_decimal_odds = (100/abs(under_line))+1
                	else:
                		st.error('Odds Invalid')
                
                elif odds == "Decimal":
                        ul_decimal_odds = under_line
                
                #KELLY CRITERION - Under Odds (Divided by 4 For Optimal Betting Size)
                kelly_criterion_under = ((ul_decimal_odds * under_per - over_per) / ul_decimal_odds)/4
                under_expected_value = (under_per * ul_decimal_odds) - (over_per)
                
                ######################################################################################################  
                #RESULTS
                ######################################################################################################  
                
                with st.expander('Results'):
                        st.markdown('**EV: Higher is Better**')
                        #CONDITIONAL FORMATTING FOR THE COLOURS
                        over_colour = "green" if over_expected_value >= 0 else "red"
                        under_colour = "green" if under_expected_value >= 0 else "red"

                        #MARKDOWN OF THE COLOURS
                        st.markdown(f'Over Expected Value (Bet +ve Values): <span style="color:{over_colour};">{round(over_expected_value, 6)}</span>', 
                                    unsafe_allow_html=True)
                        st.markdown(f'Under Expected Value (Bet +ve Values): <span style="color:{under_colour};">{round(under_expected_value, 6)}</span>', 
                                    unsafe_allow_html=True)
                        
                        st.divider()
                        
                        st.markdown('**Over/Under %**')
                        st.write(f"Over %: {round(over_per*100,4)}%")
                        st.write(f"Under %: {round(under_per*100,4)}%")
                        st.divider()        
                        
                        st.markdown('**Median Player Props & Minutes**')
                        st.write(f"{player_prop} Median: {round(stat_median,4)}")
                        st.write(f"Minutes Median: {round(min_median,4)}")
                        st.divider()  
                        
                        st.markdown('**Kelly Criterion**')
                        st.write(f"Kelly Criterion Over: ${round(0.2 * kelly_criterion_over * bankroll, 2)}")
                        st.write(f"Kelly Criterion Under: ${round(0.2 * kelly_criterion_under * bankroll, 2)}")
                        st.divider()
                        
                        st.markdown('**Pace**')
                        st.write(f"Team Pace: {round(team_pace,2)}")
                        if home_or_away == 'Home':
                                st.write(f"League Avg Home Team Off Pace: {round(avg_home_off_pace,2)}")
                                st.write(f"League Avg Home Team Def Pace: {round(avg_home_def_pace,2)}")
                        elif home_or_away == 'Away':
                                st.write(f"League Avg Away Team OffPace: {round(avg_away_off_pace,2)}") 
                                st.write(f"League Avg Away Team Def Pace: {round(avg_away_def_pace,2)}")
                        st.divider()
                        
                        #AVERAGE SPREAD
                        st.markdown('**Average Stats**')
                        st.write(f'{home_team} Projected Points: {round(average_home_pts,2)}')                        
                        st.write(f'{away_team} Projected Points: {round(average_away_pts,2)}')                         
                        st.write(f'Average Spread: {round(average_spread,2)}')
                        st.divider()   
                

                with st.expander('Injury Report'):
                        st.markdown('**Player Team**')
                        st.dataframe(home_injured)
                        st.divider()

                        st.markdown('**Opponent Team**')
                        st.dataframe(away_injured)
                
                with st.expander('Player Table'):
                        st.dataframe(player_stats)
                        
                with st.expander('Simulation'):
                        final_adj_stats_df = pd.DataFrame(final_game_simulation_array, columns=[f'{player_prop} Adj', player_prop, 'Min', 'Home Pts', 'Away Pts'])
                        final_adj_stats_df_sample = final_adj_stats_df.head(100)
                        st.dataframe(final_adj_stats_df_sample)                                
        
        except (TypeError, NameError) as e:
                st.error(e)
                st.warning(f"Please Upload Files")
