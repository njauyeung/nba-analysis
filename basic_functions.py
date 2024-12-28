#LIBRARIES
import pandas as pd
import numpy as np
import streamlit as st
import datetime as dt
from datetime import datetime, timedelta
from io import BytesIO
from names_props_list import *
from scipy.stats import zscore
import sportsdataverse as sdv
import zipfile

######################################################################################################
# DEFINED FUNCTIONS
######################################################################################################

#LEAGUE AVERAGE - OFFENSIVE POSSESSIONS - AWAY
def calc_possessions(df, adj_ob_tips, adj_ft_poss):
        df['Possessions'] = adj_ob_tips * (df['FGA'] + df['TOV'] + adj_ft_poss * df['FTA'] - df['ORB'])
        return df

######################################################################################################

#LEAGUE AVERAGE - CALCULATE MEDIAN STATISTICS
def calc_median_stats(df, drop_cols):       
        df_adj = df.drop(columns=drop_cols).median()
        df_adj_dict = df_adj.to_dict()
        df_adj_dict['Team'] = 'League Average'
        new_df = pd.DataFrame([df_adj_dict])
        return new_df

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
                games_in_past_week = df[(df['GameDate'] <= current_date) & (df['GameDate'] > current_date - timedelta(days=7))]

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
#SPORTSDATAVERSE API FUNCTIONS
######################################################################################################

#FUNCTION TO GET BASKETBALL DATA FROM SPORTSDATAVERSE API (NBA & NCAAB)
def get_teams_data(league_selection, season):      
        ######################################################################################################
        #NBA & NCAAB SELECTION
        ######################################################################################################
        
        if league_selection == 'mbb':
                teams = sdv.mbb.espn_mbb_teams(return_as_pandas=True)
                team_gamelogs = sdv.mbb.load_mbb_team_boxscore(seasons=season, return_as_pandas=True)
                
        elif league_selection == 'nba':
                teams = sdv.nba.espn_nba_teams(return_as_pandas=True)
                team_gamelogs = sdv.nba.load_nba_team_boxscore(seasons=season, return_as_pandas=True)
                
        ######################################################################################################
        #TEAM NAMES - LIST
        ######################################################################################################

        teams = teams.drop(columns=bb_teams_drop_cols).rename(columns=bb_col_headers)
        teams['Team_ID'] = teams['Team_ID'].astype(str)
        teams_list = teams['Team_Name'].tolist()

        ######################################################################################################
        #TEAM GAMELOGS
        ######################################################################################################
        
        team_gamelogs_results = combine_game_id(df=team_gamelogs,
                                                drop_cols=bb_drop_cols,
                                                rename_cols=bb_col_headers,
                                                game_id_col='Game_ID',
                                                col_headers=bb_col_headers)

        gamelogs = team_gamelogs_results['combined_df']
        away_gamelogs = team_gamelogs_results['away_df']
        home_gamelogs = team_gamelogs_results['home_df']

        ######################################################################################################
        #BOXSCORES
        ######################################################################################################
        
        boxscores = gamelogs[[#GAME ID AND GAME DATE
                              'Game_ID', 
                              'Game_Date',

                              #AWAY BOXSCORES COLUMNS
                              'Team_Name', 
                              'Home_Away', 
                              'PTS',

                              #HOME BOXSCORES COLUMNS
                              'Opp_Team_Name',
                              'Opp_Home_Away',
                              'Opp_PTS'        
                             ]].copy()
        
        ######################################################################################################
        #CALCULATING TEAM AVERAGES - HOME & AWAY - OFFENSE
        ######################################################################################################
        
        #OFFENSIVE STATISTICS - AWAY
        df_away_off = gamelogs[['Team_Name', 'Home_Away'] + bb_calc_cols]
        df_away_off = df_away_off.rename(columns=bb_off_def_rename_dict)
        
        avg_away_off = away_gamelogs.groupby('Team_Name')[bb_calc_cols].median().reset_index()
        avg_away_off['Team_Name'] = avg_away_off['Team_Name'].astype(str)
        avg_away_off = pd.merge(teams, avg_away_off, how='left', left_on='Team_Name', right_on='Team_Name')

        #OFFENSIVE STATISTICS - HOME
        df_home_off = gamelogs[['Opp_Team_Name', 'Opp_Home_Away']+ ['Opp_' + col for col in bb_calc_cols]]
        df_home_off = df_home_off.rename(columns=bb_off_def_rename_dict)
        
        avg_home_off = home_gamelogs.groupby('Team_Name')[bb_calc_cols].median().reset_index()
        avg_home_off['Team_Name'] = avg_home_off['Team_Name'].astype(str)
        avg_home_off = pd.merge(teams, avg_home_off, how='left', left_on='Team_Name', right_on='Team_Name')

        ######################################################################################################
        #CALCULATING TEAM AVERAGES - HOME & AWAY - DEFENSE
        ######################################################################################################
        
        #DEFENSIVE STATISTICS - AWAY
        df_away_def = gamelogs[['Team_Name', 'Home_Away'] + ['Opp_' + col for col in bb_calc_cols]]
        df_away_def = df_away_def.rename(columns=bb_off_def_rename_dict)
        
        avg_away_def = df_away_def.groupby('Team_Name')[bb_calc_cols].median().reset_index()
        avg_away_def['Team_Name'] = avg_away_def['Team_Name'].astype(str)
        avg_away_def = pd.merge(teams, avg_away_def, how='left', left_on='Team_Name', right_on='Team_Name')

        #DEFENSIVE STATISTICS - HOME
        df_home_def = gamelogs[['Opp_Team_Name', 'Opp_Home_Away'] + bb_calc_cols]
        df_home_def = df_home_def.rename(columns=bb_off_def_rename_dict)
        
        avg_home_def = df_home_def.groupby('Team_Name')[bb_calc_cols].median().reset_index()
        avg_home_def['Team_Name'] = avg_home_def['Team_Name'].astype(str)
        avg_home_def = pd.merge(teams, avg_home_def, how='left', left_on='Team_Name', right_on='Team_Name')

        ######################################################################################################
        #RESULTS DICT
        ######################################################################################################
        
        results_dict = {'teams_list': teams_list,
                        'teams_df': teams,
                        'gamelogs': gamelogs,
                        'boxscores': boxscores,
                        'avg_away_def': avg_away_def,
                        'avg_home_def': avg_home_def,
                        'avg_away_off': avg_away_off,
                        'avg_home_off': avg_home_off,
                        'df_away_off': df_away_off,
                        'df_home_off': df_home_off,
                        'df_away_def': df_away_def,
                        'df_home_def': df_home_def,
                        }

        return results_dict

