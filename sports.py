#LIBRARIES
from datetime import datetime, timedelta
import datetime as dt
from io import BytesIO
import json
from nba_teams import *
import numpy as np
import pandas as pd
from props import *
import random
import re
from replacement_names import *
import requests
import statistics
import streamlit as st
from streamlit_option_menu import option_menu
import time
from unidecode import unidecode
import zipfile

######################################################################################################

#DEFINED FUNCTIONS
#REMOVE ACCENTS FROM STRINGS
def replace_names(df, column_name, replace_dict):
        df[column_name] = df[column_name].replace(replace_dict)
        return df

######################################################################################################

#OBTAIN KEY BY VALUE
def get_key_by_value(d, value):
        for key, val in d.items():
                if val == value:
                        return key
        return None

######################################################################################################

#MINUTES PLAYED CALCULATION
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

######################################################################################################

#FOUL OUT PERCENTAGE CALCULATION
def foul_out_per(df, 
                 column_name):
        filtered_df = df[df[column_name] > 6]
        count_above_six = len(filtered_df)
        total_rows = len(df)
        percentage_above_six = count_above_six / total_rows * 100
        return percentage_above_six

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

#PLAYER PROP CALCULATIONS
def player_prop_calculation(playerStats_df, 
                            home_or_away, 
                            team_pace, 
                            avg_off_pace, 
                            avg_def_pace, 
                            median_min, 
                            std_min,
                            num_simulations, 
                            last_three_median_min,
                            last_three_std_min, 
                            foul_out_per, 
                            selected_props,
                            stat):

        #COMBO VARIABLES
        if stat == 'PTS_AST_TRB':
                #DEFINING VARIABLES
                playerStats_df[f'{stat}/Min'] = (playerStats_df['PTS'] + playerStats_df['AST'] + playerStats_df['TRB']) / playerStats_df['MP']                                    

        elif stat == 'PTS_AST':
                #DEFINING VARIABLES
                playerStats_df[f'{stat}/Min'] = (playerStats_df['PTS'] + playerStats_df['AST']) / playerStats_df['MP']


        elif stat == 'AST_TRB':
                #DEFINING VARIABLES
                playerStats_df[f'{stat}/Min'] = (playerStats_df['AST'] + playerStats_df['TRB']) / playerStats_df['MP']     

        elif stat == 'PTS_TRB':
                #DEFINING VARIABLES
                playerStats_df[f'{stat}/Min'] = (playerStats_df['PTS'] + playerStats_df['TRB']) / playerStats_df['MP']   
                                    
        elif stat == 'STL_BLK':
                #DEFINING VARIABLES
                playerStats_df[f'{stat}/Min'] = (playerStats_df['STL'] + playerStats_df['BLK']) / playerStats_df['MP']       
                                   
        else:                     
                #DEFINING VARIABLES
                playerStats_df[f'{stat}/Min'] = playerStats_df[stat] / playerStats_df['MP']       
                
        #MEDIAN STAT/MIN LAST 3 GAMES
        last_three_median_stat_min = playerStats_df.tail(3)[f'{stat}/Min'].median()
        last_three_std_stat_min = playerStats_df.tail(3)[f'{stat}/Min'].std()
        
        #MEDIAN STAT/MIN & STD DEVIATION
        median_stat_min = playerStats_df[f'{stat}/Min'].median()
        std_stat_min = playerStats_df[f'{stat}/Min'].std()
                                   
        #DEFINING LEAGUE AVERAGES
        if home_or_away == "Home":
                pace_adj = team_pace / avg_off_pace
        else:
                pace_adj = team_pace / avg_def_pace
                         
        #MONTE CARLO SIMULATION FOR STAT
        weight_last3 = 0.64
        
        #MONTE CARLO SIMULATION - Generating Random Samples of Minutes for Normal Distribution w/ Median & StD
        minutes_simulations = np.maximum(0, np.random.normal(loc=median_min, scale=std_min, size=num_simulations))
        
        #MONTE CARLO SIMULATION - Generating Random Samples of Stat/Min for Normal Distribution w/ Median & StD
        stat_min_simulations = np.maximum(0, np.random.normal(loc=median_stat_min, scale=std_stat_min, size=num_simulations))
        
        #MONTE CARLO SIMULATION - Generating Random Samples of Minutes for Normal Distribution w/ Median & StD of Last 3 Games
        minutes_last3_simulations = np.maximum(0, np.random.normal(loc=last_three_median_min, scale=last_three_std_min, size=num_simulations))
        
        #MONTE CARLO SIMULATION - Generating Random Samples of Stat/Min for Normal Distribution w/ Median & StD of Last 3 Games
        stat_min_last3_simulations = np.maximum(0, np.random.normal(loc=last_three_median_stat_min, scale=last_three_std_stat_min, size=num_simulations))
        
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
                                    
        return count_above_threshold, count_below_threshold, stat_median, min_median, pace_adj_array, playerStats_df

######################################################################################################

#PER POSSESSION TEAM STATS (PACE ADJUSTED STATS) FUNCTION
def per_possession_stats(df):
        df['FG/Poss'] = df['FG'] / df['Possessions']
        df['FGA/Poss'] = df['FGA'] / df['Possessions']
        df['FG%/Poss'] = df['FG/Poss'] / df['FGA/Poss']
        df['3P/Poss'] = df['3P'] / df['Possessions']
        df['3PA/Poss'] = df['3PA'] / df['Possessions']
        df['3P%/Poss'] = df['3P/Poss'] / df['3PA/Poss']
        df['FT/Poss'] = df['FT'] / df['Possessions']
        df['FTA/Poss'] = df['FTA'] / df['Possessions']
        df['FT%/Poss'] = df['FT/Poss'] / df['FTA/Poss']
        df['ORB/Poss'] = df['ORB'] / df['Possessions']
        df['DRB/Poss'] = df['DRB'] / df['Possessions']
        df['TRB/Poss'] = df['TRB'] / df['Possessions']
        df['AST/Poss'] = df['AST'] / df['Possessions']
        df['STL/Poss'] = df['STL'] / df['Possessions']
        df['BLK/Poss'] = df['BLK'] / df['Possessions']
        df['TOV/Poss'] = df['TOV'] / df['Possessions']
        df['PF/Poss'] = df['PF'] / df['Possessions']
        df['PTS/Poss'] = df['PTS'] / df['Possessions']
        return df

######################################################################################################

#LEAGUE AVERAGE STATS FUNCTION
def league_avg_stats_calc(df):
        avg_mp = df['MP'].median()
        avg_fg = df['FG'].median()
        avg_fga = df['FGA'].median()
        avg_fg_per = df['FG%'].median()
        avg_three_pt = df['3P'].median()
        avg_three_pta = df['3PA'].median()
        avg_three_pt_per = df['3P%'].median()
        avg_ft = df['FT'].median()
        avg_fta = df['FTA'].median()
        avg_ft_per = df['FT%'].median()
        avg_orb = df['ORB'].median()
        avg_drb = df['DRB'].median()
        avg_trb = df['TRB'].median()
        avg_ast = df['AST'].median()
        avg_stl = df['STL'].median()
        avg_blk = df['BLK'].median()
        avg_tov = df['TOV'].median()
        avg_foul = df['PF'].median()
        avg_pts = df['PTS'].median()
        avg_poss = df['Possessions'].median()
        return (avg_mp, 
                avg_fg, 
                avg_fga, 
                avg_fg_per, 
                avg_three_pt, 
                avg_three_pta, 
                avg_three_pt_per, 
                avg_ft, 
                avg_fta, 
                avg_ft_per, 
                avg_orb,
                avg_drb, 
                avg_trb, 
                avg_ast, 
                avg_stl, 
                avg_blk, 
                avg_tov,
                avg_foul, 
                avg_pts, 
                avg_poss)

######################################################################################################

