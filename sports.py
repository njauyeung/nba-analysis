from datetime import datetime, timedelta
import datetime as dt
import json
from nba_api.stats.endpoints import leaguegamelog
from nba_teams import nba_teams, nba_team_cd
import numpy as np
import pandas as pd
from props import props
import random
import re
import requests
import statistics
import streamlit as st
from streamlit_option_menu import option_menu
import time

######################################################################################################

#DEFINED FUNCTIONS
def points_scored(row):
        return row['made_three_point_field_goals']*3 + (row['made_field_goals']-row['made_three_point_field_goals'])*2 + row['made_free_throws']

def minutes_played(time_str):
        if time_str is None:
                return None           
        parts = time_str.split(':')
        if len(parts) == 3:
                minutes = int(parts[0])
                seconds = int(parts[1])
                milleseconds = int(parts[2])
        elif len(parts) == 2:
                minutes = int(parts[0])
                seconds = int(parts[1])
        else:
                return None
        total_minutes = minutes + seconds / 60
        return total_minutes

@st.cache(allow_output_mutation=True)
def foul_out_per(df, column_name):
        filtered_df = df[df[column_name] > 6]
        count_above_six = len(filtered_df)
        total_rows = len(df)
        percentage_above_six = count_above_six / total_rows * 100
        return percentage_above_six

@st.cache(allow_output_mutation=True)
def upload_file(file_data):
        if file_data is not None:
                file_extension = file_data.name.split(".")[-1].lower()
                try:  
                        if file_extension == "csv":
                                playerStats_df = pd.read_csv(file_data)
                        else:
                                st.error("Unsupported file format")
                except Exception as e:
                        st.error(f"Error: {e}")
                return playerStats_df
        else:
                pass

def get_playerStats(game_date):
        game_year = game_date.year
        game_month = game_date.month
        game_day = game_date.day
        playerStats = client.player_box_score(day=game_day, month=game_month, year=game_year)
        playerStats = pd.DataFrame(playerStats)
        return playerStats

@st.cache(allow_output_mutation=True)
def player_prop_calculation(playerStats_df, home_or_away, team_pace, 
                            avg_home_pace, avg_away_pace, median_min, std_min,
                           num_simulations, last_three_median_min,
                           last_three_std_min, foul_out_per, stat):
        #DEFINING VARIABLES
        playerStats_df[f'{stat}/Min'] = playerStats_df[stat]/playerStats_df['MP']       
        
        #MEDIAN STAT/MIN LAST 3 GAMES
        last_three_median_stat_min = playerStats_df[f'{stat}/Min'][-3:].median()
        last_three_std_stat_min = playerStats_df[f'{stat}/Min'][-3:].std()
        
        #MEDIAN STAT/MIN & STD DEVIATION
        median_stat_min = playerStats_df[f'{stat}/Min'].median()
        std_stat_min = playerStats_df[f'{stat}/Min'].std()
        
        
        #DEFINING LEAGUE AVERAGES
        if home_or_away == "Home":
                pace_adj = team_pace / avg_home_pace
        else:
                pace_adj = team_pace / avg_away_pace

                                   
        #MONTE CARLO SIMULATION FOR STAT
        weight_last3 = 0.64
        
        #MONTE CARLO SIMULATION - Generating Random Samples of Minutes for Normal Distribution w/ Median & StD
        minutes_simulations = np.random.normal(loc=median_min, scale=std_min, size=num_simulations)
        
        #MONTE CARLO SIMULATION - Generating Random Samples of Stat/Min for Normal Distribution w/ Median & StD
        stat_min_simulations = np.random.normal(loc=median_stat_min, scale=std_stat_min, size=num_simulations)
        
        #MONTE CARLO SIMULATION - Generating Random Samples of Minutes for Normal Distribution w/ Median & StD of Last 3 Games
        minutes_last3_simulations = np.random.normal(loc=last_three_median_min, scale=last_three_std_min, size=num_simulations)
        
        #MONTE CARLO SIMULATION - Generating Random Samples of Stat/Min for Normal Distribution w/ Median & StD of Last 3 Games
        stat_min_last3_simulations = np.random.normal(loc=last_three_median_stat_min, scale=last_three_std_stat_min, size=num_simulations)
        
        #MONTE CARLO SIMULATION - Weighted Average of Minutes & Stat/Min w/ Foul Out Per
        minutes_weighted_simulations = (1 - foul_out_per) * ((1 - weight_last3) * minutes_simulations + weight_last3 * minutes_last3_simulations)
        stat_min_weighted_simulations = (1 - foul_out_per) * ((1 - weight_last3) * stat_min_simulations + weight_last3 * stat_min_last3_simulations)
        
        #MONTE CARLO SIMULATION - Convert the Arrays to NumPy Arrays for Element-Wise Multiplication
        minutes_array = np.array(minutes_weighted_simulations)
        stat_min_array = np.array(stat_min_weighted_simulations)
        combined_array = minutes_array * stat_min_array
        
        #MONTE CARLO SIMULATION - Final Figures
        pace_adj_array = pace_adj * combined_array
        stat_median = np.median(pace_adj_array)
        min_median = np.median(minutes_array)
        
        count_above_threshold = np.count_nonzero(pace_adj_array > selected_props)
        count_below_threshold = np.count_nonzero(pace_adj_array <= selected_props)
        return count_above_threshold, count_below_threshold, stat_median, min_median, pace_adj_array

