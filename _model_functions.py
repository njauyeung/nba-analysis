from _basic_functions import *
import pandas as pd
from datetime import datetime, timedelta
import numpy as np
import streamlit as st

######################################################################################################
#PLAYER PROP CALCULATIONS FUNCTION
######################################################################################################

def player_prop_calculation(#PLAYER & INJURY DATAFRAMES 
                            selected_player_stats_df: pd.DataFrame,
                            injury_df: pd.DataFrame,
                            avg_home_off_adj: pd.DataFrame,
                            avg_home_def_adj: pd.DataFrame,
                            avg_away_off_adj: pd.DataFrame,
                            avg_away_def_adj: pd.DataFrame,

                            #SCORES SIMULATION ARRAYS
                            home_total_pts_array: np.array,
                            away_total_pts_array: np.array,
        
                            #INPUTS
                            home_or_away: str,
                            home_team: str,
                            away_team: str,
                            num_simulations: int, 
                            stat: str,
                            selected_player: str,
                            selected_props: str,

                            #LEVERS
                            base_alpha: float,
                            league_avg_per: int,    
                            decay_factor: float,
                            min_alpha: float,
                            max_alpha: float,
                            last_three_weighting: float,
                            injury_weighting: float,
                            game_density_factor_threshold: float,
                            fatigue_effects: dict,
                            min_threshold_30: int,
                            min_ranges: dict,
                            min_adj: dict,
                            rolling_games: int,
                            teams_stat_factor: float,
                            max_team_factor: float,
                            min_team_factor: float
                            ):

        # [FIX Bug #4] Prevent in-place mutation of the caller's DataFrame.
        # Stat columns (PTS, TRB, etc.) are multiplied by diametric efficiency below.
        # Without .copy(), those multiplications would corrupt the source players_stats
        # DataFrame across successive backtest loop iterations for the same player.
        selected_player_stats_df = selected_player_stats_df.copy()

        ######################################################################################################
        #UNADJUSTED PLAYER EFFICIENCY RATING (PER) - CALCULATION
        ######################################################################################################

        unadj_per = (
                      #POSITIVE STATISTICS - RAW
                      (selected_player_stats_df['PTS'].mean() + \
                      selected_player_stats_df['TRB'].mean() + \
                      selected_player_stats_df['AST'].mean() + \
                      selected_player_stats_df['STL'].mean() + \
                      selected_player_stats_df['BLK'].mean()) + \

                     #POSITIVE STATISTICS - FIELD GOALS, 3PM, AND FTM
                     (selected_player_stats_df['FG'].mean() * 2) + \
                     (selected_player_stats_df['3PM'].mean() * 1.5) + \
                     (selected_player_stats_df['FT'].mean() * 0.5) - \

                     #NEGATIVE STATISTICS - FIELD GOALS, 3PM, AND FTM
                     (selected_player_stats_df['3PA'].mean() - selected_player_stats_df['3PM'].mean()) - \
                     (selected_player_stats_df['FTA'].mean() - selected_player_stats_df['FT'].mean()) - \
                     selected_player_stats_df['TOV'].mean() \

                     #DIVIDED BY MINUTES PLAYED
                     ) / selected_player_stats_df['MP'].mean()

        #LEAGUE ADJUSTED PER
        league_adj_per = unadj_per / league_avg_per

        ######################################################################################################
        #ADJUSTED DECAY RATES - BASED ON PER - ONE FOR POSITIVE STATS (PTS/TRB/AST) & NEGATIVE (TOV)
        #APPLYING UPPER AND LOWER BOUNDS FOR THE ALPHA EXPONENTIAL GROWTH IN EXTREME PER CASES
        ######################################################################################################

        #CALCULATION OF ALPHA
        alpha = max(min_alpha, min(max_alpha, (base_alpha * (1 - (league_adj_per - 1) * decay_factor))))

        #DETERMINATION OF POSITIVE OR NEGATIVE STATS
        if stat in ('PTS', '3PM', 'TRB', 'AST', 'BLK', 'STL', 'PTS_AST_TRB', 'PTS_AST', 'AST_TRB', 'PTS_TRB', 'STL_BLK'):
                is_positive_stat = True

        elif stat in ('TOV', 'FGA', 'FTA', '3PA'):
                is_positive_stat = False
                    
        ######################################################################################################
        #PACE & PACE-ADJUSTED PER - CALCULATION
        ######################################################################################################  
                                           
        home_team_row_off = avg_home_off_adj[avg_home_off_adj['Team_Name'] == home_team].iloc[0]
        home_team_row_def = avg_home_def_adj[avg_home_def_adj['Team_Name'] == home_team].iloc[0]
        away_team_row_off = avg_away_off_adj[avg_away_off_adj['Team_Name'] == away_team].iloc[0]
        away_team_row_def = avg_away_def_adj[avg_away_def_adj['Team_Name'] == away_team].iloc[0]

        #HOME TEAM PACE & AWAY TEAM PACE
        home_team_pace = (home_team_row_off['Possessions'] + away_team_row_def['Possessions'])/2
        away_team_pace = (away_team_row_off['Possessions'] + home_team_row_def['Possessions'])/2

        #LEAGUE AVERAGE PACE
        league_avg_home_pace = (avg_home_off_adj['Possessions'].median() + avg_away_def_adj['Possessions'].median())/2
        league_avg_away_pace = (avg_away_off_adj['Possessions'].median() + avg_home_def_adj['Possessions'].median())/2              
                                    
        if home_or_away == 'Home':
                #PACE ADJUSTMENT - HOME
                pace_adj = home_team_pace / league_avg_home_pace
                
        elif home_or_away == 'Away':

                #PACE ADJUSTMENT - AWAY
                pace_adj = away_team_pace / league_avg_away_pace 
                                    
        ######################################################################################################
        #FATIGUE FACTOR - CALCULATION
        ######################################################################################################

        selected_player_stats_df['Game_Date'] = pd.to_datetime(selected_player_stats_df['Game_Date'], format='%Y-%m-%d')
        # [FIX Bug #3] Sort ascending by Game_Date before computing game density so that
        # iloc[-1] reliably returns the most recent game, not an arbitrary physical row.
        selected_player_stats_df = selected_player_stats_df.sort_values('Game_Date')
        selected_player_stats_df = calculate_game_density_factor(selected_player_stats_df)
        latest_game_density_factor = selected_player_stats_df['Game_Density_Factor'].iloc[-1]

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
                #INDIVIDUAL STATS FROM TEAM STATS
                home_team_stat_off_avg = avg_home_off_adj.loc[avg_home_off_adj['Team_Name'] == home_team, f'{stat}/Poss'].values[0]
                home_team_stat_def_avg = avg_home_def_adj.loc[avg_home_def_adj['Team_Name'] == home_team, f'{stat}/Poss'].values[0]                              
                away_team_stat_off_avg = avg_away_off_adj.loc[avg_away_off_adj['Team_Name'] == away_team, f'{stat}/Poss'].values[0]                              
                away_team_stat_def_avg = avg_away_def_adj.loc[avg_away_def_adj['Team_Name'] == away_team, f'{stat}/Poss'].values[0]
                
                if home_or_away == 'Home':                                    
                        #STAT DIAMETRIC EFFICIENCY - HOME
                        stat_diametric_efficiency = home_team_stat_off_avg / away_team_stat_def_avg
        
                elif home_or_away == 'Away':
                        #STAT DIAMETRIC EFFICIENCY - AWAY
                        stat_diametric_efficiency = away_team_stat_off_avg / home_team_stat_def_avg

                selected_player_stats_df[stat] = selected_player_stats_df[stat] * max(min_team_factor, min((stat_diametric_efficiency * teams_stat_factor), max_team_factor))

                #STAT/MIN CALCULATION - UNADJUSTED (FATIGUE APPLIED POST-SIMULATION)
                selected_player_stats_df[f'{stat}/Min'] = selected_player_stats_df[stat] / selected_player_stats_df['MP']
                
        #POINTS/ASSISTS/REBOUNDS
        elif stat == 'PTS_AST_TRB':
                #HOME TEAM OFFENSIVE STATS
                home_team_pts_off_avg = avg_home_off_adj.loc[avg_home_off_adj['Team_Name'] == home_team, 'PTS/Poss'].values[0]
                home_team_ast_off_avg = avg_home_off_adj.loc[avg_home_off_adj['Team_Name'] == home_team, 'AST/Poss'].values[0]
                home_team_trb_off_avg = avg_home_off_adj.loc[avg_home_off_adj['Team_Name'] == home_team, 'TRB/Poss'].values[0]

                #HOME TEAM DEFENSIVE STATS
                home_team_pts_def_avg = avg_home_def_adj.loc[avg_home_def_adj['Team_Name'] == home_team, 'PTS/Poss'].values[0]
                home_team_ast_def_avg = avg_home_def_adj.loc[avg_home_def_adj['Team_Name'] == home_team, 'AST/Poss'].values[0]
                home_team_trb_def_avg = avg_home_def_adj.loc[avg_home_def_adj['Team_Name'] == home_team, 'TRB/Poss'].values[0]

                #AWAY TEAM OFFENSIVE STATS
                away_team_pts_off_avg = avg_away_off_adj.loc[avg_away_off_adj['Team_Name'] == away_team, 'PTS/Poss'].values[0]
                away_team_ast_off_avg = avg_away_off_adj.loc[avg_away_off_adj['Team_Name'] == away_team, 'AST/Poss'].values[0]
                away_team_trb_off_avg = avg_away_off_adj.loc[avg_away_off_adj['Team_Name'] == away_team, 'TRB/Poss'].values[0]

                #AWAY TEAM DEFENSIVE STATS
                away_team_pts_def_avg = avg_away_def_adj.loc[avg_away_def_adj['Team_Name'] == away_team, 'PTS/Poss'].values[0] 
                away_team_ast_def_avg = avg_away_def_adj.loc[avg_away_def_adj['Team_Name'] == away_team, 'AST/Poss'].values[0]
                away_team_trb_def_avg = avg_away_def_adj.loc[avg_away_def_adj['Team_Name'] == away_team, 'TRB/Poss'].values[0]
                
                if home_or_away == 'Home':                                    
                        #STAT DIAMETRIC EFFICIENCY - HOME
                        pts_diametric_efficiency = home_team_pts_off_avg / away_team_pts_def_avg
                        ast_diametric_efficiency = home_team_ast_off_avg / away_team_ast_def_avg
                        trb_diametric_efficiency = home_team_trb_off_avg / away_team_trb_def_avg
        
                elif home_or_away == 'Away':
                        #STAT DIAMETRIC EFFICIENCY - AWAY
                        pts_diametric_efficiency = away_team_pts_off_avg / home_team_pts_def_avg
                        ast_diametric_efficiency = away_team_ast_off_avg / home_team_ast_def_avg
                        trb_diametric_efficiency = away_team_trb_off_avg / home_team_trb_def_avg
            
                selected_player_stats_df['PTS'] = selected_player_stats_df['PTS'] * max(min_team_factor, min((pts_diametric_efficiency * teams_stat_factor), max_team_factor))
                selected_player_stats_df['AST'] = selected_player_stats_df['AST'] * max(min_team_factor, min((ast_diametric_efficiency * teams_stat_factor), max_team_factor))
                selected_player_stats_df['TRB'] = selected_player_stats_df['TRB'] * max(min_team_factor, min((trb_diametric_efficiency * teams_stat_factor), max_team_factor))
                
                #STAT/MIN CALCULATION - UNADJUSTED (FATIGUE APPLIED POST-SIMULATION)
                selected_player_stats_df[f'{stat}/Min'] = (selected_player_stats_df['PTS'] + selected_player_stats_df['AST'] + selected_player_stats_df['TRB']) / selected_player_stats_df['MP']
                if not injury_df.empty:
                        injury_df[stat] = injury_df['PTS'] + injury_df['AST'] + injury_df['TRB']

        #POINTS/ASSISTS
        elif stat == 'PTS_AST':
                #HOME TEAM OFFENSIVE STATS
                home_team_pts_off_avg = avg_home_off_adj.loc[avg_home_off_adj['Team_Name'] == home_team, 'PTS/Poss'].values[0]
                home_team_ast_off_avg = avg_home_off_adj.loc[avg_home_off_adj['Team_Name'] == home_team, 'AST/Poss'].values[0]
                
                #HOME TEAM DEFENSIVE STATS
                home_team_pts_def_avg = avg_home_def_adj.loc[avg_home_def_adj['Team_Name'] == home_team, 'PTS/Poss'].values[0]
                home_team_ast_def_avg = avg_home_def_adj.loc[avg_home_def_adj['Team_Name'] == home_team, 'AST/Poss'].values[0]

                #AWAY TEAM OFFENSIVE STATS
                away_team_pts_off_avg = avg_away_off_adj.loc[avg_away_off_adj['Team_Name'] == away_team, 'PTS/Poss'].values[0]
                away_team_ast_off_avg = avg_away_off_adj.loc[avg_away_off_adj['Team_Name'] == away_team, 'AST/Poss'].values[0]

                #AWAY TEAM DEFENSIVE STATS
                away_team_pts_def_avg = avg_away_def_adj.loc[avg_away_def_adj['Team_Name'] == away_team, 'PTS/Poss'].values[0] 
                away_team_ast_def_avg = avg_away_def_adj.loc[avg_away_def_adj['Team_Name'] == away_team, 'AST/Poss'].values[0]

                if home_or_away == 'Home':                                    
                        #STAT DIAMETRIC EFFICIENCY - HOME
                        pts_diametric_efficiency = home_team_pts_off_avg / away_team_pts_def_avg
                        ast_diametric_efficiency = home_team_ast_off_avg / away_team_ast_def_avg
        
                elif home_or_away == 'Away':
                        #STAT DIAMETRIC EFFICIENCY - AWAY
                        pts_diametric_efficiency = away_team_pts_off_avg / home_team_pts_def_avg
                        ast_diametric_efficiency = away_team_ast_off_avg / home_team_ast_def_avg

                selected_player_stats_df['PTS'] = selected_player_stats_df['PTS'] * max(min_team_factor, min((pts_diametric_efficiency * teams_stat_factor), max_team_factor))
                selected_player_stats_df['AST'] = selected_player_stats_df['AST'] * max(min_team_factor, min((ast_diametric_efficiency * teams_stat_factor), max_team_factor))
                
                #STAT/MIN CALCULATION - UNADJUSTED (FATIGUE APPLIED POST-SIMULATION)
                selected_player_stats_df[f'{stat}/Min'] = (selected_player_stats_df['PTS'] + selected_player_stats_df['AST']) / selected_player_stats_df['MP']
                if not injury_df.empty:
                        injury_df[stat] = injury_df['PTS'] + injury_df['AST']
                                    
        #ASSISTS/REBOUNDS
        elif stat == 'AST_TRB':
                #HOME TEAM OFFENSIVE STATS
                home_team_ast_off_avg = avg_home_off_adj.loc[avg_home_off_adj['Team_Name'] == home_team, 'AST/Poss'].values[0]
                home_team_trb_off_avg = avg_home_off_adj.loc[avg_home_off_adj['Team_Name'] == home_team, 'TRB/Poss'].values[0]

                #HOME TEAM DEFENSIVE STATS
                home_team_ast_def_avg = avg_home_def_adj.loc[avg_home_def_adj['Team_Name'] == home_team, 'AST/Poss'].values[0]
                home_team_trb_def_avg = avg_home_def_adj.loc[avg_home_def_adj['Team_Name'] == home_team, 'TRB/Poss'].values[0]

                #AWAY TEAM OFFENSIVE STATS
                away_team_ast_off_avg = avg_away_off_adj.loc[avg_away_off_adj['Team_Name'] == away_team, 'AST/Poss'].values[0]
                away_team_trb_off_avg = avg_away_off_adj.loc[avg_away_off_adj['Team_Name'] == away_team, 'TRB/Poss'].values[0]

                #AWAY TEAM DEFENSIVE STATS
                away_team_ast_def_avg = avg_away_def_adj.loc[avg_away_def_adj['Team_Name'] == away_team, 'AST/Poss'].values[0]
                away_team_trb_def_avg = avg_away_def_adj.loc[avg_away_def_adj['Team_Name'] == away_team, 'TRB/Poss'].values[0]
                
                if home_or_away == 'Home':                                    
                        #STAT DIAMETRIC EFFICIENCY - HOME
                        ast_diametric_efficiency = home_team_ast_off_avg / away_team_ast_def_avg
                        trb_diametric_efficiency = home_team_trb_off_avg / away_team_trb_def_avg
        
                elif home_or_away == 'Away':
                        #STAT DIAMETRIC EFFICIENCY - AWAY
                        ast_diametric_efficiency = away_team_ast_off_avg / home_team_ast_def_avg
                        trb_diametric_efficiency = away_team_trb_off_avg / home_team_trb_def_avg

                selected_player_stats_df['AST'] = selected_player_stats_df['AST'] * max(min_team_factor, min((ast_diametric_efficiency * teams_stat_factor), max_team_factor))
                selected_player_stats_df['TRB'] = selected_player_stats_df['TRB'] * max(min_team_factor, min((trb_diametric_efficiency * teams_stat_factor), max_team_factor))
                
                #STAT/MIN CALCULATION - UNADJUSTED (FATIGUE APPLIED POST-SIMULATION)
                selected_player_stats_df[f'{stat}/Min'] = (selected_player_stats_df['AST'] + selected_player_stats_df['TRB']) / selected_player_stats_df['MP']
                if not injury_df.empty:
                        injury_df[stat] = injury_df['AST'] + injury_df['TRB']
                                    
        #POINTS/REBOUNDS
        elif stat == 'PTS_TRB':
                #HOME TEAM OFFENSIVE STATS
                home_team_pts_off_avg = avg_home_off_adj.loc[avg_home_off_adj['Team_Name'] == home_team, 'PTS/Poss'].values[0]
                home_team_trb_off_avg = avg_home_off_adj.loc[avg_home_off_adj['Team_Name'] == home_team, 'TRB/Poss'].values[0]

                #HOME TEAM DEFENSIVE STATS
                home_team_pts_def_avg = avg_home_def_adj.loc[avg_home_def_adj['Team_Name'] == home_team, 'PTS/Poss'].values[0]
                home_team_trb_def_avg = avg_home_def_adj.loc[avg_home_def_adj['Team_Name'] == home_team, 'TRB/Poss'].values[0]

                #AWAY TEAM OFFENSIVE STATS
                away_team_pts_off_avg = avg_away_off_adj.loc[avg_away_off_adj['Team_Name'] == away_team, 'PTS/Poss'].values[0]
                away_team_trb_off_avg = avg_away_off_adj.loc[avg_away_off_adj['Team_Name'] == away_team, 'TRB/Poss'].values[0]

                #AWAY TEAM DEFENSIVE STATS
                away_team_pts_def_avg = avg_away_def_adj.loc[avg_away_def_adj['Team_Name'] == away_team, 'PTS/Poss'].values[0] 
                away_team_trb_def_avg = avg_away_def_adj.loc[avg_away_def_adj['Team_Name'] == away_team, 'TRB/Poss'].values[0]
                
                if home_or_away == 'Home':                                    
                        #STAT DIAMETRIC EFFICIENCY - HOME
                        pts_diametric_efficiency = home_team_pts_off_avg / away_team_pts_def_avg
                        trb_diametric_efficiency = home_team_trb_off_avg / away_team_trb_def_avg
        
                elif home_or_away == 'Away':
                        #STAT DIAMETRIC EFFICIENCY - AWAY
                        pts_diametric_efficiency = away_team_pts_off_avg / home_team_pts_def_avg
                        trb_diametric_efficiency = away_team_trb_off_avg / home_team_trb_def_avg

                selected_player_stats_df['PTS'] = selected_player_stats_df['PTS'] * max(min_team_factor, min((pts_diametric_efficiency * teams_stat_factor), max_team_factor))
                selected_player_stats_df['TRB'] = selected_player_stats_df['TRB'] * max(min_team_factor, min((trb_diametric_efficiency * teams_stat_factor), max_team_factor))
                        
                #STAT/MIN CALCULATION - UNADJUSTED (FATIGUE APPLIED POST-SIMULATION)
                selected_player_stats_df[f'{stat}/Min'] = (selected_player_stats_df['PTS'] + selected_player_stats_df['TRB']) / selected_player_stats_df['MP']
                if not injury_df.empty:
                        injury_df[stat] = injury_df['PTS'] + injury_df['TRB']

        #STEALS/BLOCKS
        elif stat == 'STL_BLK':
                #HOME TEAM OFFENSIVE STATS
                home_team_stl_off_avg = avg_home_off_adj.loc[avg_home_off_adj['Team_Name'] == home_team, 'STL/Poss'].values[0]
                home_team_blk_off_avg = avg_home_off_adj.loc[avg_home_off_adj['Team_Name'] == home_team, 'BLK/Poss'].values[0]

                #HOME TEAM DEFENSIVE STATS
                home_team_stl_def_avg = avg_home_def_adj.loc[avg_home_def_adj['Team_Name'] == home_team, 'STL/Poss'].values[0]
                home_team_blk_def_avg = avg_home_def_adj.loc[avg_home_def_adj['Team_Name'] == home_team, 'BLK/Poss'].values[0]

                #AWAY TEAM OFFENSIVE STATS
                away_team_stl_off_avg = avg_away_off_adj.loc[avg_away_off_adj['Team_Name'] == away_team, 'STL/Poss'].values[0]
                away_team_blk_off_avg = avg_away_off_adj.loc[avg_away_off_adj['Team_Name'] == away_team, 'BLK/Poss'].values[0]

                #AWAY TEAM DEFENSIVE STATS
                away_team_stl_def_avg = avg_away_def_adj.loc[avg_away_def_adj['Team_Name'] == away_team, 'STL/Poss'].values[0] 
                away_team_blk_def_avg = avg_away_def_adj.loc[avg_away_def_adj['Team_Name'] == away_team, 'BLK/Poss'].values[0]
                
                if home_or_away == 'Home':                                    
                        #STAT DIAMETRIC EFFICIENCY - HOME
                        stl_diametric_efficiency = home_team_stl_off_avg / away_team_stl_def_avg
                        blk_diametric_efficiency = home_team_blk_off_avg / away_team_blk_def_avg
        
                elif home_or_away == 'Away':
                        #STAT DIAMETRIC EFFICIENCY - AWAY
                        stl_diametric_efficiency = away_team_stl_off_avg / home_team_stl_def_avg
                        blk_diametric_efficiency = away_team_blk_off_avg / home_team_blk_def_avg

                selected_player_stats_df['STL'] = selected_player_stats_df['STL'] * max(min_team_factor, min((stl_diametric_efficiency * teams_stat_factor), max_team_factor))
                selected_player_stats_df['BLK'] = selected_player_stats_df['BLK'] * max(min_team_factor, min((blk_diametric_efficiency * teams_stat_factor), max_team_factor))
                        
                #STAT/MIN CALCULATION - UNADJUSTED (FATIGUE APPLIED POST-SIMULATION)
                selected_player_stats_df[f'{stat}/Min'] = (selected_player_stats_df['STL'] + selected_player_stats_df['BLK']) / selected_player_stats_df['MP']
                if not injury_df.empty:
                        injury_df[stat] = injury_df['STL'] + injury_df['BLK']
                
        ######################################################################################################
        #FOUL-OUT PERCENTAGE - CALCULATION
        ######################################################################################################
                                    
        foul_out_percentage = foul_out_per(selected_player_stats_df, 'PF')

        ######################################################################################################
        #MONTE CARLO SIMULATION FOR STAT PREDICTION
        #SIMULATION OF MINUTES IN 3 SEPARATE CATEGORIES
        # 1. NORMAL DISTRIBUTION - NORMAL MEAN & STANDARD DEVIATION
        # 2. NORMAL DISTRIBUTION (LAST-3 WEIGHTED) - LAST-3 MEAN & STANDARD DEVIATION
        # 3. NORMAL DISTRIBUTION (INJURY REDISTRIBUTION) - REDISTRIBUTED MEAN & NORMAL STANDARD DEVIATION
        ######################################################################################################                

        ######################################################################################################
        # 1A. NORMAL DISTRIBUTION - NORMAL MEAN & STANDARD DEVIATION
        ######################################################################################################

        #MEAN MINUTES & STD DEVIATION - NORMAL DISTRIBUTION
        mean_min = selected_player_stats_df['MP'].mean()
        std_min = selected_player_stats_df['MP'].std()

        #MEAN STAT/MIN & STD DEVIATION
        mean_stat_min = selected_player_stats_df[f'{stat}/Min'].mean()
        std_stat_min = selected_player_stats_df[f'{stat}/Min'].std()

        #COVARIANCE MATRIX FOR CORRELATED MINUTES AND STAT/MIN SIMULATION
        cov_matrix = np.cov(selected_player_stats_df['MP'], selected_player_stats_df[f'{stat}/Min'])

        #SIMULATION - MULTIVARIATE NORMAL FOR CORRELATED MINUTES AND STAT/MIN
        mv_simulations = np.random.multivariate_normal([mean_min, mean_stat_min], cov_matrix, size=num_simulations)
        minutes_simulations = np.maximum(0, mv_simulations[:, 0])

        # [FIX Bug #2] Guard log-normal parameters against non-positive mean (e.g. zero-stat
        # players, TOV=0 games) and zero variance (single-game history). Either condition causes
        # np.log to produce -inf or NaN, silently corrupting the simulation array and the
        # Bayesian optimization objective. Fallback: clipped normal when mean <= 0 or std == 0.
        if mean_stat_min <= 0 or std_stat_min != std_stat_min:
                stat_min_simulations = np.zeros(num_simulations)
        elif std_stat_min == 0:
                stat_min_simulations = np.full(num_simulations, mean_stat_min)
        else:
                mu_ln = np.log(mean_stat_min**2 / np.sqrt(std_stat_min**2 + mean_stat_min**2))
                sigma_ln = np.sqrt(np.log(1 + std_stat_min**2 / mean_stat_min**2))
                stat_min_simulations = np.random.lognormal(mu_ln, sigma_ln, size=num_simulations)
                
        #APPLY DECAY FACTOR FOR PLAYERS - NORMAL DISTRIBUTION
        stat_min_simulations = apply_decay(is_positive_stat=is_positive_stat,
                                           stat_min_simulations=stat_min_simulations,
                                           minutes_simulations=minutes_simulations,
                                           mp_optimal=mean_min,
                                           alpha=alpha)
        
        ######################################################################################################
        # 2. NORMAL DISTRIBUTION (LAST-3 WEIGHTED) - LAST-3 MEEAN & STANDARD DEVIATION
        ######################################################################################################

        #MEAN MINUTES & STD DEVIATION - LAST-N ROLLING GAMES
        last_three_mean_min = selected_player_stats_df['MP'][-rolling_games:].mean()
        last_three_std_min = selected_player_stats_df['MP'][-rolling_games:].std()

        #MEAN STAT/MIN & STD DEVIATION - LAST-N ROLLING GAMES
        last_three_mean_stat_min = selected_player_stats_df.tail(rolling_games)[f'{stat}/Min'].mean()
        last_three_std_stat_min = selected_player_stats_df.tail(rolling_games)[f'{stat}/Min'].std()

        #COVARIANCE MATRIX FOR CORRELATED MINUTES AND STAT/MIN - LAST-N ROLLING GAMES
        rolling_mp = selected_player_stats_df['MP'][-rolling_games:]
        rolling_stat_min = selected_player_stats_df[f'{stat}/Min'][-rolling_games:]
        cov_matrix_last3 = np.cov(rolling_mp, rolling_stat_min)

        #SIMULATION - MULTIVARIATE NORMAL FOR CORRELATED MINUTES AND STAT/MIN
        mv_last3_simulations = np.random.multivariate_normal([last_three_mean_min, last_three_mean_stat_min], cov_matrix_last3, size=num_simulations)
        minutes_last3_simulations = np.maximum(0, mv_last3_simulations[:, 0])

        # [FIX Bug #2] Same log-normal guard for the rolling-N distribution window.
        if last_three_mean_stat_min <= 0 or last_three_mean_stat_min != last_three_mean_stat_min:
                stat_min_last3_simulations = np.zeros(num_simulations)
        elif last_three_std_stat_min == 0 or last_three_std_stat_min != last_three_std_stat_min:
                stat_min_last3_simulations = np.full(num_simulations, last_three_mean_stat_min)
        else:
                mu_ln_last3 = np.log(last_three_mean_stat_min**2 / np.sqrt(last_three_std_stat_min**2 + last_three_mean_stat_min**2))
                sigma_ln_last3 = np.sqrt(np.log(1 + last_three_std_stat_min**2 / last_three_mean_stat_min**2))
                stat_min_last3_simulations = np.random.lognormal(mu_ln_last3, sigma_ln_last3, size=num_simulations)

        #APPLY DECAY FACTOR FOR PLAYERS - LAST-3 WEIGHTED GAMES
        stat_min_last3_simulations = apply_decay(is_positive_stat=is_positive_stat,
                                                 stat_min_simulations=stat_min_last3_simulations,
                                                 minutes_simulations=minutes_last3_simulations,
                                                 mp_optimal=last_three_mean_min,
                                                 alpha=alpha)
                            

        if not injury_df.empty:

                ######################################################################################################
                # 3. NORMAL DISTRIBUTION (INJURY REDISTRIBUTION) - REDISTRIBUTED MEAN & NORMAL STANDARD DEVIATION
                ######################################################################################################   
                
                #MEAN MINUTES & STD DEVIATION - INJURY REDISTRIBUTION
                injury_mean_min = injury_df.loc[injury_df['Player'] == selected_player, 'MP'].mean()
                injury_std_min = std_min
        
                #MEAN STAT/MIN & STD DEVIATION - INJURY REDISTRIBUTION
                # [FIX Bug #1] .loc[condition, col] returns a Series when multiple rows match.
                # Extract a scalar with .iloc[0] so downstream arithmetic and np.log work correctly.
                injury_mean_stat = injury_df.loc[injury_df['Player'] == selected_player, stat].iloc[0]
                injury_mean_stat_min = injury_mean_stat / injury_mean_min if injury_mean_min > 0 else 0.0
                injury_std_stat_min = std_stat_min

                #SIMULATION - MINUTES (NORMAL, CLAMPED AT 0) AND STAT/MIN (LOG-NORMAL)
                injury_minutes_simulations = np.maximum(0, np.random.normal(loc=injury_mean_min, scale=injury_std_min, size=num_simulations))
                # [FIX Bug #2] Same log-normal guard for the injury redistribution distribution.
                if injury_mean_stat_min <= 0 or injury_mean_stat_min != injury_mean_stat_min:
                        injury_stat_min_simulations = np.zeros(num_simulations)
                elif injury_std_stat_min == 0 or injury_std_stat_min != injury_std_stat_min:
                        injury_stat_min_simulations = np.full(num_simulations, injury_mean_stat_min)
                else:
                        mu_ln_injury = np.log(injury_mean_stat_min**2 / np.sqrt(injury_std_stat_min**2 + injury_mean_stat_min**2))
                        sigma_ln_injury = np.sqrt(np.log(1 + injury_std_stat_min**2 / injury_mean_stat_min**2))
                        injury_stat_min_simulations = np.random.lognormal(mu_ln_injury, sigma_ln_injury, size=num_simulations)
          
                #APPLY DECAY FACTOR FOR PLAYERS - LAST-3 WEIGHTED GAMES
                injury_stat_min_simulations = apply_decay(is_positive_stat=is_positive_stat,
                                                          stat_min_simulations=injury_stat_min_simulations,
                                                          minutes_simulations=injury_minutes_simulations,
                                                          mp_optimal=injury_mean_min,
                                                          alpha=alpha)
                                     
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

        else:
                minutes_weighted_simulations = (1 - foul_out_percentage) * ( 
                                               (1 - last_three_weighting) * minutes_simulations + 
                                                last_three_weighting * minutes_last3_simulations 
                                               )
                                            
                #STAT/MIN WEIGHTING - (1 - FOUL-OUT PERCENTAGE) x WEIGHTED MINUTES (REGULAR, LAST-3, INJURIES)        
                stat_min_weighted_simulations = (1 - foul_out_percentage) * ( 
                                                (1 - last_three_weighting) * stat_min_simulations + 
                                                 last_three_weighting * stat_min_last3_simulations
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

        #CLAMP MINUTES TO NON-NEGATIVE AFTER BLOWOUT ADJUSTMENTS
        game_simulation_array[:, 0] = np.maximum(0, game_simulation_array[:, 0])

        ######################################################################################################
        #CRITERIA #2 - PACE ADJUSTED STATISTICS
        ######################################################################################################

        #CONDITION - PACE x ADJUSTED MINUTES x SIMULATED STAT/MIN
        pace_adj_array = pace_adj * game_simulation_array[:, 0] * game_simulation_array[:, 1]

        ######################################################################################################
        #CRITERIA #3 - FATIGUE ADJUSTMENT (POST-SIMULATION MULTIPLIER)
        ######################################################################################################

        if fatigue_factor:
                #DETERMINE FATIGUE MULTIPLIER BASED ON STAT TYPE
                if stat in ('PTS', '3PM', 'TRB', 'AST', 'BLK', 'STL', 'TOV'):
                        fatigue_multiplier = (1 - fatigue_effects[stat])
                elif stat == 'PTS_AST_TRB':
                        fatigue_multiplier = (1 - (fatigue_effects['PTS'] + fatigue_effects['AST'] + fatigue_effects['TRB']) / 3)
                elif stat == 'PTS_AST':
                        fatigue_multiplier = (1 - (fatigue_effects['PTS'] + fatigue_effects['AST']) / 2)
                elif stat == 'AST_TRB':
                        fatigue_multiplier = (1 - (fatigue_effects['AST'] + fatigue_effects['TRB']) / 2)
                elif stat == 'PTS_TRB':
                        fatigue_multiplier = (1 - (fatigue_effects['PTS'] + fatigue_effects['TRB']) / 2)
                elif stat == 'STL_BLK':
                        fatigue_multiplier = (1 - (fatigue_effects['STL'] + fatigue_effects['BLK']) / 2)
                else:
                        fatigue_multiplier = 1.0

                pace_adj_array = pace_adj_array * fatigue_multiplier

        ######################################################################################################                                    
        #FINAL CALCULATIONS AND RETURN DICT
        ######################################################################################################
                                    
        #MEAN CALCULATIONS
        stat_mean = np.mean(pace_adj_array)
        min_mean = np.mean(game_simulation_array[:, 0])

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
                        'stat_mean': stat_mean,
                        'min_mean': min_mean,
                        'pace_adj_per': pace_adj,
                        'pace_adj_array': pace_adj_array,
                        'team_pace': pace_adj,
                        'final_game_simulation_array': final_game_simulation_array,
                        'player_stats': selected_player_stats_df,     
                        'league_adj_per': league_adj_per,
                        'unadj_per': unadj_per,
                        'calculated_alpha': alpha
                        }

        return result_dict