#OBTAIN STATISTICS FROM DATAFRAME
def obtain_stats(df, 
                 team):
        gp = df.loc['G', team]
        mp = df.loc['MP', team]
        pts = df.loc['PTS', team]
        fg = df.loc['FG', team]
        fga = df.loc['FGA', team]
        fg_per = df.loc['FG%', team]
        three_pt = df.loc['3P', team]
        three_pta = df.loc['3PA', team]
        three_pt_per = df.loc['3P%', team]
        ft = df.loc['FT', team]
        fta = df.loc['FTA', team]
        ft_per = df.loc['FT%', team]
        orb = df.loc['ORB', team]
        drb = df.loc['DRB', team]
        trb = df.loc['TRB', team]
        ast = df.loc['AST', team]
        stl = df.loc['STL', team]
        blk = df.loc['BLK', team]
        tov = df.loc['TOV', team]
        possessions = df.loc['Possessions', team]
        fg_poss = df.loc['FG/Poss', team]
        fga_poss = df.loc['FGA/Poss', team]
        fg_per_poss = df.loc['FG%/Poss', team]
        three_pt_poss = df.loc['3P/Poss', team]
        three_pta_poss = df.loc['3PA/Poss', team]
        three_pt_per_poss = df.loc['3P%/Poss', team]
        ft_poss = df.loc['FT/Poss', team]
        fta_poss = df.loc['FTA/Poss', team]
        ft_per_poss = df.loc['FT/Poss', team]
        orb_poss = df.loc['ORB/Poss', team]
        drb_poss = df.loc['DRB/Poss', team]
        trb_poss = df.loc['TRB/Poss', team]
        ast_poss = df.loc['AST/Poss', team]
        stl_poss = df.loc['STL/Poss', team]
        blk_poss = df.loc['BLK/Poss', team]
        tov_poss = df.loc['TOV/Poss', team]
        pf_poss = df.loc['PF/Poss', team]
        pts_poss = df.loc['PTS/Poss', team]
        return (gp,
                mp,
                pts,
                fg,
                fga,
                fg_per,
                three_pt,
                three_pta,
                three_pt_per,
                ft,
                fta,
                ft_per,
                orb,
                drb,
                trb,
                ast,
                stl,
                blk,
                tov,
                possessions,
                fg_poss,
                fga_poss,
                fg_per_poss,
                three_pt_poss,
                three_pta_poss,
                three_pt_per_poss,
                ft_poss,
                fta_poss,
                ft_per_poss,
                orb_poss,
                drb_poss,
                trb_poss,
                ast_poss,
                stl_poss,
                tov_poss,
                pf_poss,
                pts_poss,
                blk_poss)        

######################################################################################################

#STANDARD DEVIATION OF BOX SCORES - TOO MANY GAMES TO PULL
def calculate_std_deviation(mean, 
                           total_population_size):
        #TAKING RANDOMLY GENERATED FIGURES FOR STANDARD DEVIATION
        sample_data = np.random.normal(loc=mean, scale=1, size=total_population_size)

        #CALCULATE THE STANDARD DEVIATION
        std_dev_estimate = np.std(sample_data, ddof=0)
        
        return std_dev_estimate


######################################################################################################



















#OPTION BAR
with st.sidebar:
        option = option_menu(menu_title = None,
        options = ['Test', 'Teams Model', 'NBA Player Props'],
        icons = ['database-fill-gear', 'boxes', 'person'],
        default_index=2)























######################################################################################################

if option == 'Test':
        #UPLOADING FILES
        with st.expander('Upload Files'):
                upload_format = st.toggle(label='Upload Individual .CSV')
                if upload_format:
                        injury_report = st.file_uploader('Injury Report', type='csv')                
                        avg_def = st.file_uploader("League Averages Defense", type="csv")
                        avg_off = st.file_uploader("League Averages Offense", type="csv")
                        box_scores = st.file_uploader("NBA Box Scores", type="csv")
                        playerStats = st.file_uploader("NBA Player Stats", type="csv")                
                        players_roster = st.file_uploader('Players', type='csv')
                        gamelog = st.file_uploader('NBA Gamelog', type='csv')

                        #PLAYER STATS FOR CALCULATION
                        injury_report = upload_file(injury_report)
                        avg_def = upload_file(avg_def)
                        avg_off = upload_file(avg_off)
                        box_scores = upload_file(box_scores)                        
                        playerStats = upload_file(playerStats)
                        players_roster = upload_file(players_roster)
                        gamelog = upload_file(gamelog)

                else:
                        stats_zip = st.file_uploader('NBA Stats ZIP Folder', type='zip')
                        if stats_zip:
                                #EXTRACTING THE CSV FROM THE ZIP FOLDER
                                stats_zip_files = upload_file(stats_zip)
                                stats_zip_file_names = list(stats_zip_files.keys())
                                
                                #ACCESS DATAFRAME BY POSITION
                                injury_report = stats_zip_files[stats_zip_file_names[0]]
                                avg_def = stats_zip_files[stats_zip_file_names[1]]
                                avg_off = stats_zip_files[stats_zip_file_names[2]]
                                box_scores = stats_zip_files[stats_zip_file_names[3]]                   
                                playerStats = stats_zip_files[stats_zip_file_names[4]]
                                players_roster = stats_zip_files[stats_zip_file_names[5]]      
                                gamelog = stats_zip_files[stats_zip_file_names[6]] 
        
        #####################INPUTS
        with st.expander('Inputs'):
                home_team = st.selectbox('Home Team:', nba_teams)
                away_team = st.selectbox('Away Team:', nba_teams)

        ####################TEST DATAFRAMES
        with st.expander('Data'):
                st.dataframe(injury_report)
                st.dataframe(avg_def)
                st.dataframe(avg_off)
                st.dataframe(box_scores)
                st.dataframe(playerStats)
                st.dataframe(players_roster)
                st.dataframe(gamelog)
        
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
        relevant_columns = ['Player', 'FG', 'FGA', 'FG%', '3P', '3PA', '3P%', 'FT', 'FT%', 'ORB', 'DRB', 'TRB', 'AST', 'STL', 'BLK', 'TOV', 'PF', 'PTS', '+/-']
        relevant_stats = ['MP', 'FG', 'FGA', 'FG%', '3P', '3PA', '3P%', 'FT', 'FT%', 'ORB', 'DRB', 'TRB', 'AST', 'STL', 'BLK', 'TOV', 'PF', 'PTS', '+/-']
        stats_to_avg = playerStats[relevant_columns]
        stats_to_avg['MP'] = playerStats['MP'].apply(minutes_played)        
        avg_stats_by_player = stats_to_avg.groupby('Player', as_index=False).mean()

        #MERGE AVG STATS TO ROSTERS
        home_roster_injuries = home_roster_injuries.merge(avg_stats_by_player, on='Player', how='left')
        away_roster_injuries = away_roster_injuries.merge(avg_stats_by_player, on='Player', how='left')

        #RANK STATISTICS
        for stat in relevant_stats:
                home_roster_injuries[f'{stat}_Rank'] = home_roster_injuries[stat].rank(ascending=False)
                away_roster_injuries[f'{stat}_Rank'] = away_roster_injuries[stat].rank(ascending=False)

        #TEST DATAFRAMES - STORE REPORT
        home_team_cd = get_key_by_value(nba_team_cd, home_team)
        away_team_cd = get_key_by_value(nba_team_cd, away_team)
        
        home_team_gamelog = gamelog[gamelog['Tm'] == home_team_cd]
        away_team_gamelog = gamelog[gamelog['Tm'] == away_team_cd]

        with st.expander('Gamelogs'):
                st.dataframe(home_team_gamelog)
                st.dataframe(away_team_gamelog)
        
        #TEST DATAFRAMES
        with st.expander('Injury Report'):
                st.dataframe(home_roster_injuries)
                st.dataframe(away_roster_injuries)













######################################################################################################



