######################################################################################################

#CLEANING ROWS OF SPORTSDATAVERSE API CALL
def combine_game_id(df,
                    drop_cols,
                    rename_cols,
                    game_id_col, 
                    col_headers):
        #DROP & RENAME COLUMN HEADERS
        df = df.drop(columns=drop_cols).rename(columns=rename_cols)
        
        #AGGREGATE THE COLUMNS
        agg_team_dict = {value: 'first' for value in col_headers.values()}
        agg_opp_dict = {value: 'last' for value in col_headers.values()}
        
        #GROUP BY GAME ID, TAKING THE FIRST ROW OF EACH GAME
        df_team = df.groupby(game_id_col, as_index=False).agg(agg_team_dict)
        df_opp = df.groupby(game_id_col, as_index=False).agg(agg_opp_dict)

        #AWAY - RENAME THE AWAY COLUMN
        df_opp_renamed = df_opp.rename(columns=lambda col: f'Opp_{col}' if col != game_id_col else col)

        #COMBINE THE TEAM & AWAY DATAFRAMES
        df_combined = pd.merge(df_team, df_opp_renamed, on=game_id_col)

        #DROP DUPLICATES IF ANY
        df_combined = df_combined.drop_duplicates(subset=game_id_col)

        #RETURN DICTIONARY
        results = {'away_df': df_team,
                   'home_df': df_opp,
                   'combined_df': df_combined
                  }
                            
        return results
