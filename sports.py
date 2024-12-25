#LIBRARIES
from datetime import datetime, timedelta
import datetime as dt
from io import BytesIO
import json
from levers import *
from nba_teams import *
import numpy as np
import pandas as pd
from props import *
import random
import re
from replacement_names import *
import requests
from scipy.stats import zscore
import sportsdataverse as sdv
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
#DEFINED FUNCTIONS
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

#REDISTRIBUTE MINUTES OUT
def redistribute_stats(injury_df, 
                       relevant_stats,
                       player_column, 
                       general_pos_column,
                       stat_weights,
                       injured_players):

        #GENERALIZED POSITIONS FOR STAT WEIGHTS
        injury_df['General_Pos'] = injury_df[general_pos_column].apply(general_position)
                               
        #RANKING STATISTICS
        for stat in relevant_stats:
                #ADDING FILL NA WITH 0
                injury_df[stat] = injury_df[stat].fillna(0)
                
                #TEAM-RANKED STATISTICS
                injury_df[f'{stat}_Team_Rank'] = injury_df[stat].rank(ascending=False)

                #POSITION-RANKED STATISTICS
                injury_df[f'{stat}_Position_Rank'] = injury_df[stat].rank(ascending=False)

                #GET STATS TO REDISTRIBUTE FOR ALL INJURED PLAYERS
                for injured_player in injured_players:
                
                        #GET INJURED PLAYER'S STATS
                        player_stats = injury_df.loc[injury_df[player_column] == injured_player, relevant_stats]

                        #GET THE STAT TO REDISTRIBUTE
                        stat_to_redistribute = player_stats[stat].values[0]

                        #SKIP REDISTRIBUTION IF THE STAT IS ZERO
                        if stat_to_redistribute == 0 or pd.isna(stat_to_redistribute):
                                continue

                        #FILTER OUT THE INJURED PLAYER(S) FROM DATAFRAME FOR REDISTRIBUTION
                        filtered_injury_df = injury_df[~injury_df[player_column].isin(injured_players)]

                        #EXCLUDE PLAYERS WHO HAVE 0 OR NAAN FOR THEIR SPECIFIC STAT
                        filtered_injury_df = filtered_injury_df[filtered_injury_df[stat] != 0]
                        filtered_injury_df = filtered_injury_df[~filtered_injury_df[stat].isna()]
                
                        #NORMALIZE THE WEIGHTS
                        filtered_injury_df[f'{stat}_Weight'] = filtered_injury_df[f'{stat}_Position_Rank'] / filtered_injury_df[f'{stat}_Position_Rank'].sum()
                
                        #REDISTRIBuTE THE MINUTES
                        injury_df.loc[filtered_injury_df.index, stat] += filtered_injury_df[f'{stat}_Weight'] * stat_to_redistribute    
                
                #MINUTES BY POSITION
                if stat == 'MP':
                        #NORMALIZE THE MINUTES
                        total_min = injury_df['MP'].sum()
                        max_min = 48 * len(injury_df)
                        if total_min > max_min:
                                injury_df['MP'] *= max_min / total_min
          
        return injury_df
        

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

#PER POSSESSION TEAM STATS (PACE ADJUSTED STATS) FUNCTION
def per_possession_stats(df):
        columns_to_create = {
                'FG/Poss': ['FG', 'Possessions'],
                'FGA/Poss': ['FGA', 'Possessions'],
                'FG%/Poss': ['FG/Poss', 'FGA/Poss'],
                '3PM/Poss': ['3PM', 'Possessions'],
                '3PA/Poss': ['3PA', 'Possessions'],
                '3P%/Poss': ['3PM/Poss', '3PA/Poss'],
                'FT/Poss': ['FT', 'Possessions'],
                'FTA/Poss': ['FTA', 'Possessions'],
                'FT%/Poss': ['FT/Poss', 'FTA/Poss'],
                'ORB/Poss': ['ORB', 'Possessions'],
                'DRB/Poss': ['DRB', 'Possessions'],
                'TRB/Poss': ['TRB', 'Possessions'],
                'AST/Poss': ['AST', 'Possessions'],
                'STL/Poss': ['STL', 'Possessions'],
                'BLK/Poss': ['BLK', 'Possessions'],
                'TOV/Poss': ['TOV', 'Possessions'],
                'PF/Poss': ['PF', 'Possessions'],
                'PTS/Poss': ['PTS', 'Possessions'],
                'Tm_PTS/Poss': ['Tm_PTS', 'Possessions'],
                'Opp_PTS/Poss': ['Opp_PTS', 'Possessions']
                }

        #ITERATE OVER THE DICTIONARY TO COMPUTER PER-POSSESSION STATS
        for new_col, (numerator_cols, denominator_cols) in columns_to_create.items():
                try:
                        #ENSURE THE NECESSARY COLUMNS EXIST IN THE DATAFRAME
                        df[new_col] = df[numerator_cols] / df[denominator_cols]
                except KeyError:
                        #SKIP CALCULATION IF REQUIRED COLUMNS ARE MISSING
                        pass
                except ZeroDivisionError:
                        #SET TO 0 OR HANDLE DIVISION BY 0
                        df[new_col] = 0
                        
        return df

######################################################################################################

#LEAGUE AVERAGE STATS FUNCTION
def league_avg_stats_calc(df):
        avg_mp = df['MP'].median()
        avg_fg = df['FG'].median()
        avg_fga = df['FGA'].median()
        avg_fg_per = df['FG%'].median()
        avg_three_pt = df['3PM'].median()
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
def obtain_stats(df, team):
        gp = df.loc['G', team]
        mp = df.loc['MP', team]
        pts = df.loc['PTS', team]
        fg = df.loc['FG', team]
        fga = df.loc['FGA', team]
        fg_per = df.loc['FG%', team]
        three_pt = df.loc['3PM', team]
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
        three_pt_poss = df.loc['3PM/Poss', team]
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

######################################################################################################