######################################################################################################
#FUNCTION TO REDISTRIBUTE STATS OF INJURED PLAYERS TO REMAINING PLAYERS BASED ON POSITION & AVERAGES
######################################################################################################

def redistribute_stats(injury_df: pd.DataFrame, 
                       relevant_stats: list,
                       player_column: str, 
                       general_pos_column: str,
                       stat_weights: dict,
                       injured_players: list):

        #PRE-PROCESSING: GENERALIZED POSITIONS FOR STAT WEIGHTS, FILLING STATS WITH 0 TO PREVENT ERRORS AND FILTERING OUT 0 MP PLAYERS
        injury_df['General_Pos'] = injury_df[general_pos_column].apply(general_position)
        injury_df[relevant_stats] = injury_df[relevant_stats].fillna(0)
        injury_df = injury_df[injury_df['MP'] != 0]

        #MAKING UNTOUCHED DATAFRAME FOR OBTAINING INJURED PLAYER STATS THEN REMOVING THE INJURED PLAYERS FROM THE REDISTRIBUTED DF
        injury_df_raw = injury_df[injury_df[player_column].isin(injured_players)]
        injury_df = injury_df[~injury_df[player_column].isin(injured_players)]
                               
        #LOOP THROUGH EACH INJURED PLAYER IN THE LIST, GET THE STATS, AND REDISTRIBUTE THE STATS
        for injured_player in injured_players:

                #GET THE INJURED PLAYER'S POSITION AND STATS TO REDISTRIBUTE
                #IF PLAYER SELECTED HAS NOT PLAYED YET - THEN SKIP - THEY WOULD NOT APPEAR IN THE LATEST GAME PLAYED BY THE DATAFRAME
                try:
                        injured_position = injury_df_raw.loc[injury_df_raw[player_column] == injured_player, 'General_Pos'].iloc[0]

                except IndexError as e:
                        continue
                        
                player_stats = injury_df_raw.loc[injury_df_raw[player_column] == injured_player, relevant_stats]
          
                #SKIP TO THE NEXT PLAYER IF THE STATS TO REDISTRIBUTE ARE EMPTY
                if player_stats.empty:
                        continue
                
                for stat in relevant_stats:
                        #GET THE SPECIFIC STAT TO REDISTRIBUTE IN THE LOOP - SKIP IF THE STAT IS ZERO OR IF DATAFRAME IS NONE       
                        stat_to_redistribute = player_stats[stat].values[0]
                        if stat_to_redistribute == 0:
                                continue                        
                  
                        #TEAM-RANKED & POSITION-RANKED STATISTICS
                        injury_df[f'{stat}_Team_Weight'] = injury_df[stat] / injury_df[stat].sum()
                        injury_df[f'{stat}_Position_Weight'] = injury_df[stat] / injury_df.groupby('General_Pos')[stat].transform('sum')
                        
                        #APPLY WEIGHT ADJUSTMENT FROM LEVERS ON TEAM WEIGHT 
                        if stat == 'MP':
                                #MP BASED ON POSITION WEIGHTING VS TEAM WEIGHTING
                                injury_df[f'{stat}_Weight'] = (injury_df[f'{stat}_Position_Weight'] * 
                                                               injury_df['General_Pos'].map(lambda pos: stat_weights.get(pos, {}).get(stat, 0))) 

                                #POSITION-SPECIFIC DATAFRAME FOR MP REDISTRIBUTION
                                injury_df_mp = injury_df[injury_df['General_Pos'] == injured_position]

                                #REDISTRIBuTE THE STATS IN THE POSITION-SPECIFIC INJURY DATAFRAME
                                injury_df_mp[stat] += injury_df_mp[f'{stat}_Weight'] * stat_to_redistribute
                                
                                #NORMALIZE THE MINUTES
                                #MAXIMUM NUMBER OF MINUTES PER PLAYER IS 48
                                injury_df_mp['MP'] = injury_df_mp['MP'].clip(upper=48)
                                                 
                                #FIND AND REPLACE THE "MP" IN THE INJURY DATAFRAME WITH THE POSITION-SPECIFIC MINUTES
                                injury_df.loc[injury_df_mp.index, 'MP'] = injury_df_mp['MP']                  
                        
                        else:
                                injury_df[f'{stat}_Weight'] = (injury_df[f'{stat}_Team_Weight'] * 
                                                               injury_df['General_Pos'].map(lambda pos: stat_weights.get(pos, {}).get(stat, 0))) 
                  
                                #REDISTRIBuTE THE STATS
                                injury_df[stat] += injury_df[f'{stat}_Weight'] * stat_to_redistribute

        return injury_df

