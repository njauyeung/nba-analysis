import pandas as pd
import streamlit as st
import numpy as np
from basic_functions import *

######################################################################################################
#FUNCTION TO REDISTRIBUTE STATS OF INJURED PLAYERS TO REMAINING PLAYERS BASED ON POSITION & AVERAGES
######################################################################################################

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
                      adj_home_off_eff: float,
                      adj_away_off_eff: float,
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

        median_avg_home_off_df = calc_median_stats(df=avg_home_off, df_name='League Average Home Off', drop_cols=['Team_ID', 'Abbreviation', 'Team_Name'])
        median_avg_home_def_df = calc_median_stats(df=avg_home_def, df_name='League Average Home Def', drop_cols=['Team_ID', 'Abbreviation', 'Team_Name'])
        median_avg_away_off_df = calc_median_stats(df=avg_away_off, df_name='League Average Away Off', drop_cols=['Team_ID', 'Abbreviation', 'Team_Name'])
        median_avg_away_def_df = calc_median_stats(df=avg_away_def, df_name='League Average Away Def', drop_cols=['Team_ID', 'Abbreviation', 'Team_Name'])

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
     
        #DIAMETRIC SUMS OFFENSIVE EFFICIENCY AND DEFENSIVE EFFICIENCY
        home_diametric_off_efficiency = (adj_home_off_eff * home_off_array - median_avg_home_off_df.iloc[0]['PTS/Poss']) + \
                                        (away_def_array - median_avg_away_def_df.iloc[0]['PTS/Poss'])
                              
        away_diametric_off_efficiency = (adj_away_off_eff * away_off_array - median_avg_away_off_df.iloc[0]['PTS/Poss']) + \
                                        (home_def_array - median_avg_home_def_df.iloc[0]['PTS/Poss'])
                              
        #AVERAGE DIAMETRIC OFFENSIVE EFFICIENCY
        average_home_diametric_off_efficiency = np.median(home_diametric_off_efficiency)
        average_away_diametric_off_efficiency = np.median(away_diametric_off_efficiency)              

        #AVERAGE POSSESSIONS
        average_possessions = (home_team_off_adj.iloc[0]['Possessions'] + \
                               home_team_def_adj.iloc[0]['Possessions'] + \
                               away_team_off_adj.iloc[0]['Possessions'] + \
                               away_team_def_adj.iloc[0]['Possessions']) / 4
                              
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