#HELPER FUNCTION TO MAP LEAGUE AVERAGE STATS TO DICTIONARY
def map_league_avg_stats(results):
        keys = [#AGGREGATE STATISTICS
                "mp", "fg", "fga", "fg_per", "three_pt", "three_pta", "three_pt_per", 
                "ft", "fta", "ft_per", "orb", "drb", "trb", "ast", "stl", "blk", 
                "tov", "foul", "pts", "poss",

                #PER POSSESSION STATISTICS
                "fg/poss", "fga/poss", "fg_per/poss", "three_pt/poss", "three_pta/poss", 
                "three_pt_per/poss", "ft/poss", "fta/poss", "ft_per/poss", "orb/poss", "drb/poss", 
                "trb/poss", "ast/poss", "stl/poss", "blk/poss", "tov/poss", "foul/poss", "pts/poss"                
                ]
        
        #Access Example: avg_def_stats['mp'] if it was stored in avg_def_stats as a df
        return dict(zip(keys, results))

######################################################################################################

def calculate_zscores(df, columns):
    #APPLY ZSCORES TO SPECIFIC COLUMNS
    df[columns] = df[columns].apply(zscore)
    
    #FILTER OUT OUTLIERS
    df = df[(df[columns].abs() < 3).all(axis=1)]
    return df

######################################################################################################