######################################################################################################

with st.sidebar:
        option = option_menu(menu_title = None,
        options = ['Data', 'Player Props'],
        icons = ['clipboard-data', 'person'],
        default_index=1)

        if option == 'Data':

                #PARAMETERS
                season = '2021-22' #Season
                season_type = 'Regular Season' #Regular Season vs. Playoffs
                location = 'Road' #Location (Road/Home)
                league_id = '00' #NBA

                #API REQUEST
                gamelog = leaguegamelog.LeagueGameLog(season=season, 
                                                      season_type_all_star=season_type,
                                                      location=location,
                                                      league_id_nullable=league_id)

                gamelog_data = gamelog.get_data_frames()[0]
                st.dataframe(gamelog_data)
                                                      

        elif option == 'Player Props':

                #README
                with st.expander('Description'):
                        '''
                        This app will be used to deploy a Monte Carlo simulation across the different statistics that an NBA player is projected to record during games. 
                        It will simulate the expected result up to a million times based on the given median minutes, standard deviation of minutes, and pace-adjusted statistics. 
                        Subsequently, the app will seek to display the team's pace compared to the league average pace, the median calculated from the simulation, and the over/under % based on an inputted player prop line. 
                        The simulation will also provide an expected value of both the over/under lines and will apply a partial Kelly criterion for an optimal bet size.
                
                        This app is not intended to be used to make decisions on the projected statistics of the players, nor is it intended to be used as financial advice.
                        '''
                
                #UPLOADING FILES
                with st.expander('Upload Files'):
                        players = st.file_uploader("Player Stats", type="csv")
                        avg_away = st.file_uploader("League Averages Away", type="csv")
                        avg_home = st.file_uploader("League Averages Home", type="csv")
                
                #FILTERING BY PLAYER
                playerStats = upload_file(players)
                league_avg_away = upload_file(avg_away)
                league_avg_home = upload_file(avg_home)
                
                ######################################################################################################
                
                try:
                        unique_players = playerStats['Player'].unique()
                
                        #POSSESSIONS - HOME & AWAY
                        #96% is for Tips Out of Bounds by Defensive Players w/o Offensive Rebound
                        #44% is for Not All FT's Making Up Possessions Like AND-1's, Technical Fouls, and >2 FT's per Possession
                        league_avg_home['Possessions'] = 0.96*(league_avg_home['FGA']+league_avg_home['TOV']+
                                                                0.44*league_avg_home['FTA'] - league_avg_home['ORB'])
                        
                
                        league_avg_away['Possessions'] = 0.96*(league_avg_away['FGA']+league_avg_away['TOV']+
                                                        0.44*league_avg_away['FTA'] - league_avg_away['ORB'])
                
                        #PER POSSESSION TEAM STATS - HOME
                        league_avg_home['FG/Poss'] = league_avg_home['FG'] / league_avg_home['Possessions']
                        league_avg_home['FGA/Poss'] = league_avg_home['FGA'] / league_avg_home['Possessions']
                        league_avg_home['FG%/Poss'] = league_avg_home['FG/Poss'] / league_avg_home['FGA/Poss']
                        league_avg_home['3P/Poss'] = league_avg_home['3P'] / league_avg_home['Possessions']
                        league_avg_home['3PA/Poss'] = league_avg_home['3PA'] / league_avg_home['Possessions']
                        league_avg_home['3P%/Poss'] = league_avg_home['3P/Poss'] / league_avg_home['3PA/Poss']
                        league_avg_home['2P/Poss'] = league_avg_home['2P'] / league_avg_home['Possessions']
                        league_avg_home['2PA/Poss'] = league_avg_home['2PA'] / league_avg_home['Possessions']
                        league_avg_home['2P%/Poss'] = league_avg_home['2P/Poss'] / league_avg_home['2PA/Poss']
                        league_avg_home['FT/Poss'] = league_avg_home['FT'] / league_avg_home['Possessions']
                        league_avg_home['FTA/Poss'] = league_avg_home['FTA'] / league_avg_home['Possessions']
                        league_avg_home['FT%/Poss'] = league_avg_home['FT/Poss'] / league_avg_home['FTA/Poss']
                        league_avg_home['ORB/Poss'] = league_avg_home['ORB'] / league_avg_home['Possessions']
                        league_avg_home['DRB/Poss'] = league_avg_home['DRB'] / league_avg_home['Possessions']
                        league_avg_home['TRB/Poss'] = league_avg_home['TRB'] / league_avg_home['Possessions']
                        league_avg_home['AST/Poss'] = league_avg_home['AST'] / league_avg_home['Possessions']
                        league_avg_home['STL/Poss'] = league_avg_home['STL'] / league_avg_home['Possessions']
                        league_avg_home['BLK/Poss'] = league_avg_home['BLK'] / league_avg_home['Possessions']
                        league_avg_home['TOV/Poss'] = league_avg_home['TOV'] / league_avg_home['Possessions']
                        league_avg_home['PF/Poss'] = league_avg_home['PF'] / league_avg_home['Possessions']
                        league_avg_home['PTS/Poss'] = league_avg_home['PTS'] / league_avg_home['Possessions']
                
                        #PER POSSESSION TEAM STATS - AWAY
                        league_avg_away['FG/Poss'] = league_avg_away['FG'] / league_avg_away['Possessions']
                        league_avg_away['FGA/Poss'] = league_avg_away['FGA'] / league_avg_away['Possessions']
                        league_avg_away['FG%/Poss'] = league_avg_away['FG/Poss'] / league_avg_away['FGA/Poss']
                        league_avg_away['3P/Poss'] = league_avg_away['3P'] / league_avg_away['Possessions']
                        league_avg_away['3PA/Poss'] = league_avg_away['3PA'] / league_avg_away['Possessions']
                        league_avg_away['3P%/Poss'] = league_avg_away['3P/Poss'] / league_avg_away['3PA/Poss']
                        league_avg_away['2P/Poss'] = league_avg_away['2P'] / league_avg_away['Possessions']
                        league_avg_away['2PA/Poss'] = league_avg_away['2PA'] / league_avg_away['Possessions']
                        league_avg_away['2P%/Poss'] = league_avg_away['2P/Poss'] / league_avg_away['2PA/Poss']
                        league_avg_away['FT/Poss'] = league_avg_away['FT'] / league_avg_away['Possessions']
                        league_avg_away['FTA/Poss'] = league_avg_away['FTA'] / league_avg_away['Possessions']
                        league_avg_away['FT%/Poss'] = league_avg_away['FT/Poss'] / league_avg_away['FTA/Poss']
                        league_avg_away['ORB/Poss'] = league_avg_away['ORB'] / league_avg_away['Possessions']
                        league_avg_away['DRB/Poss'] = league_avg_away['DRB'] / league_avg_away['Possessions']
                        league_avg_away['TRB/Poss'] = league_avg_away['TRB'] / league_avg_away['Possessions']
                        league_avg_away['AST/Poss'] = league_avg_away['AST'] / league_avg_away['Possessions']
                        league_avg_away['STL/Poss'] = league_avg_away['STL'] / league_avg_away['Possessions']
                        league_avg_away['BLK/Poss'] = league_avg_away['BLK'] / league_avg_away['Possessions']
                        league_avg_away['TOV/Poss'] = league_avg_away['TOV'] / league_avg_away['Possessions']
                        league_avg_away['PF/Poss'] = league_avg_away['PF'] / league_avg_away['Possessions']
                        league_avg_away['PTS/Poss'] = league_avg_away['PTS'] / league_avg_away['Possessions']
                        
                        ######################################################################################################
                
                        #LEAGUE AVERAGES - HOME
                        avg_home_mp = league_avg_home['MP'].median()
                        avg_home_fg = league_avg_home['FG'].median()
                        avg_ome_fga = league_avg_home['FGA'].median()
                        avg_home_fg_per = league_avg_home['FG%'].median()
                        avg_home_three_pt = league_avg_home['3P'].median()
                        avg_home_three_pta = league_avg_home['3PA'].median()
                        avg_home_three_pt_per = league_avg_home['3P%'].median()
                        avg_home_two_pt = league_avg_home['2P'].median()
                        avg_home_two_pta = league_avg_home['2PA'].median()
                        avg_home_two_pt_per = league_avg_home['2P%'].median()
                        avg_home_ft = league_avg_home['FT'].median()
                        avg_home_fta = league_avg_home['FTA'].median()
                        avg_home_ft_per = league_avg_home['FT%'].median()
                        avg_home_orb = league_avg_home['ORB'].median()
                        avg_home_drb = league_avg_home['DRB'].median()
                        avg_home_trb = league_avg_home['TRB'].median()
                        avg_home_ast = league_avg_home['AST'].median()
                        avg_home_stl = league_avg_home['STL'].median()
                        avg_home_blk = league_avg_home['BLK'].median()
                        avg_home_tov = league_avg_home['TOV'].median()
                        avg_home_foul = league_avg_home['PF'].median()
                        avg_home_pts = league_avg_home['PTS'].median()
                        avg_home_poss = league_avg_home['Possessions'].median()
                
                        #LEAGUE AVERAGES - AWAY
                        avg_away_mp = league_avg_away['MP'].median()
                        avg_away_fg = league_avg_away['FG'].median()
                        avg_away_fga = league_avg_away['FGA'].median()
                        avg_away_fg_per = league_avg_away['FG%'].median()
                        avg_away_three_pt = league_avg_away['3P'].median()
                        avg_away_three_pta = league_avg_away['3PA'].median()
                        avg_away_three_pt_per = league_avg_away['3P%'].median()
                        avg_away_two_pt = league_avg_away['2P'].median()
                        avg_away_two_pta = league_avg_away['2PA'].median()
                        avg_away_two_pt_per = league_avg_away['2P%'].median()
                        avg_away_ft = league_avg_away['FT'].median()
                        avg_away_fta = league_avg_away['FTA'].median()
                        avg_away_ft_per = league_avg_away['FT%'].median()
                        avg_away_orb = league_avg_away['ORB'].median()
                        avg_away_drb = league_avg_away['DRB'].median()
                        avg_away_trb = league_avg_away['TRB'].median()
                        avg_away_ast = league_avg_away['AST'].median()
                        avg_away_stl = league_avg_away['STL'].median()
                        avg_away_blk = league_avg_away['BLK'].median()
                        avg_away_tov = league_avg_away['TOV'].median()
                        avg_away_foul = league_avg_away['PF'].median()
                        avg_away_pts = league_avg_away['PTS'].median()     
                        avg_away_poss = league_avg_away['Possessions'].median()
                
                        #PACE - AVERAGE
                        avg_home_pace = 48*((avg_home_poss + avg_away_poss) / (2 * avg_home_mp / 5))
                        avg_away_pace = 48*((avg_away_poss + avg_home_poss) / (2 * avg_away_mp / 5))
                        
                        ######################################################################################################
                        
                        #INPUTS
                        with st.expander('Inputs'):
                                player_prop = st.selectbox("Player Prop:", props)
                                num_simulations = int(st.number_input("Number of Simulations:", min_value=1000, max_value=1000000, value=1000000))
                                selected_player = st.selectbox('Select Player:', unique_players)
                
                                playerStats_df = playerStats[playerStats['Player'] == selected_player]
                                team_cd = playerStats_df['Tm'].iloc[-1]
                                team = nba_team_cd[team_cd]
                                st.write("Team:")
                                st.write(team)
                                
                                opponent = st.selectbox("Opponent:", nba_teams)
                                home_or_away = st.selectbox("Home or Away:", ['Home', 'Away'])
                                over_line = int(st.number_input("Over Odds:", value=100))
                                under_line = int(st.number_input("Under Odds:", value=100))
                                try:
                                        selected_props = float(st.text_input("Player Prop Line", value="10"))
                                except:
                                        st.error('Player Prop Inputted Invalid')
                                                
                        ######################################################################################################
                        
                        #GENERAL STATS - DEFINING VARIABLES
                        playerStats_df['MP'] = playerStats_df['MP'].apply(minutes_played)
                        foul_out_per = foul_out_per(playerStats_df, 'PF')
                        
                        #MEDIAN MINUTES LAST 3 GAMES
                        last_three_median_min = playerStats_df['MP'][-3:].median()
                        last_three_std_min = playerStats_df['MP'][-3:].std()
                
                        #MEDIAN MINUTES & STD DEVIATION
                        median_min = playerStats_df['MP'].median()
                        std_min = playerStats_df['MP'].std()
                
                        #TEAM PACE - GENERIC
                        if home_or_away == 'Home':
                                team_row_home = league_avg_home[league_avg_home['Team'] == team].iloc[0]
                                opponent_row_away = league_avg_away[league_avg_away['Team'] == opponent].iloc[0]
                                team_pace = 48*((team_row_home['Possessions'] + opponent_row_away['Possessions']) /
                                                (2 * team_row_home['MP'] / 5))
                
                        elif home_or_away == 'Away':
                                team_row_away = league_avg_away[league_avg_away['Team'] == team].iloc[0]
                                opponent_row_home = league_avg_home[league_avg_home['Team'] == opponent].iloc[0]
                                team_pace = 48*((team_row_away['Possessions'] + opponent_row_home['Possessions']) /
                                                (2 * team_row_away['MP'] / 5))
                        
                        ######################################################################################################
                
                        #TOTAL REBOUNDS
                        if player_prop == 'TRB':        
                                #TOTAL REBOUNDS PREDICTION - DEFINING VARIABLES
                                playerStats_df['TRB/Min'] = playerStats_df['TRB']/playerStats_df['MP']       
                                
                                #MEDIAN TRB/MIN LAST 3 GAMES
                                last_three_medianTRB_min = playerStats_df['TRB/Min'][-3:].median()
                                last_three_stdTRB_min = playerStats_df['TRB/Min'][-3:].std()
                                
                                #MEDIAN TRB/MIN & STD DEVIATION
                                medianTRB_min = playerStats_df['TRB/Min'].median()
                                stdTRB_min = playerStats_df['TRB/Min'].std()
                                   
                                #TOTAL REBOUNDS PREDICTION - DEFINING LEAGUE AVERAGES
                                if home_or_away == "Home":
                                        opponent_row = league_avg_home[league_avg_home['Team'] == opponent]
                                        opponent_trb = opponent_row['TRB'].values[0]
                                        opponent_adj = avg_home_trb / opponent_trb
                                else:
                                        opponent_row = league_avg_away[league_avg_away['Team'] == opponent]
                                        opponent_trb = opponent_row['TRB'].values[0]
                                        opponent_adj = avg_away_trb / opponent_trb
                                
                                ######################################################################################################
                                
                                #MONTE CARLO SIMULATION FOR TRB
                                weight_last3 = 0.64
                                
                                #MONTE CARLO SIMULATION - Generating Random Samples of Minutes for Normal Distribution w/ Median & StD
                                minutes_simulations = np.random.normal(loc=median_min, scale=std_min, size=num_simulations)
                                
                                #MONTE CARLO SIMULATION - Generating Random Samples of TRB/Min for Normal Distribution w/ Median & StD
                                trb_min_simulations = np.random.normal(loc=medianTRB_min, scale=stdTRB_min, size=num_simulations)
                                
                                #MONTE CARLO SIMULATION - Generating Random Samples of Minutes for Normal Distribution w/ Median & StD of Last 3 Games
                                minutes_last3_simulations = np.random.normal(loc=last_three_median_min, scale=last_three_std_min, size=num_simulations)
                                
                                #MONTE CARLO SIMULATION - Generating Random Samples of TRB/Min for Normal Distribution w/ Median & StD of Last 3 Games
                                trb_min_last3_simulations = np.random.normal(loc=last_three_medianTRB_min, scale=last_three_stdTRB_min, size=num_simulations)
                                
                                #MONTE CARLO SIMULATION - Weighted Average of Minutes & TRB/Min w/ Foul Out Per
                                minutes_weighted_simulations = (1 - foul_out_per) * ((1 - weight_last3) * minutes_simulations + weight_last3 * minutes_last3_simulations)
                                trb_min_weighted_simulations = (1 - foul_out_per) * ((1 - weight_last3) * trb_min_simulations + weight_last3 * trb_min_last3_simulations)
                                
                                #MONTE CARLO SIMULATION - Convert the Arrays to NumPy Arrays for Element-Wise Multiplication
                                minutes_array = np.array(minutes_weighted_simulations)
                                trb_min_array = np.array(trb_min_weighted_simulations)
                                combined_array = minutes_array * trb_min_array
                                
                                #MONTE CARLO SIMULATION - Final Figures
                                opponent_adj_array = opponent_adj * combined_array
                                trb_median = np.median(opponent_adj_array)
                                min_median = np.median(minutes_array)
                                
                                count_above_threshold = np.count_nonzero(opponent_adj_array > selected_props)
                                count_below_threshold = np.count_nonzero(opponent_adj_array <= selected_props)
                                
                        ######################################################################################################
                
                        #3-POINTERS MADE
                        elif player_prop == '3PM':
                                result = player_prop_calculation(playerStats_df, home_or_away, team_pace, 
                                                            avg_home_pace, avg_away_pace, median_min, std_min,
                                                           num_simulations, last_three_median_min,
                                                           last_three_std_min, foul_out_per, stat='3P')
                                
                                count_above_threshold = result[0]
                                count_below_threshold = result[1]
                                stat_median = result[2]
                                min_median = result[3]
                                pace_adj_array = result[4]
                                
                
                        ######################################################################################################
                
                        #TOTAL POINTS                
                        elif player_prop == 'PTS':
                                result = player_prop_calculation(playerStats_df, home_or_away, team_pace, 
                                                            avg_home_pace, avg_away_pace, median_min, std_min,
                                                           num_simulations, last_three_median_min,
                                                           last_three_std_min, foul_out_per, stat=player_prop)
                
                                count_above_threshold = result[0]
                                count_below_threshold = result[1]
                                stat_median = result[2]
                                min_median = result[3]
                                pace_adj_array = result[4]
                                
                        ######################################################################################################
                
                        #TOTAL ASSISTS                
                        elif player_prop == 'AST':
                                result = player_prop_calculation(playerStats_df, home_or_away, team_pace, 
                                                            avg_home_pace, avg_away_pace, median_min, std_min,
                                                           num_simulations, last_three_median_min,
                                                           last_three_std_min, foul_out_per, stat=player_prop)
                
                                count_above_threshold = result[0]
                                count_below_threshold = result[1]
                                stat_median = result[2]
                                min_median = result[3]
                                pace_adj_array = result[4]
                                
                        ######################################################################################################
                
                        #TOTAL STEALS                
                        elif player_prop == 'STL':
                                result = player_prop_calculation(playerStats_df, home_or_away, team_pace, 
                                                            avg_home_pace, avg_away_pace, median_min, std_min,
                                                           num_simulations, last_three_median_min,
                                                           last_three_std_min, foul_out_per, stat=player_prop)
                
                                count_above_threshold = result[0]
                                count_below_threshold = result[1]
                                stat_median = result[2]
                                min_median = result[3]
                                pace_adj_array = result[4]
                                
                        ######################################################################################################
                
                        #TOTAL BLOCKS                
                        elif player_prop == 'BLK':
                                result = player_prop_calculation(playerStats_df, home_or_away, team_pace, 
                                                            avg_home_pace, avg_away_pace, median_min, std_min,
                                                           num_simulations, last_three_median_min,
                                                           last_three_std_min, foul_out_per, stat=player_prop)
                
                                count_above_threshold = result[0]
                                count_below_threshold = result[1]
                                stat_median = result[2]
                                min_median = result[3]
                                pace_adj_array = result[4]
                                
                        ######################################################################################################
                
                        #TOTAL TURNOVERS                
                        elif player_prop == 'TOV':
                                result = player_prop_calculation(playerStats_df, home_or_away, team_pace, 
                                                            avg_home_pace, avg_away_pace, median_min, std_min,
                                                           num_simulations, last_three_median_min,
                                                           last_three_std_min, foul_out_per, stat=player_prop)
                
                                count_above_threshold = result[0]
                                count_below_threshold = result[1]
                                stat_median = result[2]
                                min_median = result[3]
                                pace_adj_array = result[4]
                                
                
                        ######################################################################################################
                
                        #EXPECTED VALUE (EV) CALCULATIONS
                        over_per = count_above_threshold / num_simulations
                        under_per = count_below_threshold / num_simulations
                             
                        #EXPECTED VALUE OF BETS - Converting Over Odds
                        if over_line > 0:
                                ol_decimal_odds = (over_line/100)+1
                        elif over_line < 0:
                                ol_decimal_odds = (100/abs(over_line))+1
                        else:
                                st.error('Odds Invalid')
                        
                        #KELLY CRITERION - Over Odds (Divided by 4 For Optimal Betting Size)
                        kelly_criterion_over = ((ol_decimal_odds * over_per - under_per) / ol_decimal_odds)/4
                        over_expected_value = (over_per * ol_decimal_odds * 10) - (under_per * 10)
                        
                        #EXPECTED VALUE OF BETS - Converting Under Odds
                        if under_line > 0:
                                ul_decimal_odds = (under_line/100)+1
                        elif under_line < 0:
                                ul_decimal_odds = (100/abs(under_line))+1
                        else:
                                st.error('Odds Invalid')
                        
                        under_expected_value = (under_per * ul_decimal_odds * 10) - (over_per * 10)
                        
                        #KELLY CRITERION - Under Odds (Divided by 4 For Optimal Betting Size)
                        kelly_criterion_under = ((ul_decimal_odds * under_per - over_per) / ul_decimal_odds)/4
                        
                        with st.expander('Player Table'):
                                st.dataframe(playerStats_df)
                        
                        with st.expander('Results'):
                                st.write(f"Team Pace: {round(team_pace,2)}")
                                if home_or_away == 'Home':
                                        st.write(f"League Avg Home Team Pace: {round(avg_home_pace,2)}")
                                elif home_or_away == 'Away':
                                        st.write(f"League Avg Away Team Pace: {round(avg_away_pace,2)}") 
                                if player_prop == 'TRB':
                                        st.write(f"{player_prop} Median: {round(trb_median,4)}")
                                else:
                                        st.write(f"{player_prop} Median: {round(stat_median,4)}")
                                st.write(f"Minutes Median: {round(min_median,4)}")
                                st.write(f"Over %: {round(over_per*100,4)}%")
                                st.write(f"Under %: {round(under_per*100,4)}%")
                                st.write(f"Kelly Criterion Over: {round(kelly_criterion_over,4)}")
                                st.write(f"Over Expected Value ($10): {round(over_expected_value,4)}")
                                st.write(f"Kelly Criterion Under: {round(kelly_criterion_under,4)}")
                                st.write(f"Under Expected Value ($10): {round(under_expected_value,4)}")
                
                        with st.expander('Simulation'):
                                if player_prop == 'TRB':
                                	opponent_adj_df = pd.DataFrame(opponent_adj_array, columns = [player_prop])
                                	st.dataframe(opponent_adj_df)
                                else:
                                	pace_adj_df = pd.DataFrame(pace_adj_array, columns = [player_prop])
                                	st.dataframe(pace_adj_df)
                
                except TypeError:
                        st.warning(f"Please Upload Files")