if option == 'Teams Model':

        #TITLE
        st.subheader('Teams Model')
        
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
        
        #UPLOADING FILES
        with st.expander('Upload Files'):
                upload_format = st.toggle(label='Upload Individual .CSV')
                if upload_format:
                        injury_report = st.file_uploader('Injury Report', type='csv')                
                        avg_def = st.file_uploader("League Averages Defense", type="csv")
                        avg_off = st.file_uploader("League Averages Offense", type="csv")
                        box_scores = st.file_uploader("NBA Box Scores", type="csv")
                        playerStats = st.file_uploader("NBA Player Stats", type="csv")                
                        players_roster = st.file_uploader('Players', type='csv')
                        gamelog = st.file_uploader('NBA Gamelog', type='csv')

                        #PLAYER STATS FOR CALCULATION
                        injury_report = upload_file(injury_report)
                        avg_def = upload_file(avg_def)
                        avg_off = upload_file(avg_off)
                        box_scores = upload_file(box_scores)                        
                        playerStats = upload_file(playerStats)
                        players_roster = upload_file(players_roster)
                        gamelog = upload_file(gamelog)

                else:
                        stats_zip = st.file_uploader('NBA Stats ZIP Folder', type='zip')
                        if stats_zip:
                                #EXTRACTING THE CSV FROM THE ZIP FOLDER
                                stats_zip_files = upload_file(stats_zip)
                                stats_zip_file_names = list(stats_zip_files.keys())
                                
                                #ACCESS DATAFRAME BY POSITION
                                injury_report = stats_zip_files[stats_zip_file_names[0]]
                                avg_def = stats_zip_files[stats_zip_file_names[1]]
                                avg_off = stats_zip_files[stats_zip_file_names[2]]
                                box_scores = stats_zip_files[stats_zip_file_names[3]]                   
                                playerStats = stats_zip_files[stats_zip_file_names[4]]
                                players_roster = stats_zip_files[stats_zip_file_names[5]]      
                                gamelog = stats_zip_files[stats_zip_file_names[6]] 

        try:
                #RENAME COLUMNS FOR CONSISTENCY & USE OF FUNCTIONS
                rename_dict = {
                        'GP': 'G',
                        'MPG': 'MP',
                        'PPG': 'PTS',
                        'FGM': 'FG',
                        'FGA': 'FGA',
                        'FG%': 'FG%',
                        '3PM': '3P',
                        '3PA': '3PA',
                        '3P%': '3P%',
                        'FTM': 'FT',
                        'FTA': 'FTA',
                        'FT%': 'FT%',
                        'ORB': 'ORB',
                        'DRB': 'DRB',
                        'RPG': 'TRB',
                        'APG': 'AST',
                        'SPG': 'STL',
                        'BPG': 'BLK',
                        'TOV': 'TOV',
                        'PF': 'PF'}
        
                avg_stats_def.rename(columns=rename_dict, inplace=True)
                avg_stats_off.rename(columns=rename_dict, inplace=True)
                
                ######################################################################################################
                
                #POSSESSIONS - OFFENSE & defense
                #96% is for Tips Out of Bounds by Defensive Players w/o Offensive Rebound
                #44% is for Not All FT's Making Up Possessions Like AND-1's, Technical Fouls, and >2 FT's per Possession
                avg_stats_off['Possessions'] = 0.96*(avg_stats_off['FGA']+avg_stats_off['TOV']+
                                                        0.44*avg_stats_off['FTA'] - avg_stats_off['ORB'])
                
        
                avg_stats_def['Possessions'] = 0.96*(avg_stats_def['FGA']+avg_stats_def['TOV']+
                                                0.44*avg_stats_def['FTA'] - avg_stats_def['ORB'])
        
                ######################################################################################################
                
                #PER POSSESSION STATISTICS
                avg_stats_off_adj = per_possession_stats(avg_stats_off)
                avg_stats_def_adj = per_possession_stats(avg_stats_def)  

                #MEDIAN OF PER OFFENSIVE POSSESSION STATISTICS (ADJ STATS)
                median_avg_stats_off_adj = avg_stats_off_adj.drop(columns='Team').median()
                median_avg_stats_off_dict = median_avg_stats_off_adj.to_dict()
                median_avg_stats_off_dict['Team'] = 'League Average'
                median_off_stats_df = pd.DataFrame([median_avg_stats_off_dict])

                #MEDIAN OF PER DEFENSIVE POSESSION STATISTICS (ADJ STATS)
                median_avg_stats_def_adj = avg_stats_def_adj.drop(columns='Team').median()
                median_avg_stats_def_dict = median_avg_stats_def_adj.to_dict()
                median_avg_stats_def_dict['Team'] = 'League Average'
                median_def_stats_df = pd.DataFrame([median_avg_stats_def_dict])
        
                ######################################################################################################
                
                #LEAGUE AVERAGES - OFFENSE
                off_results = league_avg_stats_calc(avg_stats_off)
                avg_off_mp = off_results[0]
                avg_off_fg = off_results[1]
                avg_off_fga = off_results[2]
                avg_off_fg_per = off_results[3]
                avg_off_three_pt = off_results[4]
                avg_off_three_pta = off_results[5]
                avg_off_three_pt_per = off_results[6]
                avg_off_ft = off_results[7]
                avg_off_fta = off_results[8]
                avg_off_ft_per = off_results[9]
                avg_off_orb = off_results[10]
                avg_off_drb = off_results[11]
                avg_off_trb = off_results[12]
                avg_off_ast = off_results[13]
                avg_off_stl = off_results[14]
                avg_off_blk = off_results[15]
                avg_off_tov = off_results[16]
                avg_off_foul = off_results[17]
                avg_off_pts = off_results[18]
                avg_off_poss = off_results[19]
        
                #LEAGUE AVERAGES - DEFENSE
                def_results = league_avg_stats_calc(avg_stats_def)
                avg_def_mp = def_results[0]
                avg_def_fg = def_results[1]
                avg_def_fga = def_results[2]
                avg_def_fg_per = def_results[3]
                avg_def_three_pt = def_results[4]
                avg_def_three_pta = def_results[5]
                avg_def_three_pt_per = def_results[6]
                avg_def_ft = def_results[7]
                avg_def_fta = def_results[8]
                avg_def_ft_per = def_results[9]
                avg_def_orb = def_results[10]
                avg_def_drb = def_results[11]
                avg_def_trb = def_results[12]
                avg_def_ast = def_results[13]
                avg_def_stl = def_results[14]
                avg_def_blk = def_results[15]
                avg_def_tov = def_results[16]
                avg_def_foul = def_results[17]
                avg_def_pts = def_results[18]
                avg_def_poss = def_results[19]
        
                ######################################################################################################

                #MATCHUP INPUTS
                teams = avg_stats_off['Team'].tolist()
                
                with st.expander('Inputs'):
                        col1, col2 = st.columns(2)

                        with col1:
                                #ODDS SELECTION
                                odds = st.selectbox("Odds Type:", ['American', 'Decimal'])  
                                
                                #HOME TEAM
                                home_team = st.selectbox('Home Team:', teams)                         

                        with col2:
                                #NUMBER OF SIMULATIONS
                                num_simulations = int(st.number_input("Number of Simulations:", min_value=1000, max_value=1000000, value=1000000))
                                
                                #AWAY TEAM
                                away_team = st.selectbox('Away Team:', teams, index=1)
                        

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

                ######################################################################################################
              
                #HOME & AWAY TEAM OFFENSIVE EFFICIENCY - COMPARISON
                home_team_off_adj = avg_stats_off_adj[avg_stats_off_adj['Team'] == home_team]
                away_team_off_adj = avg_stats_off_adj[avg_stats_off_adj['Team'] == away_team]                
                
                offensive_efficiency = pd.concat([home_team_off_adj, away_team_off_adj, median_off_stats_df], ignore_index=True)
                offensive_efficiency = offensive_efficiency.T
                offensive_efficiency = offensive_efficiency.set_axis(offensive_efficiency.iloc[1], axis=1)
                offensive_efficiency = offensive_efficiency.drop(offensive_efficiency.index[1])

                #HOME & AWAY TEAM DEFENSIVE EFFICIENCY - COMPARISON
                home_team_def_adj = avg_stats_def_adj[avg_stats_def_adj['Team'] == home_team]
                away_team_def_adj = avg_stats_def_adj[avg_stats_def_adj['Team'] == away_team]          

                defensive_efficiency = pd.concat([home_team_def_adj, away_team_def_adj, median_def_stats_df], ignore_index=True)
                defensive_efficiency = defensive_efficiency.T
                defensive_efficiency = defensive_efficiency.set_axis(defensive_efficiency.iloc[1], axis=1)
                defensive_efficiency = defensive_efficiency.drop(defensive_efficiency.index[1])                    
                        
                ######################################################################################################

                #OBTAIN TOTAL VARIABLES AND STORE - HOME
                off_home_stats = obtain_stats(offensive_efficiency, home_team)
                def_home_stats = obtain_stats(defensive_efficiency, home_team)
                off_away_stats = obtain_stats(offensive_efficiency, away_team)
                def_away_stats = obtain_stats(defensive_efficiency, away_team)

                #CONVERT GAMES TO INTEGERS
                off_home_games = int(off_home_stats[0])
                def_home_games = int(def_home_stats[0])
                off_away_games = int(off_away_stats[0])
                def_away_games = int(def_away_stats[0])

                st.dataframe(off_home_stats)
                st.dataframe(def_home_stats)
                st.dataframe(off_away_stats)
                st.dataframe(def_away_stats)

                #GET THE HOME TEAM AND AWAY TEAM GAMELOGS
                home_team_cd = get_key_by_value(nba_team_cd, home_team)
                away_team_cd = get_key_by_value(nba_team_cd, away_team)
                
                home_team_gamelog = gamelog[gamelog['Tm'] == home_team_cd]
                away_team_gamelog = gamelog[gamelog['Tm'] == away_team_cd]
                
                #CALCULATE OFFENSIVE STANDARD DEVIATIONS - HOME
                home_off_std_dev_mp = calculate_std_deviation(off_home_stats[1], off_home_games)
                home_off_std_dev_pts = calculate_std_deviation(off_home_stats[2], off_home_games)
                home_off_std_dev_fg = calculate_std_deviation(off_home_stats[3], off_home_games)
                home_off_std_dev_fga = calculate_std_deviation(off_home_stats[4], off_home_games)
                home_off_std_dev_fg_per = calculate_std_deviation(off_home_stats[5], off_home_games)
                home_off_std_dev_three_pt = calculate_std_deviation(off_home_stats[6], off_home_games)
                home_off_std_dev_three_pta = calculate_std_deviation(off_home_stats[7], off_home_games)
                home_off_std_dev_three_pt_per = calculate_std_deviation(off_home_stats[8], off_home_games)
                home_off_std_dev_ft = calculate_std_deviation(off_home_stats[9], off_home_games)
                home_off_std_dev_fta = calculate_std_deviation(off_home_stats[10], off_home_games)
                home_off_std_dev_ft_per = calculate_std_deviation(off_home_stats[11], off_home_games)
                home_off_std_dev_orb = calculate_std_deviation(off_home_stats[12], off_home_games)
                home_off_std_dev_drb = calculate_std_deviation(off_home_stats[13], off_home_games)
                home_off_std_dev_trb = calculate_std_deviation(off_home_stats[14], off_home_games)
                home_off_std_dev_ast = calculate_std_deviation(off_home_stats[15], off_home_games)
                home_off_std_dev_stl = calculate_std_deviation(off_home_stats[16], off_home_games)
                home_off_std_dev_blk = calculate_std_deviation(off_home_stats[17], off_home_games)
                home_off_std_dev_tov = calculate_std_deviation(off_home_stats[18], off_home_games)
                home_off_std_dev_possessions = calculate_std_deviation(off_home_stats[19], off_home_games)
                home_off_std_dev_fg_poss = calculate_std_deviation(off_home_stats[20], off_home_games)
                home_off_std_dev_fga_poss = calculate_std_deviation(off_home_stats[21], off_home_games)
                home_off_std_dev_fg_per_poss = calculate_std_deviation(off_home_stats[22], off_home_games)
                home_off_std_dev_three_pt_poss = calculate_std_deviation(off_home_stats[23], off_home_games)
                home_off_std_dev_three_pta_poss = calculate_std_deviation(off_home_stats[24], off_home_games)
                home_off_std_dev_three_pt_per_poss = calculate_std_deviation(off_home_stats[25], off_home_games)
                home_off_std_dev_ft_poss = calculate_std_deviation(off_home_stats[26], off_home_games)
                home_off_std_dev_fta_poss = calculate_std_deviation(off_home_stats[27], off_home_games)
                home_off_std_dev_ft_per_poss = calculate_std_deviation(off_home_stats[28], off_home_games)
                home_off_std_dev_orb_poss = calculate_std_deviation(off_home_stats[29], off_home_games)
                home_off_std_dev_drb_poss = calculate_std_deviation(off_home_stats[30], off_home_games)
                home_off_std_dev_trb_poss = calculate_std_deviation(off_home_stats[31], off_home_games)
                home_off_std_dev_ast_poss = calculate_std_deviation(off_home_stats[32], off_home_games)
                home_off_std_dev_stl_poss = calculate_std_deviation(off_home_stats[33], off_home_games)
                home_off_std_dev_tov_poss = calculate_std_deviation(off_home_stats[34], off_home_games)
                home_off_std_dev_pf_poss = calculate_std_deviation(off_home_stats[35], off_home_games)
                home_off_std_dev_pts_poss = calculate_std_deviation(off_home_stats[36], off_home_games)
                home_off_std_dev_blk_poss = calculate_std_deviation(off_home_stats[37], off_home_games)                

                #ESTIMATE DEFENSIVE STANDARD DEVIATIONS - HOME
                home_def_std_dev_mp = calculate_std_deviation(def_home_stats[1], def_home_games)
                home_def_std_dev_pts = calculate_std_deviation(def_home_stats[2], def_home_games)
                home_def_std_dev_fg = calculate_std_deviation(def_home_stats[3], def_home_games)
                home_def_std_dev_fga = calculate_std_deviation(def_home_stats[4], def_home_games)
                home_def_std_dev_fg_per = calculate_std_deviation(def_home_stats[5], def_home_games)
                home_def_std_dev_three_pt = calculate_std_deviation(def_home_stats[6], def_home_games)
                home_def_std_dev_three_pta = calculate_std_deviation(def_home_stats[7], def_home_games)
                home_def_std_dev_three_pt_per = calculate_std_deviation(def_home_stats[8], def_home_games)
                home_def_std_dev_ft = calculate_std_deviation(def_home_stats[9], def_home_games)
                home_def_std_dev_fta = calculate_std_deviation(def_home_stats[10], def_home_games)
                home_def_std_dev_ft_per = calculate_std_deviation(def_home_stats[11], def_home_games)
                home_def_std_dev_orb = calculate_std_deviation(def_home_stats[12], def_home_games)
                home_def_std_dev_drb = calculate_std_deviation(def_home_stats[13], def_home_games)
                home_def_std_dev_trb = calculate_std_deviation(def_home_stats[14], def_home_games)
                home_def_std_dev_ast = calculate_std_deviation(def_home_stats[15], def_home_games)
                home_def_std_dev_stl = calculate_std_deviation(def_home_stats[16], def_home_games)
                home_def_std_dev_blk = calculate_std_deviation(def_home_stats[17], def_home_games)
                home_def_std_dev_tov = calculate_std_deviation(def_home_stats[18], def_home_games)
                home_def_std_dev_possessions = calculate_std_deviation(def_home_stats[19], def_home_games)
                home_def_std_dev_fg_poss = calculate_std_deviation(def_home_stats[20], def_home_games)
                home_def_std_dev_fga_poss = calculate_std_deviation(def_home_stats[21], def_home_games)
                home_def_std_dev_fg_per_poss = calculate_std_deviation(def_home_stats[22], def_home_games)
                home_def_std_dev_three_pt_poss = calculate_std_deviation(def_home_stats[23], def_home_games)
                home_def_std_dev_three_pta_poss = calculate_std_deviation(def_home_stats[24], def_home_games)
                home_def_std_dev_three_pt_per_poss = calculate_std_deviation(def_home_stats[25], def_home_games)
                home_def_std_dev_ft_poss = calculate_std_deviation(def_home_stats[26], def_home_games)
                home_def_std_dev_fta_poss = calculate_std_deviation(def_home_stats[27], def_home_games)
                home_def_std_dev_ft_per_poss = calculate_std_deviation(def_home_stats[28], def_home_games)
                home_def_std_dev_orb_poss = calculate_std_deviation(def_home_stats[29], def_home_games)
                home_def_std_dev_drb_poss = calculate_std_deviation(def_home_stats[30], def_home_games)
                home_def_std_dev_trb_poss = calculate_std_deviation(def_home_stats[31], def_home_games)
                home_def_std_dev_ast_poss = calculate_std_deviation(def_home_stats[32], def_home_games)
                home_def_std_dev_stl_poss = calculate_std_deviation(def_home_stats[33], def_home_games)
                home_def_std_dev_tov_poss = calculate_std_deviation(def_home_stats[34], def_home_games)
                home_def_std_dev_pf_poss = calculate_std_deviation(def_home_stats[35], def_home_games)
                home_def_std_dev_pts_poss = calculate_std_deviation(def_home_stats[36], def_home_games)
                home_def_std_dev_blk_poss = calculate_std_deviation(def_home_stats[37], def_home_games)                
                
                #ESTIMATE OFFENSIVE STANDARD DEVIATIONS - AWAY
                away_off_std_dev_mp = calculate_std_deviation(off_away_stats[1], off_away_games)
                away_off_std_dev_pts = calculate_std_deviation(off_away_stats[2], off_away_games)
                away_off_std_dev_fg = calculate_std_deviation(off_away_stats[3], off_away_games)
                away_off_std_dev_fga = calculate_std_deviation(off_away_stats[4], off_away_games)
                away_off_std_dev_fg_per = calculate_std_deviation(off_away_stats[5], off_away_games)
                away_off_std_dev_three_pt = calculate_std_deviation(off_away_stats[6], off_away_games)
                away_off_std_dev_three_pta = calculate_std_deviation(off_away_stats[7], off_away_games)
                away_off_std_dev_three_pt_per = calculate_std_deviation(off_away_stats[8], off_away_games)
                away_off_std_dev_ft = calculate_std_deviation(off_away_stats[9], off_away_games)
                away_off_std_dev_fta = calculate_std_deviation(off_away_stats[10], off_away_games)
                away_off_std_dev_ft_per = calculate_std_deviation(off_away_stats[11], off_away_games)
                away_off_std_dev_orb = calculate_std_deviation(off_away_stats[12], off_away_games)
                away_off_std_dev_drb = calculate_std_deviation(off_away_stats[13], off_away_games)
                away_off_std_dev_trb = calculate_std_deviation(off_away_stats[14], off_away_games)
                away_off_std_dev_ast = calculate_std_deviation(off_away_stats[15], off_away_games)
                away_off_std_dev_stl = calculate_std_deviation(off_away_stats[16], off_away_games)
                away_off_std_dev_blk = calculate_std_deviation(off_away_stats[17], off_away_games)
                away_off_std_dev_tov = calculate_std_deviation(off_away_stats[18], off_away_games)
                away_off_std_dev_possessions = calculate_std_deviation(off_away_stats[19], off_away_games)
                away_off_std_dev_fg_poss = calculate_std_deviation(off_away_stats[20], off_away_games)
                away_off_std_dev_fga_poss = calculate_std_deviation(off_away_stats[21], off_away_games)
                away_off_std_dev_fg_per_poss = calculate_std_deviation(off_away_stats[22], off_away_games)
                away_off_std_dev_three_pt_poss = calculate_std_deviation(off_away_stats[23], off_away_games)
                away_off_std_dev_three_pta_poss = calculate_std_deviation(off_away_stats[24], off_away_games)
                away_off_std_dev_three_pt_per_poss = calculate_std_deviation(off_away_stats[25], off_away_games)
                away_off_std_dev_ft_poss = calculate_std_deviation(off_away_stats[26], off_away_games)
                away_off_std_dev_fta_poss = calculate_std_deviation(off_away_stats[27], off_away_games)
                away_off_std_dev_ft_per_poss = calculate_std_deviation(off_away_stats[28], off_away_games)
                away_off_std_dev_orb_poss = calculate_std_deviation(off_away_stats[29], off_away_games)
                away_off_std_dev_drb_poss = calculate_std_deviation(off_away_stats[30], off_away_games)
                away_off_std_dev_trb_poss = calculate_std_deviation(off_away_stats[31], off_away_games)
                away_off_std_dev_ast_poss = calculate_std_deviation(off_away_stats[32], off_away_games)
                away_off_std_dev_stl_poss = calculate_std_deviation(off_away_stats[33], off_away_games)
                away_off_std_dev_tov_poss = calculate_std_deviation(off_away_stats[34], off_away_games)
                away_off_std_dev_pf_poss = calculate_std_deviation(off_away_stats[35], off_away_games)
                away_off_std_dev_pts_poss = calculate_std_deviation(off_away_stats[36], off_away_games)
                away_off_std_dev_blk_poss = calculate_std_deviation(off_away_stats[37], off_away_games)                

                #ESTIMATE DEFENSIVE STANDARD DEVIATIONS - AWAY
                away_def_std_dev_mp = calculate_std_deviation(def_away_stats[1], def_away_games)
                away_def_std_dev_pts = calculate_std_deviation(def_away_stats[2], def_away_games)
                away_def_std_dev_fg = calculate_std_deviation(def_away_stats[3], def_away_games)
                away_def_std_dev_fga = calculate_std_deviation(def_away_stats[4], def_away_games)
                away_def_std_dev_fg_per = calculate_std_deviation(def_away_stats[5], def_away_games)
                away_def_std_dev_three_pt = calculate_std_deviation(def_away_stats[6], def_away_games)
                away_def_std_dev_three_pta = calculate_std_deviation(def_away_stats[7], def_away_games)
                away_def_std_dev_three_pt_per = calculate_std_deviation(def_away_stats[8], def_away_games)
                away_def_std_dev_ft = calculate_std_deviation(def_away_stats[9], def_away_games)
                away_def_std_dev_fta = calculate_std_deviation(def_away_stats[10], def_away_games)
                away_def_std_dev_ft_per = calculate_std_deviation(def_away_stats[11], def_away_games)
                away_def_std_dev_orb = calculate_std_deviation(def_away_stats[12], def_away_games)
                away_def_std_dev_drb = calculate_std_deviation(def_away_stats[13], def_away_games)
                away_def_std_dev_trb = calculate_std_deviation(def_away_stats[14], def_away_games)
                away_def_std_dev_ast = calculate_std_deviation(def_away_stats[15], def_away_games)
                away_def_std_dev_stl = calculate_std_deviation(def_away_stats[16], def_away_games)
                away_def_std_dev_blk = calculate_std_deviation(def_away_stats[17], def_away_games)
                away_def_std_dev_tov = calculate_std_deviation(def_away_stats[18], def_away_games)
                away_def_std_dev_possessions = calculate_std_deviation(def_away_stats[19], def_away_games)
                away_def_std_dev_fg_poss = calculate_std_deviation(def_away_stats[20], def_away_games)
                away_def_std_dev_fga_poss = calculate_std_deviation(def_away_stats[21], def_away_games)
                away_def_std_dev_fg_per_poss = calculate_std_deviation(def_away_stats[22], def_away_games)
                away_def_std_dev_three_pt_poss = calculate_std_deviation(def_away_stats[23], def_away_games)
                away_def_std_dev_three_pta_poss = calculate_std_deviation(def_away_stats[24], def_away_games)
                away_def_std_dev_three_pt_per_poss = calculate_std_deviation(def_away_stats[25], def_away_games)
                away_def_std_dev_ft_poss = calculate_std_deviation(def_away_stats[26], def_away_games)
                away_def_std_dev_fta_poss = calculate_std_deviation(def_away_stats[27], def_away_games)
                away_def_std_dev_ft_per_poss = calculate_std_deviation(def_away_stats[28], def_away_games)
                away_def_std_dev_orb_poss = calculate_std_deviation(def_away_stats[29], def_away_games)
                away_def_std_dev_drb_poss = calculate_std_deviation(def_away_stats[30], def_away_games)
                away_def_std_dev_trb_poss = calculate_std_deviation(def_away_stats[31], def_away_games)
                away_def_std_dev_ast_poss = calculate_std_deviation(def_away_stats[32], def_away_games)
                away_def_std_dev_stl_poss = calculate_std_deviation(def_away_stats[33], def_away_games)
                away_def_std_dev_tov_poss = calculate_std_deviation(def_away_stats[34], def_away_games)
                away_def_std_dev_pf_poss = calculate_std_deviation(def_away_stats[35], def_away_games)
                away_def_std_dev_pts_poss = calculate_std_deviation(def_away_stats[36], def_away_games)
                away_def_std_dev_blk_poss = calculate_std_deviation(def_away_stats[37], def_away_games)                

                #LEAGUE AVERAGES OFFENSIVE STANDARD DEVIATION
                league_off_std_dev_mp = avg_stats_off_adj['MP'].std()
                league_off_std_dev_pts = avg_stats_off_adj['PTS'].std()
                league_off_std_dev_fg = avg_stats_off_adj['FG'].std()
                league_off_std_dev_fga = avg_stats_off_adj['FGA'].std()
                league_off_std_dev_fg_per = avg_stats_off_adj['FG%'].std()
                league_off_std_dev_three_pt = avg_stats_off_adj['3P'].std()
                league_off_std_dev_three_pta = avg_stats_off_adj['3PA'].std()
                league_off_std_dev_three_pt_per = avg_stats_off_adj['3P%'].std()
                league_off_std_dev_ft = avg_stats_off_adj['FT'].std()
                league_off_std_dev_fta = avg_stats_off_adj['FTA'].std()
                league_off_std_dev_ft_per = avg_stats_off_adj['FT%'].std()
                league_off_std_dev_orb = avg_stats_off_adj['ORB'].std()
                league_off_std_dev_drb = avg_stats_off_adj['DRB'].std()
                league_off_std_dev_trb = avg_stats_off_adj['TRB'].std()
                league_off_std_dev_ast = avg_stats_off_adj['AST'].std()
                league_off_std_dev_stl = avg_stats_off_adj['STL'].std()                
                league_off_std_dev_blk = avg_stats_off_adj['BLK'].std()
                league_off_std_dev_tov = avg_stats_off_adj['TOV'].std()
                league_off_std_dev_possessions = avg_stats_off_adj['Possessions'].std()
                league_off_std_dev_fg_poss = avg_stats_off_adj['FG/Poss'].std()
                league_off_std_dev_fga_poss = avg_stats_off_adj['FGA/Poss'].std()
                league_off_std_dev_fg_per_poss = avg_stats_off_adj['FG%/Poss'].std()
                league_off_std_dev_three_pt_poss = avg_stats_off_adj['3P/Poss'].std()
                league_off_std_dev_three_pta_poss = avg_stats_off_adj['3PA/Poss'].std()
                league_off_std_dev_three_pt_per_poss = avg_stats_off_adj['3P%/Poss'].std()
                league_off_std_dev_ft_poss = avg_stats_off_adj['FT/Poss'].std()
                league_off_std_dev_fta_poss = avg_stats_off_adj['FTA/Poss'].std()
                league_off_std_dev_ft_per_poss = avg_stats_off_adj['FT%/Poss'].std()
                league_off_std_dev_orb_poss = avg_stats_off_adj['ORB/Poss'].std()
                league_off_std_dev_drb_poss = avg_stats_off_adj['DRB/Poss'].std()
                league_off_std_dev_trb_poss = avg_stats_off_adj['TRB/Poss'].std()
                league_off_std_dev_ast_poss = avg_stats_off_adj['AST/Poss'].std()
                league_off_std_dev_stl_poss = avg_stats_off_adj['STL/Poss'].std()                
                league_off_std_dev_blk_poss = avg_stats_off_adj['BLK/Poss'].std()  
                league_off_std_dev_tov_poss = avg_stats_off_adj['TOV/Poss'].std()  
                league_off_std_dev_pf_poss = avg_stats_off_adj['PF/Poss'].std()                  
                league_off_std_dev_pts_poss = avg_stats_off_adj['PTS/Poss'].std()               

                #LEAGUE AVERAGES DEFENSIVE STANDARD DEVIATION
                league_def_std_dev_mp = avg_stats_def_adj['MP'].std()
                league_def_std_dev_pts = avg_stats_def_adj['PTS'].std()
                league_def_std_dev_fg = avg_stats_def_adj['FG'].std()
                league_def_std_dev_fga = avg_stats_def_adj['FGA'].std()
                league_def_std_dev_fg_per = avg_stats_def_adj['FG%'].std()
                league_def_std_dev_three_pt = avg_stats_def_adj['3P'].std()
                league_def_std_dev_three_pta = avg_stats_def_adj['3PA'].std()
                league_def_std_dev_three_pt_per = avg_stats_def_adj['3P%'].std()
                league_def_std_dev_ft = avg_stats_def_adj['FT'].std()
                league_def_std_dev_fta = avg_stats_def_adj['FTA'].std()
                league_def_std_dev_ft_per = avg_stats_def_adj['FT%'].std()
                league_def_std_dev_orb = avg_stats_def_adj['ORB'].std()
                league_def_std_dev_drb = avg_stats_def_adj['DRB'].std()
                league_def_std_dev_trb = avg_stats_def_adj['TRB'].std()
                league_def_std_dev_ast = avg_stats_def_adj['AST'].std()
                league_def_std_dev_stl = avg_stats_def_adj['STL'].std()                
                league_def_std_dev_blk = avg_stats_def_adj['BLK'].std()
                league_def_std_dev_tov = avg_stats_def_adj['TOV'].std()
                league_def_std_dev_possessions = avg_stats_def_adj['Possessions'].std()
                league_def_std_dev_fg_poss = avg_stats_def_adj['FG/Poss'].std()
                league_def_std_dev_fga_poss = avg_stats_def_adj['FGA/Poss'].std()
                league_def_std_dev_fg_per_poss = avg_stats_def_adj['FG%/Poss'].std()
                league_def_std_dev_three_pt_poss = avg_stats_def_adj['3P/Poss'].std()
                league_def_std_dev_three_pta_poss = avg_stats_def_adj['3PA/Poss'].std()
                league_def_std_dev_three_pt_per_poss = avg_stats_def_adj['3P%/Poss'].std()
                league_def_std_dev_ft_poss = avg_stats_def_adj['FT/Poss'].std()
                league_def_std_dev_fta_poss = avg_stats_def_adj['FTA/Poss'].std()
                league_def_std_dev_ft_per_poss = avg_stats_def_adj['FT%/Poss'].std()
                league_def_std_dev_orb_poss = avg_stats_def_adj['ORB/Poss'].std()
                league_def_std_dev_drb_poss = avg_stats_def_adj['DRB/Poss'].std()
                league_def_std_dev_trb_poss = avg_stats_def_adj['TRB/Poss'].std()
                league_def_std_dev_ast_poss = avg_stats_def_adj['AST/Poss'].std()
                league_def_std_dev_stl_poss = avg_stats_def_adj['STL/Poss'].std()                
                league_def_std_dev_blk_poss = avg_stats_def_adj['BLK/Poss'].std()  
                league_def_std_dev_tov_poss = avg_stats_def_adj['TOV/Poss'].std()  
                league_def_std_dev_pf_poss = avg_stats_def_adj['PF/Poss'].std()                  
                league_def_std_dev_pts_poss = avg_stats_def_adj['PTS/Poss'].std()

                ######################################################################################################

                #PREVENT INVALID STANDARD DEVIATIONS
                home_off_std_dev_pts_poss = max(home_off_std_dev_pts_poss, 0.01)
                away_off_std_dev_pts_poss = max(away_off_std_dev_pts_poss, 0.01) 
                home_def_std_dev_pts_poss = max(home_def_std_dev_pts_poss, 0.01)
                away_def_std_dev_pts_poss = max(away_def_std_dev_pts_poss, 0.01)  
                
                #MONTE CARLO SIMULATION OF MEAN AND EFFICIENCY
                home_off_pts_simulations = np.maximum(0, np.random.normal(loc=off_home_stats[36], scale=home_off_std_dev_pts_poss, size=num_simulations))
                home_def_pts_simulations = np.maximum(0, np.random.normal(loc=def_home_stats[36], scale=home_def_std_dev_pts_poss, size=num_simulations))
                away_off_pts_simulations = np.maximum(0, np.random.normal(loc=off_away_stats[36], scale=away_off_std_dev_pts_poss, size=num_simulations))
                away_def_pts_simulations = np.maximum(0, np.random.normal(loc=def_away_stats[36], scale=away_def_std_dev_pts_poss, size=num_simulations))

                #CONVERT THE ARRAYS TO NUMPY ARRAYS FOR ELEMENT-WISE MULTIPLICATION
                home_off_array = np.array(home_off_pts_simulations)
                home_def_array = np.array(home_def_pts_simulations)
                away_off_array = np.array(away_off_pts_simulations)
                away_def_array = np.array(away_def_pts_simulations)
                
                #DIAMETRIC SUMS OFFENSIVE EFFICIENCY AND DEFENSIVE EFFICIENCY (HOME EFFICIENCY 4% HIGHER & AWAY EFFICIENCY 4% LOWER)
                home_diametric_off_efficiency = (1.04*home_off_array - median_off_stats_df.iloc[0]['PTS/Poss']) + (away_def_array - median_def_stats_df.iloc[0]['PTS/Poss']) + median_off_stats_df.iloc[0]['PTS/Poss']
                away_diametric_off_efficiency = (0.96*away_off_array - median_off_stats_df.iloc[0]['PTS/Poss']) + (home_def_array - median_def_stats_df.iloc[0]['PTS/Poss']) + median_off_stats_df.iloc[0]['PTS/Poss']

                #AVERAGE DIAMETRIC OFFENSIVE EFFICIENCY
                average_home_diametric_off_efficiency = np.mean(home_diametric_off_efficiency)
                average_away_diametric_off_efficiency = np.mean(away_diametric_off_efficiency)              
                
                #AVERAGE POSSESSIONS
                average_possessions = (home_team_off_adj.iloc[0]['Possessions'] + away_team_def_adj.iloc[0]['Possessions'] + median_off_stats_df.iloc[0]['Possessions'])/3

                #EXPECTED OUTCOME FROM STATISTICS (POINTS & SPREAD)
                home_total_pts_array = home_diametric_off_efficiency * average_possessions
                away_total_pts_array = away_diametric_off_efficiency * average_possessions
                spread = home_total_pts_array - away_total_pts_array

                #CONVERTING TO DATAFRAME FOR EASE OF DISPLAY
                simulation_df = pd.DataFrame({home_team: home_total_pts_array,
                                              away_team: away_total_pts_array,
                                              'Spread': spread
                                             })
                
                #HOME VS. AWAY SIMULATED WINS
                home_wins_count = np.sum(spread > 0)
                away_wins_count = np.sum(spread < 0)

                #AVERAGES OF THE SIMULATION
                average_spread = np.mean(home_total_pts_array - away_total_pts_array)
                average_home_pts = np.mean(home_total_pts_array)
                average_away_pts = np.mean(away_total_pts_array)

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
                
                #EXPECTED VALUE OF BETS - Converting Over Odds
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

                elif odds == "Decimal":
                        home_ml_decimal_odds = home_money_line
                        away_ml_decimal_odds = away_money_line
                        cover_spread_decimal_odds = cover_spread_line
                        not_cover_spread_decimal_odds = not_cover_spread_line
                
                #EXPECTED VALUE MONEYLINE
                home_expected_value = (home_win_per * home_ml_decimal_odds * 10) - (away_win_per * 10)
                away_expected_value = (away_win_per * away_ml_decimal_odds * 10) - (home_win_per * 10)

                #EXPECTED VALUE SPREAD
                spread_covered_expected_value = (spread_covered_per * cover_spread_decimal_odds * 10) - (not_cover_spread_decimal_odds * 10)
                spread_not_covered_expected_value = (spread_not_covered_per * not_cover_spread_decimal_odds * 10) - (cover_spread_decimal_odds * 10)

                #KELLY CRITERION - Divided by 4 For Optimal Betting Size
                home_team_kelly = ((home_ml_decimal_odds * home_win_per - away_win_per) / home_ml_decimal_odds)/4
                away_team_kelly = ((away_ml_decimal_odds * away_win_per - home_win_per) / away_ml_decimal_odds)/4
                cover_spread_kelly = ((cover_spread_decimal_odds * spread_covered_per - spread_not_covered_per) / cover_spread_decimal_odds)/4
                not_cover_spread_kelly = ((not_cover_spread_decimal_odds * spread_not_covered_per - spread_covered_per) / not_cover_spread_decimal_odds)/4
                
                ######################################################################################################
                
                with st.expander('Results'):
                        st.markdown('**EV: Higher is Better**')                        
                        #EXPECTED VALUE CALCULATION
                        home_colour = "green" if home_expected_value >= 0 else "red"
                        away_colour = "green" if away_expected_value >= 0 else "red"
                        cover_spread_colour = "green" if spread_covered_expected_value >= 0 else "red"
                        not_cover_spread_colour = "green" if spread_not_covered_expected_value >= 0 else "red"                        

                        #MARKDOWN EFFICIENCIES
                        st.markdown(f'{home_team} Money Line EV (Bet +ve Values): <span style="color:{home_colour};">{round(home_expected_value, 2)}</span>', 
                                    unsafe_allow_html=True)
                        st.markdown(f'{away_team} Money Line EV (Bet +ve Values): <span style="color:{away_colour};">{round(away_expected_value, 2)}</span>', 
                                    unsafe_allow_html=True)
                        st.markdown(f'Cover Spread EV (Bet +ve Values): <span style="color:{cover_spread_colour};">{round(spread_covered_expected_value, 2)}</span>', 
                                    unsafe_allow_html=True)                        
                        st.markdown(f'Not Cover Spread EV (Bet +ve Values): <span style="color:{not_cover_spread_colour};">{round(spread_not_covered_expected_value, 2)}</span>', 
                                    unsafe_allow_html=True)                            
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
                        st.write(f'{home_team} Kelly Criterion: {round(home_team_kelly*100, 2)}%')
                        st.write(f'{away_team} Kelly Criterion: {round(away_team_kelly*100, 2)}%')
                        st.write(f'Cover Spread Kelly Criterion: {round(cover_spread_kelly*100, 2)}%')
                        st.write(f'Not Cover Spread Kelly Criterion: {round(not_cover_spread_kelly*100, 2)}%')

                ######################################################################################################
                
                with st.expander('Team Tables'):
                        st.write('Home vs. Away Offensive Efficiency:')
                        st.dataframe(offensive_efficiency)
                        st.divider()
                        
                        st.write('Home vs. Away Defensive Efficiency:')
                        st.dataframe(defensive_efficiency)

                ######################################################################################################

                with st.expander('Gamelogs'):
                        st.markdown(f'**{home_team} Gamelogs**')
                        st.dataframe(home_team_gamelog)
                        st.divider()

                        st.markdown(f'**{away_team} Gamelogs**')                        
                        st.dataframe(away_team_gamelog)

                ######################################################################################################
                
                with st.expander('Simulation'):
                        st.write('Spread Simulation')
                        st.dataframe(simulation_df)

        except AttributeError as e:
                 st.warning(f"Please Upload Files")               






