#SIMuLATION FUNCTION TO SIMULATE THE AVERAGE BOX SCORES BASED ON OFFENSIVE DIAMETRIC EFFICIENCIES
def scores_simulation(#UPLOAD FILES
                        injury_report, 
                        avg_stats_def,
                        avg_stats_off,
                        box_scores,                       
                        playerStats,
                        players_roster,
                        gamelog,

                        #INPUTS
                        num_simulations,
                        home_team,
                        away_team,

                        #ADDITIONAL LIST INPUTS
                        nba_team_cd
                        ):

        ######################################################################################################
        #INITIAL - DATA CLEANSING
        ######################################################################################################
                                
        #GET THE HOME TEAM AND AWAY TEAM GAMELOGS
        home_team_cd = get_key_by_value(nba_team_cd, home_team)
        away_team_cd = get_key_by_value(nba_team_cd, away_team)
        
        home_team_gamelog = gamelog[gamelog['Tm'] == home_team_cd]
        away_team_gamelog = gamelog[gamelog['Tm'] == away_team_cd]

        #RENAME COLUMNS IN AVERAGE AWAY AND HOME STATS AND GANELOGS
        avg_stats_def.rename(columns=rename_dict, inplace=True)
        avg_stats_off.rename(columns=rename_dict, inplace=True)
        home_team_gamelog.rename(columns=rename_dict, inplace=True)
        away_team_gamelog.rename(columns=rename_dict, inplace=True)

        ######################################################################################################
        #POSSESSIONS - CALCULATIONS
        # 96% IS FOR TIPS OUT OF BOUNDS BY DEFENSIVE PLAYERS W/O OFFENSIVE REBOUND
        # 44% IS FOR NOT ALL FT'S MAKING UP POSSESSIONS LIKE AND-1'S, TECHNICAL FOULS, AND >2 FT'S PER POSSESSION
        ######################################################################################################

        avg_stats_off['Possessions'] = adj_ob_tips*(avg_stats_off['FGA']+avg_stats_off['TOV']+
                                        adj_ft_poss*avg_stats_off['FTA'] - avg_stats_off['ORB'])
        
        avg_stats_def['Possessions'] = adj_ob_tips*(avg_stats_def['FGA']+avg_stats_def['TOV']+
                                        adj_ft_poss*avg_stats_def['FTA'] - avg_stats_def['ORB'])

        home_team_gamelog['Possessions'] = adj_ob_tips*(home_team_gamelog['FGA']+home_team_gamelog['TOV']+
                                        adj_ft_poss*home_team_gamelog['FTA'] - home_team_gamelog['ORB'])

        away_team_gamelog['Possessions'] = adj_ob_tips*(away_team_gamelog['FGA']+away_team_gamelog['TOV']+
                                        adj_ft_poss*away_team_gamelog['FTA'] - away_team_gamelog['ORB'])

        ######################################################################################################
        #PER-POSSESSION STATISTICS - CALCULATION
        ######################################################################################################

        #PER POSSESSION STATISTICS
        avg_stats_off_adj = per_possession_stats(avg_stats_off)
        avg_stats_def_adj = per_possession_stats(avg_stats_def)  
        home_team_gamelog_adj = per_possession_stats(home_team_gamelog)
        away_team_gamelog_adj = per_possession_stats(away_team_gamelog)

        #REMOVING OUTLIERS FROM THE DATA
        home_team_gamelog_adj = calculate_zscores(df=home_team_gamelog_adj, columns=team_stats_columns)
        away_team_gamelog_adj = calculate_zscores(df=away_team_gamelog_adj, columns=team_stats_columns)        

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
        #LEAGUE AVERAGES - CALCULATION
        ######################################################################################################
        
        #LEAGUE AVERAGES - OFFENSE
        off_results = league_avg_stats_calc(avg_stats_off_adj)
        avg_league_off_stats_dict = map_league_avg_stats(off_results)

        #LEAGUE AVERAGES - DEFENSE
        def_results = league_avg_stats_calc(avg_stats_def_adj)
        avg_league_def_stats_dict = map_league_avg_stats(def_results)

        ######################################################################################################
        #OFFENSIVE EFFICIENCY HOME & AWAY - CALCULATION
        ######################################################################################################
      
        #HOME & AWAY TEAM MEAN OFFENSIVE EFFICIENCY - COMPARISON
        home_team_off_adj = avg_stats_off_adj[avg_stats_off_adj['Team'] == home_team]
        away_team_off_adj = avg_stats_off_adj[avg_stats_off_adj['Team'] == away_team]                
        
        offensive_efficiency = pd.concat([home_team_off_adj, away_team_off_adj, median_off_stats_df], ignore_index=True)
        offensive_efficiency = offensive_efficiency.T
        offensive_efficiency = offensive_efficiency.set_axis(offensive_efficiency.iloc[1], axis=1)
        offensive_efficiency = offensive_efficiency.drop(offensive_efficiency.index[1])

        #HOME & AWAY TEAM MEAN DEFENSIVE EFFICIENCY - COMPARISON
        home_team_def_adj = avg_stats_def_adj[avg_stats_def_adj['Team'] == home_team]
        away_team_def_adj = avg_stats_def_adj[avg_stats_def_adj['Team'] == away_team]          

        defensive_efficiency = pd.concat([home_team_def_adj, away_team_def_adj, median_def_stats_df], ignore_index=True)
        defensive_efficiency = defensive_efficiency.T
        defensive_efficiency = defensive_efficiency.set_axis(defensive_efficiency.iloc[1], axis=1)
        defensive_efficiency = defensive_efficiency.drop(defensive_efficiency.index[1])                    
        
        ######################################################################################################
        #MEDIAN & STD STATISTICS HOME & AWAY - CALCULATION
        ######################################################################################################

        #OBTAIN MEAN STATS FOR HOME & AWAY DEF & OFF
        avg_off_home_stats = obtain_stats(offensive_efficiency, home_team)
        avg_def_home_stats = obtain_stats(defensive_efficiency, home_team)
        avg_off_away_stats = obtain_stats(offensive_efficiency, away_team)
        avg_def_away_stats = obtain_stats(defensive_efficiency, away_team)

        #AVERAGE HOME & AWAY DEF & OFF PTS/POSSESSION
        avg_off_home_pts_poss = avg_off_home_stats[36]
        avg_def_home_pts_poss = avg_def_home_stats[36]
        avg_off_away_pts_poss = avg_off_away_stats[36]
        avg_def_away_pts_poss = avg_def_away_stats[36]

        #CALCULATE OFFENSIVE STANDARD DEVIATIONS - HOME/AWAY/LEAGUE AVG
        off_gamelog_excluded_columns = ['Date', '@', 'Opp', 'W/L', 'Opp_PTS',
                                        'Opp_FG', 'Opp_FGA', 'Opp_FG%',
                                        'Opp_3PM', 'Opp_3PA', 'Opp_3P%',
                                        'Opp_FT', 'Opp_FTA', 'Opp_FT%',
                                        'Opp_ORB', 'Opp_TRB', 'Opp_STL',
                                        'Opp_AST', 'Opp_STL', 'Opp_BLK',
                                        'Opp_TOV', 'Opp_PF', 'Tm'
                                        ]

        def_gamelog_excluded_columns = ['Date', '@', 'Opp', 'W/L', 'Tm_PTS',
                                        'FG', 'FGA', 'FG%',
                                        '3PM', '3PA', '3P%',
                                        'FT', 'FTA', 'FT%',
                                        'ORB', 'TRB', 'STL',
                                        'AST', 'STL', 'BLK',
                                        'TOV', 'PF', 'Tm'
                                        ]

        league_avg_excluded_columns = ['Rk', 'Team', 'G', 'MP']

        #HOME GAMELOG COLUMNS FOR CALCULATION
        home_off_gamelog_adj_columns = [col for col in home_team_gamelog_adj.columns if col not in off_gamelog_excluded_columns]
        home_def_gamelog_adj_columns = [col for col in home_team_gamelog_adj.columns if col not in def_gamelog_excluded_columns]

        #AWAY GAMELOG COLUMNS FOR CALCULATION
        away_off_gamelog_adj_columns = [col for col in away_team_gamelog_adj.columns if col not in off_gamelog_excluded_columns]
        away_def_gamelog_adj_columns = [col for col in away_team_gamelog_adj.columns if col not in def_gamelog_excluded_columns]

        #LEAGUE AVERAGE COLUMNS FOR CALCULATION
        league_avg_off_columns = [col for col in avg_stats_off_adj.columns if col not in league_avg_excluded_columns]
        league_avg_def_columns = [col for col in avg_stats_def_adj.columns if col not in league_avg_excluded_columns]
        
        #CALCUATION OF STANDARD DEVIATION FOR HOME DEF AND OFF STATS
        home_off_std_devs = calculate_all_std_deviations(team_df = home_team_gamelog_adj, stat_column = home_off_gamelog_adj_columns, prefix = 'home_off')
        home_def_std_devs = calculate_all_std_deviations(team_df = home_team_gamelog_adj, stat_column = home_def_gamelog_adj_columns, prefix = 'home_def')

        #CALCUATION OF STANDARD DEVIATION FOR AWAY DEF AND OFF STATS                                                                 
        away_off_std_devs = calculate_all_std_deviations(team_df = away_team_gamelog_adj, stat_column = away_off_gamelog_adj_columns, prefix = 'away_off')
        away_def_std_devs = calculate_all_std_deviations(team_df = away_team_gamelog_adj, stat_column = away_def_gamelog_adj_columns, prefix = 'away_def')   

        #CALCULATION OF LEAGUE AVERAGE HOME AND DEF STATS
        league_off_std_devs = calculate_all_std_deviations(team_df = avg_stats_off_adj, stat_column = league_avg_off_columns, prefix = 'league_avg_off')
        league_off_std_devs = calculate_all_std_deviations(team_df = avg_stats_def_adj, stat_column = league_avg_def_columns, prefix = 'league_avg_def')

        ######################################################################################################
        #PRECAUTIONS FOR MODEL
        ######################################################################################################

        #PREVENT INVALID STANDARD DEVIATIONS
        home_off_std_dev_pts_poss = max(home_off_std_devs['home_off_std_dev_Tm_PTS/Poss'], 0.01)
        away_off_std_dev_pts_poss = max(away_off_std_devs['away_off_std_dev_Tm_PTS/Poss'], 0.01)
        home_def_std_dev_pts_poss = max(home_def_std_devs['home_def_std_dev_Opp_PTS/Poss'], 0.01)
        away_def_std_dev_pts_poss = max(away_def_std_devs['away_def_std_dev_Opp_PTS/Poss'], 0.01)
                                
        #TRY/EXCEPT BLOCK SO SAME TEAM IS NOT SELECTED
        try:
                #MONTE CARLO SIMULATION OF MEAN AND EFFICIENCY
                home_off_pts_simulations = np.maximum(0, np.random.normal(loc=avg_off_home_pts_poss, scale=home_off_std_dev_pts_poss, size=num_simulations))
                home_def_pts_simulations = np.maximum(0, np.random.normal(loc=avg_def_home_pts_poss, scale=home_def_std_dev_pts_poss, size=num_simulations))
                away_off_pts_simulations = np.maximum(0, np.random.normal(loc=avg_off_away_pts_poss, scale=away_off_std_dev_pts_poss, size=num_simulations))
                away_def_pts_simulations = np.maximum(0, np.random.normal(loc=avg_def_away_pts_poss, scale=away_def_std_dev_pts_poss, size=num_simulations))
        except:
                st.warning(f"Same Team Cannot be Selected")

        ######################################################################################################
        #ARRAY MULTIPLICATION IN MONTE CARLO SIMULATION - CALCULATION
        ######################################################################################################
                                
        #CONVERT THE ARRAYS TO NUMPY ARRAYS FOR ELEMENT-WISE MULTIPLICATION
        home_off_array = np.array(home_off_pts_simulations)
        home_def_array = np.array(home_def_pts_simulations)
        away_off_array = np.array(away_off_pts_simulations)
        away_def_array = np.array(away_def_pts_simulations)
     
        #DIAMETRIC SUMS OFFENSIVE EFFICIENCY AND DEFENSIVE EFFICIENCY (HOME EFFICIENCY 4% HIGHER & AWAY EFFICIENCY 4% LOWER)
        home_diametric_off_efficiency = (adj_home_off_eff*home_off_array - median_off_stats_df.iloc[0]['PTS/Poss']) + (away_def_array - median_def_stats_df.iloc[0]['PTS/Poss']) + median_off_stats_df.iloc[0]['PTS/Poss']
        away_diametric_off_efficiency = (adj_away_off_eff*away_off_array - median_off_stats_df.iloc[0]['PTS/Poss']) + (home_def_array - median_def_stats_df.iloc[0]['PTS/Poss']) + median_off_stats_df.iloc[0]['PTS/Poss']

        #AVERAGE DIAMETRIC OFFENSIVE EFFICIENCY
        average_home_diametric_off_efficiency = np.mean(home_diametric_off_efficiency)
        average_away_diametric_off_efficiency = np.mean(away_diametric_off_efficiency)              

        #AVERAGE POSSESSIONS
        average_possessions = (home_team_off_adj.iloc[0]['Possessions'] + away_team_def_adj.iloc[0]['Possessions'] + median_off_stats_df.iloc[0]['Possessions'])/3

        #EXPECTED OUTCOME FROM STATISTICS (POINTS & SPREAD)
        home_total_pts_array = home_diametric_off_efficiency * average_possessions
        away_total_pts_array = away_diametric_off_efficiency * average_possessions
        spread = home_total_pts_array - away_total_pts_array

        ######################################################################################################
        #FINAL CALCULATIONS & RETURN DICT
        ######################################################################################################
                                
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

        #RESULT DICT - STORING RESULTS IN DICTIONARY FOR EASY CALLING
        result_dict = {
                        'home_team_gamelog_adj': home_team_gamelog_adj,
                        'away_team_gamelog_adj': away_team_gamelog_adj,
                        'avg_stats_off_adj': avg_stats_off_adj,
                        'avg_stats_def_adj': avg_stats_def_adj,
                        'median_off_stats_df': median_off_stats_df,
                        'median_def_stats_df': median_def_stats_df,
                        'avg_league_off_stats_dict': avg_league_off_stats_dict,
                        'avg_league_def_stats_dict': avg_league_def_stats_dict,
                        'home_off_array': home_off_array,
                        'home_def_array': home_def_array,
                        'away_off_array': away_off_array,
                        'away_def_array': away_def_array,
                        'offensive_efficiency': offensive_efficiency,
                        'defensive_efficiency': defensive_efficiency,
                        'home_total_pts_array': home_total_pts_array,
                        'away_total_pts_array': away_total_pts_array,
                        'average_home_diametric_off_efficiency': average_home_diametric_off_efficiency,
                        'average_away_diametric_off_efficiency': average_away_diametric_off_efficiency,
                        'spread': spread,
                        'simulation_df': simulation_df,
                        'home_wins_count': home_wins_count,
                        'away_wins_count': away_wins_count,
                        'average_spread': average_spread,
                        'average_home_pts': average_home_pts,
                        'average_away_pts': average_away_pts
                        }

        return result_dict

