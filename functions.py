from datetime import datetime, timedelta
import datetime as dt
import json
from nba_teams import *
import numpy as np
import pandas as pd
from props import props
import random
import re
import requests
import statistics
import streamlit as st
import time

######################################################################################################

#DEFINED FUNCTIONS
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
def foul_out_per(df, column_name):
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
                try:  
                        if file_extension == "csv":
                                csv_file = pd.read_csv(file_data, encoding='latin1')

                        else:
                                st.error("Unsupported file format")
                except Exception as e:
                        st.error(f"Error: {e}")
                return csv_file
        else:
                pass

######################################################################################################

#PLAYER PROP CALCULATIONS
def player_prop_calculation(playerStats_df, home_or_away, team_pace, 
                            avg_off_pace, avg_def_pace, median_min, std_min,
                           num_simulations, last_three_median_min,
                           last_three_std_min, foul_out_per, stat):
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
def obtain_stats(df, team):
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
def estimate_std_deviation(mean, total_population_size):
        #TAKING RANDOMLY GENERATED FIGURES FOR STANDARD DEVIATION
        sample_data = np.random.normal(loc=mean, size=total_population_size)

        #CALCULATE THE SQUARED DIFFERENCES FROM THE MEAN
        squared_diff = np.sum((sample_data - mean)**2)

        #ESTIMATE THE STANDARD DEVIATION
        std_dev_estimate = np.sqrt(squared_diff / total_population_size)
        
        return std_dev_estimate