######################################################################################################




























elif option == 'NBA Player Props':

        #TITLE
        st.subheader('NBA Player Props')
        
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
        
        #UPLOADING FILES
        with st.expander('Upload Files'):
                upload_format = st.toggle(label='Upload Individual .CSV')
                if upload_format:
                        injury_report = st.file_uploader('Injury Report', type='csv')                
                        avg_def = st.file_uploader("League Averages Defense", type="csv")
                        avg_off = st.file_uploader("League Averages Offense", type="csv")
                        box_scores = st.file_uploader("NBA Box Scores", type="csv")
                        playerStats = st.file_uploader("NBA Player Stats", type="csv")                
                        players_roster = st.file_uploader('Players', type='csv')
                        gamelog = st.file_uploader('NBA Gamelog', type='csv')

                        #PLAYER STATS FOR CALCULATION
                        injury_report = upload_file(injury_report)
                        avg_def = upload_file(avg_def)
                        avg_off = upload_file(avg_off)
                        box_scores = upload_file(box_scores)                        
                        playerStats = upload_file(playerStats)
                        players_roster = upload_file(players_roster)
                        gamelog = upload_file(gamelog)

                else:
                        stats_zip = st.file_uploader('NBA Stats ZIP Folder', type='zip')
                        if stats_zip:
                                #EXTRACTING THE CSV FROM THE ZIP FOLDER
                                stats_zip_files = upload_file(stats_zip)
                                stats_zip_file_names = list(stats_zip_files.keys())
                                
                                #ACCESS DATAFRAME BY POSITION
                                injury_report = stats_zip_files[stats_zip_file_names[0]]
                                avg_def = stats_zip_files[stats_zip_file_names[1]]
                                avg_off = stats_zip_files[stats_zip_file_names[2]]
                                box_scores = stats_zip_files[stats_zip_file_names[3]]                   
                                playerStats = stats_zip_files[stats_zip_file_names[4]]
                                players_roster = stats_zip_files[stats_zip_file_names[5]]
                                gamelog = stats_zip_files[stats_zip_file_names[6]]


        ######################################################################################################
        
        try:
                #TEAM STATS FOR POINTS
                avg_stats_def = avg_def
                avg_stats_off = avg_off  
                
                players_roster = replace_names(players_roster, 'Current Team', roster_replacement_dict)
                playerStats = replace_names(playerStats, 'Player', names_replacement_dict)
                unique_players = playerStats['Player'].unique()
        
                #POSSESSIONS - OFFENSE & DEFENSE
                #96% is for Tips Out of Bounds by Defensive Players w/o Offensive Rebound
                #44% is for Not All FT's Making Up Possessions Like AND-1's, Technical Fouls, and >2 FT's per Possession
                avg_off['Possessions'] = 0.96*(avg_off['FGA']+avg_off['TOV']+
                                                        0.44*avg_off['FTA'] - avg_off['ORB'])
                       
                avg_def['Possessions'] = 0.96*(avg_def['FGA']+avg_def['TOV']+
                                                0.44*avg_def['FTA'] - avg_def['ORB'])

                ######################################################################################################
                
                #AVERAGE STATS
                avg_off = per_possession_stats(avg_off)
                avg_def = per_possession_stats(avg_def)     

                ######################################################################################################
               
                #LEAGUE AVERAGES - OFFENSE
                off_results = league_avg_stats_calc(avg_off)
                avg_off_mp = off_results[0]
                avg_off_fg = off_results[1]
                avg_off_fga = off_results[2]
                avg_off_fg_per = off_results[3]
                avg_off_three_pt = off_results[4]
                avg_off_three_pta = off_results[5]
                avg_off_three_pt_per = off_results[6]
                avg_off_ft = off_results[7]
                avg_off_fta = off_results[8]
                avg_off_ft_per = off_results[9]
                avg_off_orb = off_results[10]
                avg_off_drb = off_results[11]
                avg_off_trb = off_results[12]
                avg_off_ast = off_results[13]
                avg_off_stl = off_results[14]
                avg_off_blk = off_results[15]
                avg_off_tov = off_results[16]
                avg_off_foul = off_results[17]
                avg_off_pts = off_results[18]
                avg_off_poss = off_results[19]
                
                #LEAGUE AVERAGES - DEFENSE
                def_results = league_avg_stats_calc(avg_def)
                avg_def_mp = def_results[0]
                avg_def_fg = def_results[1]
                avg_def_fga = def_results[2]
                avg_def_fg_per = def_results[3]
                avg_def_three_pt = def_results[4]
                avg_def_three_pta = def_results[5]
                avg_def_three_pt_per = def_results[6]
                avg_def_ft = def_results[7]
                avg_def_fta = def_results[8]
                avg_def_ft_per = def_results[9]
                avg_def_orb = def_results[10]
                avg_def_drb = def_results[11]
                avg_def_trb = def_results[12]
                avg_def_ast = def_results[13]
                avg_def_stl = def_results[14]
                avg_def_blk = def_results[15]
                avg_def_tov = def_results[16]
                avg_def_foul = def_results[17]
                avg_def_pts = def_results[18]
                avg_def_poss = def_results[19]
                
                #PACE - AVERAGE
                avg_off_pace = avg_off_poss
                avg_def_pace = avg_def_poss
                
                ######################################################################################################
                
                #INPUTS
                with st.expander('Inputs'):                       
                        #ADDING COLUMNS
                        col1, col2 = st.columns(2)

                        #COLUMN 1 OF DATA
                        with col1:
                                #ODDS TYPE
                                odds = st.selectbox("Odds Type:", ['American', 'Decimal'])
                                
                                #PLAYER PROPS SELECTION
                                player_prop = st.selectbox("Player Prop:", props)
                                
                                #SELECTED PLAYER
                                selected_player = st.selectbox('Select Player:', unique_players)
                                playerStats_df = playerStats[playerStats['Player'] == selected_player]

                                #PROP LINES
                                try:
                                        selected_props = float(st.text_input("Player Prop Line", value="10"))
                                except:
                                        st.error('Player Prop Inputted Invalid')


                        
                        #COLUMN 2 OF DATA
                        with col2:   
                                #NUMBER OF SIMULATIONS
                                num_simulations = int(st.number_input("Number of Simulations:", min_value=1000, max_value=1000000, value=1000000))

                                #TEAM
                                team_cd = playerStats_df['Tm'].iloc[-1]
                                team = nba_team_cd[team_cd]
                                st.write("Team:")
                                st.write(team)   

                                #OPPONENT
                                opponent = st.selectbox("Opponent:", nba_teams)
                                
                                #HOME OR AWAY TEAM
                                home_or_away = st.selectbox("Home or Away:", ['Home', 'Away'])
                                if home_or_away == 'Home':
                                        home_team = team
                                        away_team = opponent
                                elif home_or_away == 'Away':
                                        home_team = opponent
                                        away_team = team
                        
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
                home_team_row_off = avg_off[avg_off['Team'] == home_team].iloc[0]
                away_team_row_off = avg_off[avg_off['Team'] == away_team].iloc[0]
                home_team_row_def = avg_def[avg_def['Team'] == home_team].iloc[0]
                away_team_row_def = avg_def[avg_def['Team'] == away_team].iloc[0]
                
                team_pace = (home_team_row_off['Possessions'] + away_team_row_def['Possessions'])/2
                away_team_pace = (away_team_row_off['Possessions'] + home_team_row_def['Possessions'])/2
      
                ######################################################################################################
        
                #PLAYER PROP PASSED AS A VARIABLE (3PM EXCEPTION)
                if player_prop == '3PM':
                        result = player_prop_calculation(playerStats_df, home_or_away, team_pace, 
                                                    avg_off_pace, avg_def_pace, median_min, std_min,
                                                   num_simulations, last_three_median_min,
                                                   last_three_std_min, foul_out_per, selected_props=selected_props, 
                                                         stat='3P')
                        
                        count_above_threshold = result[0]
                        count_below_threshold = result[1]
                        stat_median = result[2]
                        min_median = result[3]
                        pace_adj_array = result[4]
                        player_stats = result[5]   
                
                else:
                        result = player_prop_calculation(playerStats_df, home_or_away, team_pace, 
                                                    avg_off_pace, avg_def_pace, median_min, std_min,
                                                   num_simulations, last_three_median_min,
                                                   last_three_std_min, foul_out_per, selected_props=selected_props,
                                                   stat=player_prop)
                        
                        count_above_threshold = result[0]
                        count_below_threshold = result[1]
                        stat_median = result[2]
                        min_median = result[3]
                        pace_adj_array = result[4]
                        player_stats = result[5]                       
                                             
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
                over_expected_value = (over_per * ol_decimal_odds * 10) - (under_per * 10)
                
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
                
                under_expected_value = (under_per * ul_decimal_odds * 10) - (over_per * 10)
                
                #KELLY CRITERION - Under Odds (Divided by 4 For Optimal Betting Size)
                kelly_criterion_under = ((ul_decimal_odds * under_per - over_per) / ul_decimal_odds)/4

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
                relevant_columns = ['Player', 'FG', 'FGA', 'FG%', '3P', '3PA', '3P%', 'FT', 'FT%', 'ORB', 'DRB', 'TRB', 'AST', 'STL', 'BLK', 'TOV', 'PF', 'PTS', '+/-']
                relevant_stats = ['MP', 'FG', 'FGA', 'FG%', '3P', '3PA', '3P%', 'FT', 'FT%', 'ORB', 'DRB', 'TRB', 'AST', 'STL', 'BLK', 'TOV', 'PF', 'PTS', '+/-']
                stats_to_avg = playerStats[relevant_columns]
                stats_to_avg['MP'] = playerStats['MP'].apply(minutes_played)        
                avg_stats_by_player = stats_to_avg.groupby('Player', as_index=False).mean()
        
                #MERGE AVG STATS TO ROSTERS
                home_roster_injuries = home_roster_injuries.merge(avg_stats_by_player, on='Player', how='left')
                away_roster_injuries = away_roster_injuries.merge(avg_stats_by_player, on='Player', how='left')
      
                #RANK STATISTICS
                for stat in relevant_stats:
                        home_roster_injuries[f'{stat}_Rank'] = home_roster_injuries[stat].rank(ascending=False)
                        away_roster_injuries[f'{stat}_Rank'] = away_roster_injuries[stat].rank(ascending=False)

                #CLEAN UP DATAFRAMES
                home_roster_injuries.drop(columns=['Current Team'], inplace=True)
                away_roster_injuries.drop(columns=['Current Team'], inplace=True)                

                ######################################################################################################  
                
                with st.expander('Results'):
                        st.markdown('**EV: Higher is Better**')
                        #CONDITIONAL FORMATTING FOR THE COLOURS
                        over_colour = "green" if over_expected_value >= 0 else "red"
                        under_colour = "green" if under_expected_value >= 0 else "red"

                        #MARKDOWN OF THE COLOURS
                        st.markdown(f'Over Expected Value (Bet +ve Values): <span style="color:{over_colour};">{round(over_expected_value,4)}</span>', 
                                    unsafe_allow_html=True)
                        st.markdown(f'Under Expected Value (Bet +ve Values): <span style="color:{under_colour};">{round(under_expected_value,4)}</span>', 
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
                        st.write(f"Kelly Criterion Over: {round(kelly_criterion_over,4)}")
                        st.write(f"Kelly Criterion Under: {round(kelly_criterion_under,4)}")
                        st.divider()
                        
                        st.markdown('**Pace**')
                        st.write(f"Team Pace: {round(team_pace,2)}")
                        if home_or_away == 'Home':
                                st.write(f"League Avg Home Team Pace: {round(avg_off_pace,2)}")
                        elif home_or_away == 'Away':
                                st.write(f"League Avg Away Team Pace: {round(avg_def_pace,2)}") 

                with st.expander('Injury Report'):
                        st.markdown('**Player Team**')
                        st.dataframe(home_roster_injuries)
                        st.divider()

                        st.markdown('**Opponent Team**')
                        st.dataframe(away_roster_injuries)
                
                with st.expander('Player Table'):
                        st.dataframe(player_stats)
                        
                with st.expander('Simulation'):
                        pace_adj_df = pd.DataFrame(pace_adj_array, columns = [player_prop])
                        st.dataframe(pace_adj_df)                                
        
        except (TypeError, NameError):
                st.warning(f"Please Upload Files")