######################################################################################################

#CALCULATING GAME DENSITY FACTOR
def calculate_game_density_factor(df):
        game_density_factors = []

        #ITERATE OVER ROW AND CALCULATE THE GAME DENSITY FACTOR
        for index, row in df.iterrows():
                current_date = row['GameDate']

                #GET THE DATES OF GAMES WITHIN 7 DAYS FROM CURRENT DATE
                games_in_past_week = df[(df['GameDate'] <= current_date) & (df['GameDate'] > current_date - timedelta(days=7))]

                #CALCULATE THE GAME DENSITY FACTOR
                game_density_factor = len(games_in_past_week) / 7
                game_density_factors.append(game_density_factor)

        #ADD GAME DENSITY FACTOR COLUMN TO DATAFRAME
        df['Game_Density_Factor'] = game_density_factors

        return df

######################################################################################################

#PLAYER PROP CALCULATIONS
def player_prop_calculation(playerStats_df,
                            injury_df,
                            home_total_pts_array,
                            away_total_pts_array,
                            home_or_away, 
                            team_pace, 
                            avg_off_pace, 
                            avg_def_pace, 
                            num_simulations, 
                            selected_props,
                            selected_player,
                            stat):

        ######################################################################################################
        #FATIGUE FACTOR - CALCULATION
        ######################################################################################################
                                    
        playerStats_df['GameDate'] = pd.to_datetime(playerStats_df['GameDate'], format='%d/%m/%y')
        playerStats_df = calculate_game_density_factor(playerStats_df)                            
        latest_game_density_factor = playerStats_df['Game_Density_Factor'].iloc[-1]

        #IF THE LATEST GAME DENSITY FACTOR IS > THRESHOLD THEN APPLY FATIGUE FACTOR
        if latest_game_density_factor >= game_density_factor_threshold:
                fatigue_factor = True

        else:
                fatigue_factor = False

        ######################################################################################################
        #SPECIFIC STAT ADJUSTMENTS - CALCULATIONS
        ######################################################################################################
                                    
        #POINTS, 3PM, REBOUNDS, ASSISTS, BLOCKS, STEALS, TURNOVERS
        if stat in ('PTS', '3PM', 'TRB', 'AST', 'BLK', 'STL', 'TOV'):
                if fatigue_factor:
                        #CALCULATING THE FATIGUE IMPACT ON INDIVIDUAL STATS  
                        fatigue_impact = fatigue_effects[stat]
                        playerStats_df[f'{stat}/Min'] = (playerStats_df[stat] * (1 - fatigue_impact)) / \
                                                        (playerStats_df['MP'] * (1 - fatigue_effects['MP']))
                        injury_df[stat] = injury_df[stat] * (1 - fatigue_impact)
                        injury_df['MP'] = injury_df['MP'] * (1 - fatigue_effects['MP'])
                else:
                        playerStats_df[f'{stat}/Min'] = playerStats_df[stat] / playerStats_df['MP']                 
                
        #POINTS/ASSISTS/REBOUNDS
        elif stat == 'PTS_AST_TRB':
                if fatigue_factor:
                        playerStats_df[f'{stat}/Min'] = (playerStats_df['PTS'] * (1 - fatigue_effects['PTS']) + \
                                                         playerStats_df['AST'] * (1 - fatigue_effects['AST']) + \
                                                         playerStats_df['TRB'] * (1 - fatigue_effects['TRB'])) / \
                                                         (playerStats_df['MP'] * (1 - fatigue_effects['MP']))
                        injury_df[stat] = injury_df['PTS'] * (1 - fatigue_effects['PTS']) + \
                                          injury_df['AST'] * (1 - fatigue_effects['AST']) + \
                                          injury_df['TRB'] * (1 - fatigue_effects['TRB'])   
                        injury_df['MP'] = injury_df['MP'] * (1 - fatigue_effects['MP'])                        
                else:        
                        playerStats_df[f'{stat}/Min'] = (playerStats_df['PTS'] + playerStats_df['AST'] + playerStats_df['TRB']) / playerStats_df['MP']
                        injury_df[stat] = injury_df['PTS'] + injury_df['AST'] + injury_df['TRB']

        #POINTS/ASSISTS
        elif stat == 'PTS_AST':
                if fatigue_factor:
                        playerStats_df[f'{stat}/Min'] = (playerStats_df['PTS'] * (1 - fatigue_effects['PTS']) + \
                                                         playerStats_df['AST'] * (1 - fatigue_effects['AST'])) / \
                                                         (playerStats_df['MP'] * (1 - fatigue_effects['MP']))
                        injury_df[stat] = injury_df['PTS'] * (1 - fatigue_effects['PTS']) + \
                                          injury_df['AST'] * (1 - fatigue_effects['AST'])
                        injury_df['MP'] = injury_df['MP'] * (1 - fatigue_effects['MP'])                        
                else:
                        playerStats_df[f'{stat}/Min'] = (playerStats_df['PTS'] + playerStats_df['AST']) / playerStats_df['MP']
                        injury_df[stat] = injury_df['PTS'] + injury_df['AST']
                                    
        #ASSISTS/REBOUNDS
        elif stat == 'AST_TRB':
                if fatigue_factor:
                        playerStats_df[f'{stat}/Min'] = (playerStats_df['AST'] * (1 - fatigue_effects['AST']) + \
                                                         playerStats_df['TRB'] * (1 - fatigue_effects['TRB'])) / \
                                                         (playerStats_df['MP'] * (1 - fatigue_effects['MP']))     
                        injury_df[stat] = injury_df['AST'] * (1 - fatigue_effects['AST']) + \
                                          injury_df['TRB'] * (1 - fatigue_effects['TRB']) 
                        injury_df['MP'] = injury_df['MP'] * (1 - fatigue_effects['MP'])                        
                else:
                        playerStats_df[f'{stat}/Min'] = (playerStats_df['AST'] + playerStats_df['TRB']) / playerStats_df['MP']     
                        injury_df[stat] = injury_df['AST'] + injury_df['TRB']
                                    
        #POINTS/REBOUNDS
        elif stat == 'PTS_TRB':
                if fatigue_factor:
                        playerStats_df[f'{stat}/Min'] = (playerStats_df['PTS'] * (1 - fatigue_effects['PTS']) + \
                                                         playerStats_df['TRB'] * (1 - fatigue_effects['TRB'])) / \
                                                         (playerStats_df['MP'] * (1 - fatigue_effects['MP']))       
                        injury_df[stat] = injury_df['PTS'] * (1 - fatigue_effects['PTS']) + \
                                          injury_df['TRB'] * (1 - fatigue_effects['TRB'])
                        injury_df['MP'] = injury_df['MP'] * (1 - fatigue_effects['MP'])                        
                else:
                        playerStats_df[f'{stat}/Min'] = (playerStats_df['PTS'] + playerStats_df['TRB']) / playerStats_df['MP']   
                        injury_df[stat] = injury_df['PTS'] + injury_df['TRB']

        #STEALS/BLOCKS
        elif stat == 'STL_BLK':
                if fatigue_factor:
                        playerStats_df[f'{stat}/Min'] = (playerStats_df['STL'] * (1 - fatigue_effects['STL']) + \
                                                         playerStats_df['BLK'] * (1 - fatigue_effects['BLK'])) / \
                                                         (playerStats_df['MP'] * (1 - fatigue_effects['MP']))        
                        injury_df[stat] = injury_df['STL'] * (1 - fatigue_effects['STL']) + \
                                          injury_df['BLK'] * (1 - fatigue_effects['BLK'])  
                        injury_df['MP'] = injury_df['MP'] * (1 - fatigue_effects['MP'])                        
                else:
                        playerStats_df[f'{stat}/Min'] = (playerStats_df['STL'] + playerStats_df['BLK']) / playerStats_df['MP']       
                        injury_df[stat] = injury_df['STL'] + injury_df['BLK']      
                                    
        ######################################################################################################
        #FOUL-OUT PERCENTAGE - CALCULATION
        ######################################################################################################
                                    
        foul_out_percentage = foul_out_per(playerStats_df, 'PF')

        ######################################################################################################
        #LEAGUE AVERAGES - PACE - CALCULATION
        ######################################################################################################  
                                    
        #DEFINING LEAGUE AVERAGES
        if home_or_away == "Home":
                pace_adj = team_pace / avg_off_pace
        else:
                pace_adj = team_pace / avg_def_pace

        ######################################################################################################
        #MONTE CARLO SIMULATION FOR STAT PREDICTION
        #SIMULATION OF MINUTES IN 3 SEPARATE CATEGORIES
        # 1. NORMAL DISTRIBUTION - NORMAL MEDIAN & STANDARD DEVIATION
        # 2. NORMAL DISTRIBUTION (LAST-3 WEIGHTED) - LAST-3 MEDIAN & STANDARD DEVIATION
        # 3. NORMAL DISTRIBUTION (INJURY REDISTRIBUTION) - REDISTRIBUTED MEDIAN & NORMAL STANDARD DEVIATION
        ######################################################################################################                

        ######################################################################################################
        # 1. NORMAL DISTRIBUTION - NORMAL MEDIAN & STANDARD DEVIATION
        ######################################################################################################

        #MEDIAN MINUTES & STD DEVIATION - NORMAL DISTRIBUTION
        median_min = playerStats_df['MP'].median()
        std_min = playerStats_df['MP'].std()

        #MEDIAN STAT/MIN & STD DEVIATION
        median_stat_min = playerStats_df[f'{stat}/Min'].median()
        std_stat_min = playerStats_df[f'{stat}/Min'].std()
                                    
        #SIMULATION
        minutes_simulations = np.maximum(0, np.random.normal(loc=median_min, scale=std_min, size=num_simulations))
        stat_min_simulations = np.maximum(0, np.random.normal(loc=median_stat_min, scale=std_stat_min, size=num_simulations))
        
        ######################################################################################################
        # 2. NORMAL DISTRIBUTION (LAST-3 WEIGHTED) - LAST-3 MEDIAN & STANDARD DEVIATION
        ######################################################################################################

        #MEDIAN MINUTES & STD DEVIATION - LAST-3 GAMES
        last_three_median_min = playerStats_df['MP'][-3:].median()
        last_three_std_min = playerStats_df['MP'][-3:].std()

        #MEDIAN STAT/MIN & STD DEVIATION - LAST 3 GAMES
        last_three_median_stat_min = playerStats_df.tail(3)[f'{stat}/Min'].median()
        last_three_std_stat_min = playerStats_df.tail(3)[f'{stat}/Min'].std()
                                    
        #SIMULATION
        minutes_last3_simulations = np.maximum(0, np.random.normal(loc=last_three_median_min, scale=last_three_std_min, size=num_simulations))
        stat_min_last3_simulations = np.maximum(0, np.random.normal(loc=last_three_median_stat_min, scale=last_three_std_stat_min, size=num_simulations))

        ######################################################################################################
        # 3. NORMAL DISTRIBUTION (INJURY REDISTRIBUTION) - REDISTRIBUTED MEDIAN & NORMAL STANDARD DEVIATION
        ######################################################################################################

        #MEDIAN MINUTES & STD DEVIATION - INJURY REDISTRIBUTION
        injury_median_min = injury_df.loc[injury_df['Player'] == selected_player, 'MP']
        injury_std_min = std_min

        #MEDIAN STAT/MIN & STD DEVIATION - INJURY REDISTRIBUTION
        injury_median_stat = injury_df.loc[injury_df['Player'] == selected_player, stat]
        injury_median_stat_min = injury_median_stat / injury_median_min
        injury_std_stat_min = std_stat_min

        st.write(injury_median_min)
        st.write(injury_std_min)
                                    
        #SIMULATION
        injury_minutes_simulations = np.maximum(0, np.random.normal(loc=injury_median_min, scale=injury_std_min, size=num_simulations))
        injury_stat_min_simulations = np.maximum(0, np.random.normal(loc=injury_median_stat_min, scale=injury_std_stat_min, size=num_simulations))
                                    
        ######################################################################################################
        #WEIGHTED-AVERAGE OF MINUTES & STAT/MIN INCLUDING FOUL-OUT PERCENTAGE
        ######################################################################################################                                    

        #MINUTES WEIGHTING
        minutes_weighted_simulations = (1 - foul_out_percentage) * (
                                       (1 - last_three_weighting - injury_weighting) * minutes_simulations + 
                                        last_three_weighting * minutes_last3_simulations +
                                        injury_weighting * injury_minutes_simulations
                                       )
                                    
        #STAT/MIN WEIGHTING - (1 - FOUL-OUT PERCENTAGE) x WEIGHTED MINUTES (REGULAR, LAST-3, INJURIES)        
        stat_min_weighted_simulations = (1 - foul_out_percentage) * (
                                        (1 - last_three_weighting - injury_weighting) * stat_min_simulations + 
                                         last_three_weighting * stat_min_last3_simulations +
                                         injury_weighting * injury_stat_min_simulations
                                        )
        
        #CONVERT TO ARRAYS FOR ELEMENT-WISE MULTIPLICATION
        minutes_array = np.array(minutes_weighted_simulations)
        stat_min_array = np.array(stat_min_weighted_simulations)
        game_simulation_array = np.column_stack([minutes_array, stat_min_array, home_total_pts_array, away_total_pts_array])

        ######################################################################################################                                    
        #RESULTS CRITERIA - RESULTS OF MONTE CARLO SIMULATION ARE FURTHER ADJUSTED FOR THE FOLLOWING:
        # 1. BLOWOUTS OF TEAMS REDUCING MINUTES
        # 2. PACE ADJUSTMENT OF PER-POSSESSION STATISTICS
        ######################################################################################################
                                    
        ######################################################################################################
        #CRITERIA #1 - BLOWOUTS OF TEAMS REDUCING MINUTES
        ######################################################################################################

        #CONDITION - PTS DIFFERENCE > 25
        pts_difference = np.abs(game_simulation_array[:, 2] - game_simulation_array[:, 3])

        #PTS CONDITIONS
        pts_conditions = {
                            min_threshold_30: pts_difference > min_threshold_30,
                           }
                                    
        #APPLY CONDITIONS DYNAMICALLY
        for pts_diff, pts_condition in pts_conditions.items():
                for min_val, max_val in min_ranges:
                        #CONDITION MIN
                        min_condition = (game_simulation_array[:, 0] >= min_val) & (game_simulation_array[:, 0] < max_val)

                        #COMBINE THE ADJUSTMENTS FOR BOTH THE POINT AND MIN
                        combined_condition = pts_condition & min_condition

                        #DEFINING THE ADJUSTMENT +/- ON CONDITION
                        adjustment = min_adj[min_val]
                        
                        #APPLYING THE ADJUSTMENT TO MINUTES ARRAY OF GAME SIMULATION ARRAY
                        game_simulation_array[:, 0][combined_condition] += adjustment

        ######################################################################################################                                    
        #CRITERIA #2 - PACE ADJUSTED STATISTICS
        ######################################################################################################
                                    
        #CONDITION - PACE x ADJUSTED MINUTES x SIMULATED STAT/MIN    
        pace_adj_array = pace_adj * game_simulation_array[:, 0] * game_simulation_array[:, 1]

        ######################################################################################################                                    
        #FINAL CALCULATIONS AND RETURN DICT
        ######################################################################################################
                                    
        #MEDIAN CALCULATIONS
        stat_median = np.median(pace_adj_array)
        min_median = np.median(game_simulation_array[:, 0])

        #COUNT ABOVE THRESHOLD
        count_above_threshold = np.count_nonzero(pace_adj_array > selected_props)
        count_below_threshold = np.count_nonzero(pace_adj_array <= selected_props)

        #COMBINING FINAL SIMULATION ARRAY
        pace_adj_array_reshaped = pace_adj_array.reshape(-1, 1)
        final_game_simulation_array = np.concatenate((pace_adj_array_reshaped, game_simulation_array), axis=1)
                                    
        #RESULT DICT - STORING RESULTS IN DICTIONARY FOR EASY CALLING
        result_dict = {
                        'count_above_threshold': count_above_threshold,
                        'count_below_threshold': count_below_threshold,
                        'stat_median': stat_median,
                        'min_median': min_median,
                        'pace_adj_array': pace_adj_array,
                        'final_game_simulation_array': final_game_simulation_array,
                        'player_stats': playerStats_df,                
                        }

        return result_dict