######################################################################################################
#SIMuLATION FUNCTION TO SIMULATE THE AVERAGE BOX SCORES BASED ON OFFENSIVE DIAMETRIC EFFICIENCIES
######################################################################################################

def scores_simulation(#UPLOAD FILES
                      #AVERAGE STATISTICS
                      avg_away_def: pd.DataFrame,
                      avg_home_def: pd.DataFrame,
                      avg_away_off: pd.DataFrame,
                      avg_home_off: pd.DataFrame,

                      #GAMELOGS
                      df_home_def: pd.DataFrame,
                      df_away_def: pd.DataFrame,
                      df_home_off: pd.DataFrame,
                      df_away_off: pd.DataFrame,

                      #INPUTS
                      num_simulations: int,
                      home_team: str,
                      away_team: str,

                      #LEVERS
                      adj_ob_tips: float,
                      adj_ft_poss: float,
                      ):

        ######################################################################################################
        #INITIAL - DATA CLEANSING
        ######################################################################################################
                                
        #GET THE HOME TEAM AND AWAY TEAM OFFENSIVE & DEFENSIVE GAMELOGS
        home_team_off_gamelog = df_home_off[df_home_off['Team_Name'] == home_team]
        home_team_def_gamelog = df_home_def[df_home_def['Team_Name'] == home_team]
        away_team_off_gamelog = df_away_off[df_away_off['Team_Name'] == away_team]
        away_team_def_gamelog = df_away_def[df_away_def['Team_Name'] == away_team]

        ######################################################################################################
        #POSSESSIONS - CALCULATIONS
        ######################################################################################################

        #LEAGUE AVERAGE - DEFENSIVE POSSESSIONS (POSSESSIONS ALLOWED) & OFFENSIVE POSSESSIONS - HOME & AWAY
        avg_home_off = calc_possessions(df=avg_home_off, adj_ob_tips=adj_ob_tips, adj_ft_poss=adj_ft_poss)
        avg_home_def = calc_possessions(df=avg_home_def, adj_ob_tips=adj_ob_tips, adj_ft_poss=adj_ft_poss)
        avg_away_off = calc_possessions(df=avg_away_off, adj_ob_tips=adj_ob_tips, adj_ft_poss=adj_ft_poss)
        avg_away_def = calc_possessions(df=avg_away_def, adj_ob_tips=adj_ob_tips, adj_ft_poss=adj_ft_poss)
                              
        #TEAM-SPECIFIC - DEFENSIVE POSSESSIONS (POSSESSIONS ALLOWED) & OFFENSIVE POSSESSIONS - HOME & AWAY
        home_team_off_gamelog_poss = calc_possessions(df=home_team_off_gamelog, adj_ob_tips=adj_ob_tips, adj_ft_poss=adj_ft_poss)
        home_team_def_gamelog_poss = calc_possessions(df=home_team_def_gamelog, adj_ob_tips=adj_ob_tips, adj_ft_poss=adj_ft_poss)
        away_team_off_gamelog_poss = calc_possessions(df=away_team_off_gamelog, adj_ob_tips=adj_ob_tips, adj_ft_poss=adj_ft_poss)
        away_team_def_gamelog_poss = calc_possessions(df=away_team_def_gamelog, adj_ob_tips=adj_ob_tips, adj_ft_poss=adj_ft_poss)

        ######################################################################################################
        #PER-POSSESSION STATISTICS - CALCULATION
        ######################################################################################################

        #LEAGUE AVERAGE - PER POSSESSION STATISTICS
        avg_home_off_adj = per_possession_stats(avg_home_off)                                
        avg_home_def_adj = per_possession_stats(avg_home_def)                              
        avg_away_off_adj = per_possession_stats(avg_away_off)
        avg_away_def_adj = per_possession_stats(avg_away_def)   

        #TEAM-SPECIFIC - PER POSSESSION STATISTICS
        home_team_off_gamelog_adj = per_possession_stats(home_team_off_gamelog_poss)
        home_team_def_gamelog_adj = per_possession_stats(home_team_def_gamelog_poss)
        away_team_off_gamelog_adj = per_possession_stats(away_team_off_gamelog_poss)
        away_team_def_gamelog_adj = per_possession_stats(away_team_def_gamelog_poss)

        ######################################################################################################
        #LEAGUE AVERAGE - MEDIAN OF PER-POSSESSION STATISTICS
        ######################################################################################################

        median_avg_home_off_df = calc_median_stats(
                df=avg_home_off, 
                df_name='League Average Home Off', 
                drop_cols=[
                        'Team_ID', 
                        'Abbreviation', 
                        'Team_Name',
                        'Location',
                        'Logo'
                ]
        )
                              
        median_avg_home_def_df = calc_median_stats(
                df=avg_home_def, 
                df_name='League Average Home Def', 
                drop_cols=[
                        'Team_ID', 
                        'Abbreviation', 
                        'Team_Name',
                        'Location',
                        'Logo'
                ]
        )
                              
        median_avg_away_off_df = calc_median_stats(
                df=avg_away_off, 
                df_name='League Average Away Off', 
                drop_cols=[
                        'Team_ID', 
                        'Abbreviation', 
                        'Team_Name',
                        'Location',
                        'Logo'
                ]
        )
                              
        median_avg_away_def_df = calc_median_stats(
                df=avg_away_def, 
                df_name='League Average Away Def', 
                drop_cols=[
                        'Team_ID', 
                        'Abbreviation', 
                        'Team_Name',
                        'Location',
                        'Logo'
                ]
        )

        median_avg_home_off_df['PTS/Poss'] = median_avg_home_off_df['PTS'] / median_avg_home_off_df['Possessions']
        median_avg_home_def_df['PTS/Poss'] = median_avg_home_def_df['PTS'] / median_avg_home_def_df['Possessions']
        median_avg_away_off_df['PTS/Poss'] = median_avg_away_off_df['PTS'] / median_avg_away_off_df['Possessions']
        median_avg_away_def_df['PTS/Poss'] = median_avg_away_def_df['PTS'] / median_avg_away_def_df['Possessions']

        ######################################################################################################
        #LEAGUE AVERAGES - CALCULATION
        ######################################################################################################
        
        #LEAGUE AVERAGES
        home_off_results = league_avg_stats_calc(avg_home_off_adj)
        home_def_results = league_avg_stats_calc(avg_home_def_adj)
        away_off_results = league_avg_stats_calc(avg_away_off_adj)
        away_def_results = league_avg_stats_calc(avg_away_def_adj)
                              
        avg_league_home_off_stats_dict = map_league_avg_stats(home_off_results)
        avg_league_home_def_stats_dict = map_league_avg_stats(home_def_results)
        avg_league_away_off_stats_dict = map_league_avg_stats(away_off_results)
        avg_league_away_def_stats_dict = map_league_avg_stats(away_def_results)

        ######################################################################################################
        #OFFENSIVE EFFICIENCY HOME & AWAY - CALCULATION
        ######################################################################################################
                              
        #HOME & AWAY TEAM MEAN OFFENSIVE & DEFENSIVE EFFICIENCY - COMPARISON
        home_team_off_adj = avg_home_off_adj[avg_home_off_adj['Team_Name'] == home_team]
        home_team_def_adj = avg_home_def_adj[avg_home_def_adj['Team_Name'] == home_team]
        away_team_off_adj = avg_away_off_adj[avg_away_off_adj['Team_Name'] == away_team]
        away_team_def_adj = avg_away_def_adj[avg_away_def_adj['Team_Name'] == away_team]

        #HOME & AWAY TEAM MEAN DEFENSIVE EFFICIENCY - COMPARISON                  
        offensive_efficiency = pd.concat([home_team_off_adj, away_team_off_adj, median_avg_home_off_df, median_avg_away_off_df], ignore_index=True)
        defensive_efficiency = pd.concat([home_team_def_adj, away_team_def_adj, median_avg_home_def_df, median_avg_away_def_df], ignore_index=True)     
              
        ######################################################################################################
        #STANDARD DEVIATION STATISTICS - CALCULATION
        ######################################################################################################

        #OBTAIN MEDIAN STATS FOR HOME & AWAY DEF & OFF
        avg_off_home_stats = obtain_team_stats(df=offensive_efficiency, obtain_team_stats_list=obtain_team_stats_list, team_name_column='Team_Name', team_name=home_team)
        avg_def_home_stats = obtain_team_stats(df=defensive_efficiency, obtain_team_stats_list=obtain_team_stats_list, team_name_column='Team_Name', team_name=home_team)
        avg_off_away_stats = obtain_team_stats(df=offensive_efficiency, obtain_team_stats_list=obtain_team_stats_list, team_name_column='Team_Name', team_name=away_team)
        avg_def_away_stats = obtain_team_stats(df=defensive_efficiency, obtain_team_stats_list=obtain_team_stats_list, team_name_column='Team_Name', team_name=away_team)

        #AVERAGE HOME & AWAY DEF & OFF PTS/POSSESSION
        avg_off_home_pts_poss = avg_off_home_stats['PTS/Poss']
        avg_def_home_pts_poss = avg_def_home_stats['PTS/Poss']
        avg_off_away_pts_poss = avg_off_away_stats['PTS/Poss']
        avg_def_away_pts_poss = avg_def_away_stats['PTS/Poss']

        #CALCULATE OFFENSIVE STANDARD DEVIATIONS - HOME/AWAY/LEAGUE AVERAGE   
        #STANDARD DEVIATION - GAMELOGS CALCULATION
        home_off_std_devs = calculate_all_std_deviations(team_df=home_team_off_gamelog_adj, exclude_cols=['Team_Name', 'Home_Away'], prefix='home_off')
        home_def_std_devs = calculate_all_std_deviations(team_df=home_team_def_gamelog_adj, exclude_cols=['Team_Name', 'Home_Away'], prefix='home_def')                                                        
        away_off_std_devs = calculate_all_std_deviations(team_df=away_team_off_gamelog_adj, exclude_cols=['Team_Name', 'Home_Away'], prefix='away_off')
        away_def_std_devs = calculate_all_std_deviations(team_df=away_team_def_gamelog_adj, exclude_cols=['Team_Name', 'Home_Away'], prefix='away_def')   

        #STANDARD DEVIATION - LEAGUE AVERAGES CALCULATION
        league_home_off_std_devs = calculate_all_std_deviations(team_df=avg_home_off_adj, exclude_cols=['Team_ID', 'Abbreviation', 'Team_Name'], prefix='league_avg_home_off')
        league_home_def_std_devs = calculate_all_std_deviations(team_df=avg_home_def_adj, exclude_cols=['Team_ID', 'Abbreviation', 'Team_Name'], prefix='league_avg_home_def')
        league_away_off_std_devs = calculate_all_std_deviations(team_df=avg_away_off_adj, exclude_cols=['Team_ID', 'Abbreviation', 'Team_Name'], prefix='league_avg_away_off')
        league_away_def_std_devs = calculate_all_std_deviations(team_df=avg_away_def_adj, exclude_cols=['Team_ID', 'Abbreviation', 'Team_Name'], prefix='league_avg_away_def')
                              
        ######################################################################################################
        #PRECAUTIONS FOR MODEL
        ######################################################################################################

        #PREVENT INVALID STANDARD DEVIATIONS WITH MAX VALUE
        home_off_std_dev_pts_poss = max(home_off_std_devs['home_off_std_dev_PTS/Poss'], 0.0001)
        home_def_std_dev_pts_poss = max(home_def_std_devs['home_def_std_dev_PTS/Poss'], 0.0001)                              
        away_off_std_dev_pts_poss = max(away_off_std_devs['away_off_std_dev_PTS/Poss'], 0.0001)
        away_def_std_dev_pts_poss = max(away_def_std_devs['away_def_std_dev_PTS/Poss'], 0.0001)
                                
        #VALIDATION - SAME TEAM CANNOT BE SELECTED
        if home_team == away_team:
                st.warning("Same Team Cannot be Selected")
                return None

        #MONTE CARLO SIMULATION OF MEAN AND EFFICIENCY - PTS/POSSESSION
        home_off_pts_simulations = np.maximum(0, np.random.normal(loc=avg_off_home_pts_poss, scale=home_off_std_dev_pts_poss, size=num_simulations))
        home_def_pts_simulations = np.maximum(0, np.random.normal(loc=avg_def_home_pts_poss, scale=home_def_std_dev_pts_poss, size=num_simulations))
        away_off_pts_simulations = np.maximum(0, np.random.normal(loc=avg_off_away_pts_poss, scale=away_off_std_dev_pts_poss, size=num_simulations))
        away_def_pts_simulations = np.maximum(0, np.random.normal(loc=avg_def_away_pts_poss, scale=away_def_std_dev_pts_poss, size=num_simulations))

        ######################################################################################################
        #ARRAY MULTIPLICATION IN MONTE CARLO SIMULATION - CALCULATION
        ######################################################################################################
                                
        #CONVERT THE ARRAYS TO NUMPY ARRAYS FOR ELEMENT-WISE MULTIPLICATION - PTS/POSSESSION
        home_off_array = np.array(home_off_pts_simulations)
        home_def_array = np.array(home_def_pts_simulations)
        away_off_array = np.array(away_off_pts_simulations)
        away_def_array = np.array(away_def_pts_simulations)

        #DIAMETRIC SUMS OFFENSIVE EFFICIENCY AND DEFENSIVE EFFICIENCY
        home_diametric_off_efficiency = (home_off_array / median_avg_home_off_df.iloc[0]['PTS/Poss']) * \
                                        (away_def_array / median_avg_away_def_df.iloc[0]['PTS/Poss'])
                              
        away_diametric_off_efficiency = (away_off_array / median_avg_away_off_df.iloc[0]['PTS/Poss']) * \
                                        (home_def_array / median_avg_home_def_df.iloc[0]['PTS/Poss'])
                              
        #AVERAGE DIAMETRIC OFFENSIVE EFFICIENCY
        average_home_diametric_off_efficiency = np.median(home_diametric_off_efficiency)
        average_away_diametric_off_efficiency = np.median(away_diametric_off_efficiency)              

        #AVERAGE POSSESSIONS - EACH TEAM'S PACE IS AVERAGE OF THEIR OFF AND OPPONENT'S DEF POSSESSIONS
        home_team_pace_score = (home_team_off_adj.iloc[0]['Possessions'] + away_team_def_adj.iloc[0]['Possessions']) / 2
        away_team_pace_score = (away_team_off_adj.iloc[0]['Possessions'] + home_team_def_adj.iloc[0]['Possessions']) / 2
        average_possessions = (home_team_pace_score + away_team_pace_score) / 2
                              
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
        average_spread = np.median(home_total_pts_array - away_total_pts_array)
        average_home_pts = np.median(home_total_pts_array)
        average_away_pts = np.median(away_total_pts_array)

                              
        #RESULT DICT - STORING RESULTS IN DICTIONARY FOR EASY CALLING
        result_dict = {
                        'home_team_off_gamelog_adj': home_team_off_gamelog_adj,
                        'home_team_def_gamelog_adj': home_team_def_gamelog_adj,
                        'away_team_off_gamelog_adj': away_team_off_gamelog_adj,
                        'away_team_def_gamelog_adj': away_team_def_gamelog_adj,                
                        'avg_home_off_adj': avg_home_off_adj,
                        'avg_home_def_adj': avg_home_def_adj,
                        'avg_away_off_adj': avg_away_off_adj,
                        'avg_away_def_adj': avg_away_def_adj,
                        'median_avg_home_off_df': median_avg_home_off_df,
                        'median_avg_home_def_df': median_avg_home_def_df,
                        'median_avg_away_off_df': median_avg_away_off_df,
                        'median_avg_away_def_df': median_avg_away_def_df,                
                        'avg_league_home_off_stats_dict': avg_league_home_off_stats_dict,
                        'avg_league_home_def_stats_dict': avg_league_home_def_stats_dict,
                        'avg_league_away_off_stats_dict': avg_league_away_off_stats_dict,
                        'avg_league_away_def_stats_dict': avg_league_away_def_stats_dict,                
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