######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################

######################################################################################################
#TEST FUNCTION
######################################################################################################

if option == 'Research':
        st.write(dir(sdv))
        
        #NCAAB BOX SCORES
        team_boxscores = sdv.mbb.load_mbb_team_boxscore(seasons=2025)
        mbb_boxscores = pd.DataFrame(team_boxscores)

        st.dataframe(mbb_boxscores)
        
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

        #TEST INJURY REPORT
        injury_report['Injury Tag'] = extract_delimiter_dataframe(df = injury_report, 
                                               column_name = 'Description', 
                                               delimiter = ' -'
                                              )
        
        #INPUTS
        with st.expander('Inputs'):
                #SELECT TEAMS
                home_team = st.selectbox('Home Team:', nba_teams)
                away_team = st.selectbox('Away Team:', nba_teams)
                
                #SELECTED PLAYER
                unique_players = playerStats['Player'].unique()
                selected_player = st.selectbox('Select Player:', unique_players)

                
        #TEST DATAFRAMES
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
        relevant_columns = ['Player', 'FG', 'FGA', 'FG%', '3PM', '3PA', '3P%', 'FT', 'FT%', 'ORB', 'DRB', 'TRB', 'AST', 'STL', 'BLK', 'TOV', 'PF', 'PTS']
        relevant_stats = ['MP', 'FG', 'FGA', 'FG%', '3PM', '3PA', '3P%', 'FT', 'FT%', 'ORB', 'DRB', 'TRB', 'AST', 'STL', 'BLK', 'TOV', 'PF', 'PTS']
        stats_to_avg = playerStats[relevant_columns]
        stats_to_avg['MP'] = playerStats['MP'].apply(minutes_played)        
        avg_stats_by_player = stats_to_avg.groupby('Player', as_index=False).mean()

        #MERGE AVG STATS TO ROSTERS
        home_roster_injuries = home_roster_injuries.merge(avg_stats_by_player, on='Player', how='left')
        away_roster_injuries = away_roster_injuries.merge(avg_stats_by_player, on='Player', how='left')
        injury_list = [selected_player]
                
        home_roster_injuries = redistribute_stats(injury_df=home_roster_injuries,
                                                  relevant_stats=relevant_stats,
                                                  player_column='Player',
                                                  general_pos_column='Pos',
                                                  stat_weights=stat_pos_weights,
                                                  injured_players=injury_list
                                                 )

        away_roster_injuries = redistribute_stats(injury_df=away_roster_injuries,
                                                  relevant_stats=relevant_stats,
                                                  player_column='Player',
                                                  general_pos_column='Pos',
                                                  stat_weights=stat_pos_weights,
                                                  injured_players=injury_list
                                                 )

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
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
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
                        avg_def = st.file_uploader("League Averages Defense", type="csv")
                        avg_off = st.file_uploader("League Averages Offense", type="csv")
                        box_scores = st.file_uploader("NBA Box Scores", type="csv")
                        playerStats = st.file_uploader("NBA Player Stats", type="csv")                
                        players_roster = st.file_uploader('Players', type='csv')
                        gamelog = st.file_uploader('NBA Gamelog', type='csv')

                        #READ FILE
                        injury_report = upload_file(injury_report)
                        avg_stats_def = upload_file(avg_def)
                        avg_stats_off = upload_file(avg_off)
                        box_scores = upload_file(box_scores)                        
                        playerStats = upload_file(playerStats)
                        players_roster = upload_file(players_roster)
                        gamelog = upload_file(gamelog)

                else:
                        #ZIP UPLOAD FORMAT
                        stats_zip = st.file_uploader('NBA Stats ZIP Folder', type='zip')
                        if stats_zip:
                                #EXTRACTING THE CSV FROM THE ZIP FOLDER
                                stats_zip_files = upload_file(stats_zip)
                                stats_zip_file_names = list(stats_zip_files.keys())
                                
                                #READ CSV FROM ZIP FILE
                                injury_report = stats_zip_files[stats_zip_file_names[0]]
                                avg_stats_def = stats_zip_files[stats_zip_file_names[1]]
                                avg_stats_off = stats_zip_files[stats_zip_file_names[2]]
                                box_scores = stats_zip_files[stats_zip_file_names[3]]                   
                                playerStats = stats_zip_files[stats_zip_file_names[4]]
                                players_roster = stats_zip_files[stats_zip_file_names[5]]      
                                gamelog = stats_zip_files[stats_zip_file_names[6]] 

        try: 
                #EXTRACTING TEAMS
                teams = avg_stats_off['Team'].tolist()
                gamelog = replace_col_names(gamelog, rename_dict)
                avg_def = replace_col_names(avg_def, rename_dict)
                avg_off = replace_col_names(avg_off, rename_dict)
                
                ######################################################################################################
                #INPUTS
                ######################################################################################################
                
                #INPUTS   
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
                scores_simulation_dict = scores_simulation(#UPLOAD FILES
                                                                injury_report=injury_report, 
                                                                avg_stats_def=avg_stats_def,
                                                                avg_stats_off=avg_stats_off,
                                                                box_scores=box_scores,                       
                                                                playerStats=playerStats,
                                                                players_roster=players_roster,
                                                                gamelog=gamelog,
                        
                                                                #INPUTS
                                                                num_simulations=num_simulations,
                                                                home_team=home_team,
                                                                away_team=away_team,
                        
                                                                #ADDITIONAL LIST INPUTS
                                                                nba_team_cd=nba_team_cd
                                                                )
                
                #DEFINING VARIABLES FROM FUNCTION FOR REMAINING CALCULATION
                home_team_gamelog_adj = scores_simulation_dict['home_team_gamelog_adj']
                away_team_gamelog_adj = scores_simulation_dict['away_team_gamelog_adj']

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
                        st.markdown(f'**{home_team} Gamelogs**')
                        st.dataframe(home_team_gamelog_adj)
                        st.divider()

                        st.markdown(f'**{away_team} Gamelogs**')                        
                        st.dataframe(away_team_gamelog_adj)
                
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
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
######################################################################################################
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
                #REPLACEMENT COLUMNS FOR EASE OF USE                
                players_roster = replace_names(players_roster, 'Current Team', roster_replacement_dict)
                injury_report = replace_col_names(injury_report, rename_dict)
                playerStats = replace_col_names(playerStats, rename_dict)
                playerStats = replace_names(playerStats, 'Player', names_replacement_dict)
                gamelog = replace_col_names(gamelog, rename_dict)
                avg_def = replace_col_names(avg_def, rename_dict)
                avg_off = replace_col_names(avg_off, rename_dict)
                                
                unique_players = playerStats['Player'].unique()

                #ADDING INJURY REPORT TAGS
                injury_report['Injury Tag'] = extract_delimiter_dataframe(df = injury_report, 
                                       column_name = 'Description', 
                                       delimiter = ' -'
                                      )
                
                ######################################################################################################
                #INPUTS
                ######################################################################################################
                
                #INPUTS
                with st.expander('Inputs'): 
                        #COLUMNS
                        col1, col2 = st.columns(2)
        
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
                                        selected_props = float(st.text_input("Player Prop Line:", value="10"))
                                except:
                                        st.error('Player Prop Inputted Invalid')
        
                        with col2:   
                                #NUMBER OF SIMULATIONS
                                num_simulations = int(st.number_input("Number of Simulations:", min_value=1000, max_value=1000000, value=1000000))

                                #BANKROLL SIZE FOR OPTIMUM BETTING SIZE - PARTIAL KELLY CRITERION
                                bankroll = float(st.text_input("Bankroll:", value="100"))
                                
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

                                #WARNING TAGS
                                #TOTAL GAMES PLAYED < 15
                                if len(playerStats_df) < 15:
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
                scores_simulation_dict = scores_simulation(#UPLOAD FILES
                                                                injury_report=injury_report, 
                                                                avg_stats_def=avg_def,
                                                                avg_stats_off=avg_off,
                                                                box_scores=box_scores,                       
                                                                playerStats=playerStats,
                                                                players_roster=players_roster,
                                                                gamelog=gamelog,
                        
                                                                #INPUTS
                                                                num_simulations=num_simulations,
                                                                home_team=home_team,
                                                                away_team=away_team,
                        
                                                                #ADDITIONAL LIST INPUTS
                                                                nba_team_cd=nba_team_cd
                                                                )

                #AVERAGE LEAGUE PER POSSESSION OFFENSIVE AND DEFENSIVE STATISTICS 
                avg_off = scores_simulation_dict['avg_stats_off_adj']
                avg_def = scores_simulation_dict['avg_stats_def_adj']
                
                #DEFINING VARIABLES FROM FUNCTION FOR REMAINING CALCULATION
                home_team_gamelog_adj = scores_simulation_dict['home_team_gamelog_adj']
                away_team_gamelog_adj = scores_simulation_dict['away_team_gamelog_adj']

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

                #LEAGUE AVERAGE STATS
                avg_league_off_stats_dict = scores_simulation_dict['avg_league_off_stats_dict']
                avg_league_def_stats_dict = scores_simulation_dict['avg_league_def_stats_dict'] 

                ######################################################################################################
                #PACE & MINUTES PLAYED - DEFINED VARIABLES
                ######################################################################################################   
               
                #LEAGUE AVERAGES - OFFENSE & DEFENSE
                avg_off_pace = avg_league_off_stats_dict['poss']
                avg_def_pace = avg_league_def_stats_dict['poss']                             

                #TEAM PACE - DEFINING VARIABLES
                home_team_row_off = avg_off[avg_off['Team'] == home_team].iloc[0]
                away_team_row_off = avg_off[avg_off['Team'] == away_team].iloc[0]
                home_team_row_def = avg_def[avg_def['Team'] == home_team].iloc[0]
                away_team_row_def = avg_def[avg_def['Team'] == away_team].iloc[0]

                #HOME TEAM PACE & AWAY TEAM PACE
                team_pace = (home_team_row_off['Possessions'] + away_team_row_def['Possessions'])/2
                away_team_pace = (away_team_row_off['Possessions'] + home_team_row_def['Possessions'])/2

                #MINUTES PLAYED
                playerStats_df['MP'] = playerStats_df['MP'].apply(minutes_played)
                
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
                stats_to_avg = playerStats[relevant_columns]
                stats_to_avg['MP'] = playerStats['MP'].apply(minutes_played)        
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
                result = player_prop_calculation(playerStats_df=playerStats_df,
                                                 injury_df=player_injury_df,
                                                 home_total_pts_array=home_total_pts_array,
                                                 away_total_pts_array=away_total_pts_array,                                                         
                                                 home_or_away=home_or_away, 
                                                 team_pace=team_pace, 
                                                 avg_off_pace=avg_off_pace, 
                                                 avg_def_pace=avg_def_pace, 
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
                                st.write(f"League Avg Home Team Pace: {round(avg_off_pace,2)}")
                        elif home_or_away == 'Away':
                                st.write(f"League Avg Away Team Pace: {round(avg_def_pace,2)}") 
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
                st.warning(f"Please Upload Files")
