#LIBRARIES
from bs4 import BeautifulSoup
import datetime as dt
from datetime import datetime, timedelta
from headers import headers_list
from io import BytesIO
from names_props_list import *
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import random
import requests
#import sportsdataverse as sdv
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import Engine
import streamlit as st
import zipfile

######################################################################################################
# API - PLAYER / INJURY / TEAMS DATA
######################################################################################################

#FUNCTION TO GET BASKETBALL PLAYERS DATA
def get_basketball_data(
        league_selection: str,
        season: int,
        show_error=False,
        engine: Engine = None,
        headers_list: list = None,
        progress_text = None,
        progress_bar = None
):
        '''
        Function - Pulls Basketball Player Data

        Parameters
        - league_selection: League Selection
        - season: Season Selection
        - engine: Database Engine Object for Inspection
        - show_error: Display Error - Default is True
        - headers_list: List of Headers for Web Browser Simulation
        - progress_text: Streamlit Progress Text Container to Identify Progress
        - progress_bar: Streamlit Progress Bar Container to Identify Progress

        Returns
        - players_gamelogs_df: pd.DataFrame of All Players Gamelogs in League for Season
        - players_list: list of Players in League for Season
        - injury_df: pd.DataFrame of Injuries

        - teams_df: pd.DataFrame of Teams in League for Season       
        - teams_list: list of Teams in League for Season
        - teams_rosters_df: pd.DataFrame of Teams Roster
        - teams_gamelogs_df: pd.DataFrame of All Teams Gamelogs in League for Season
        - away_gamelogs: pd.DataFrame of Away Gamelogs
        - home_gamelogs: pd.DataFrame of Home Gamelogs
        - boxscores: pd.DataFrame of Boxscores

        - avg_away_def: pd.DataFrame of Average Away Defensive Stats
        - avg_home_def: pd.DataFrame of Average Home Defensive Stats
        - avg_away_off: pd.DataFrame of Average Away Offensive Stats
        - avg_home_off: pd.DataFrame of Average Home Offensive Stats
        - df_away_off: pd.DataFrame of Away Offensive Stats
        - df_home_off: pd.DataFrame of Home Offensive Stats
        - df_away_def: pd.DataFrame of Away Defensive Stats
        - df_home_def: pd.DataFrame of Home Defensive Stats
        '''
        
        #DATA - DEFINING TODAY
        today = dt.date.today()

        #DATA - GET SEASON YEARS
        nba_season_year = get_nba_season_year(
                current_date=today,
                current_year=today.year
        )

        mbb_season_year = get_ncaab_season_year(
                current_date=today,
                current_year=today.year
        )                

        #PROGRESS - UPDATE PROGRESS BAR AND PROGRESS TEXT
        update_progress(
                progress_bar=progress_bar, 
                progress_text=progress_text,
                pct=0.05,
                msg='Data - Inspecting Database Tables...'
        )
        
        #DATA - CHECK IF TABLES EXIST IN DATABASE
        inspector = inspect(engine)
        db_existing_tables = set(inspector.get_table_names())

        #PLAYERS - TABLE NAMES
        players_gamelogs_table_name = f'{league_selection}_players_stats_{season}'
        players_roster_table_name = f'{league_selection}_players_roster_{season}'
        players_injuries_table_name = f'{league_selection}_injuries_{season}'

        #TEAMS - BASIC - TABLE NAMES
        teams_ids_table_name = f'{league_selection}_teams_{season}'
        teams_schedules_table_name = f'{league_selection}_teams_schedules_{season}'

        #TEAMS - GAMELOGS - TABLE NAMES
        teams_gamelogs_table_name = f'{league_selection}_gamelog_{season}'
        home_gamelogs_table_name = f'{league_selection}_home_gamelogs_{season}'
        away_gamelogs_table_name = f'{league_selection}_away_gamelogs_{season}'
        boxscores_table_name = f'{league_selection}_boxscores_{season}'

        #TEAMS - HOME / AWAY - TABLE NAMES
        avg_away_def_table_name = f'{league_selection}_avg_away_def_{season}'
        avg_home_def_table_name = f'{league_selection}_avg_home_def_{season}'
        avg_away_off_table_name = f'{league_selection}_avg_away_off_{season}'
        avg_home_off_table_name = f'{league_selection}_avg_home_off_{season}'
        df_home_def_table_name = f'{league_selection}_df_home_def_{season}'
        df_away_def_table_name = f'{league_selection}_df_away_def_{season}'
        df_home_off_table_name = f'{league_selection}_df_home_off_{season}'
        df_away_off_table_name = f'{league_selection}_df_away_off_{season}'        

        #DATA - INITIALIZE TEAMS ROSTERS LIST / PLAYERS GAMELOGS LIST / TEAMS GAMELOGS LIST
        teams_rosters = []
        players_gamelogs = []
        teams_gamelogs = []

        ############################################################################################
        #DATA - PLAYERS INJURIES
        ############################################################################################        

        #PROGRESS - UPDATE PROGRESS BAR AND PROGRESS TEXT
        update_progress(
                progress_bar=progress_bar, 
                progress_text=progress_text,
                pct=0.10,
                msg='Data - Pulling Injuries Data...'
        )
        
        #DATA - ONLY PULL INJURIES DATA FOR NBA
        if (nba_season_year == season and
            league_selection == 'nba'
        ):
        
                #RETURN - PULL INJURIES
                injury_df = get_injury_data(headers_list=headers_list)

                #DATA - WRITE INJURIES TO DATABASE
                replace_db_table(
                        new_df=injury_df,
                        table_name=players_injuries_table_name,
                        engine=engine,
                        key_column_name='Player_ID'
                )

        else:
                #RETURN - EMPTY INJURIES DATAFRAME FROM API
                injury_df = pd.DataFrame()
        
        ######################################################################################
        #DATA - CHECK 1 - TEAMS SCHEDULE EXIST
        ######################################################################################

        #PROGRESS - UPDATE PROGRESS BAR AND PROGRESS TEXT
        update_progress(
                progress_bar=progress_bar, 
                progress_text=progress_text,
                pct=0.15,
                msg='Data - Pulling Teams and Schedules...'
        )
        
        if teams_schedules_table_name not in db_existing_tables:

                #DATA - INITIALIZE TEAMS SCHEDULES
                teams_schedules = []
                
                ##############################################################################
                #DATA - CHECK 2 - TEAM IDS EXIST
                ##############################################################################
                
                if teams_ids_table_name not in db_existing_tables:
                        
                        #DATA - PULL TEAM IDS FROM API
                        teams_ids = get_teams_ids(
                                league_selection=league_selection,
                                headers_list=headers_list
                        )

                        #DATA - WRITE TEAMS TO DATABASE
                        replace_db_table(
                                new_df=teams_ids,
                                table_name=teams_ids_table_name,
                                engine=engine,
                                key_column_name='Team_ID'
                        )

                else:
                        
                        #DATA - PULL TEAM IDS FROM DATABASE
                        teams_ids = select_table(
                                table_name=teams_ids_table_name,
                                engine=engine
                        )

                ##############################################################################
                #DATA - PULL THE TEAM SCHEDULES FOR EACH TEAM
                ##############################################################################
                
                for team_id in teams_ids['Team_ID']:

                        #DATA - PULL TEAM SCHEDULE
                        teams_schedule = get_teams_schedule(
                                league_selection=league_selection,
                                season=season,
                                team_id=team_id,
                                headers_list=headers_list
                        )

                        #DATA - APPEND TEAM SCHEDULE
                        teams_schedules.append(teams_schedule)

                #DATA - COBMINE DATAFRAMES TOGETHER
                teams_schedules_df = pd.concat(teams_schedules, ignore_index=True)

                #DATA - ADD UID
                teams_schedules_df['UID'] = (
                        teams_schedules_df['Game_ID'].astype(str) + 
                        '_' + 
                        teams_schedules_df['Abbreviation'].astype(str)
                )
                
                #DATA - DROP DUPLICATE GAMES
                teams_schedules_df = teams_schedules_df.drop_duplicates(
                        subset=['UID'],
                        keep='first'
                )

                if teams_schedules_df is not None and not teams_schedules_df.empty:
                        
                        #DATA - WRITE TEAMS SCHEDULES TO DATABASE
                        replace_db_table(
                                new_df=teams_schedules_df,
                                table_name=teams_schedules_table_name,
                                engine=engine,
                                key_column_name='UID'
                        )

        else:
                
                #DATA - PULL TEAMS SCHEDULE FROM DATABASE
                teams_schedules_df = select_table(
                        table_name=teams_schedules_table_name,
                        engine=engine
                )                

                #DATA - PULL TEAMS FROM DATABASE
                teams_ids = select_table(
                        table_name=teams_ids_table_name,
                        engine=engine
                )
        
        ############################################################################################
        #DATA - CHECK 3 - GAMELOGS EXIST
        ############################################################################################

        #PROGRESS - UPDATE PROGRESS BAR AND PROGRESS TEXT
        update_progress(
                progress_bar=progress_bar, 
                progress_text=progress_text,
                pct=0.20,
                msg='Data - Filtering Teams Schedules...'
        )
        
        if (
                (players_gamelogs_table_name not in db_existing_tables) or
                (teams_gamelogs_table_name not in db_existing_tables)
        ):

                #DATA - DEFINE PLAYERS_GAMELOGS AS NONE
                players_gamelogs_df = None
                teams_gamelogs_df = None
                
                #DATA - DEFINE TEAMS SCHEDULES TO PULL
                teams_schedules_df = teams_schedules_df
                
        else:
                #DATA - PULL PLAYERS_GAMELOGS FROM DATABASE
                players_gamelogs_df = select_table(
                        table_name=players_gamelogs_table_name,
                        engine=engine
                )                      

                #DATA - DEFINE TEAMS SCHEDULES TO PULL
                #DATA - REMAINING TEAMS SCHEDULES NOT IN PLAYERS_GAMELOGS
                teams_schedules_df = teams_schedules_df[
                        ~teams_schedules_df['Game_ID'].isin(players_gamelogs_df['Game_ID'])
                ]
        
        ############################################################################################
        #DATA - TEAMS SCHEDULES
        ############################################################################################
        
        #RETURN - CREATE TEAMS LIST
        teams_list = teams_ids['Team_Name'].tolist()

        #DATA - FILTER FOR ONLY GAME DATES THAT ARE < TODAY FOR PAST GAMES
        teams_schedules_df = teams_schedules_df[teams_schedules_df['Game_Date'] < today]

        #DATA - UNIQUE DICT OF GAME_IDs WITH GAME DATES
        unique_games_dict = dict(zip(
                teams_schedules_df['Game_ID'],
                teams_schedules_df['Game_Date']
        ))
        
        ############################################################################################
        #DATA - GAMELOGS
        ############################################################################################        

        #PROGRESS - UPDATE PROGRESS BAR AND PROGRESS TEXT
        update_progress(
                progress_bar=progress_bar, 
                progress_text=progress_text,
                pct=0.25,
                msg='Data - Pulling Gamelogs...'
        )

        #PROGRESS - LENGTH OF GAME_IDS PULLING
        games_to_pull = len(unique_games_dict)

        #PROGRESS - DEFINE START AND END PERCENTAGES
        games_start_pct = 0.25
        games_end_pct = 0.80
        
        #DATA - PULL GAMELOGS FOR EACH GAME_ID DEFINED AND FILTERED TEAMS SCHEDULES
        for game, (game_id, game_date) in enumerate(unique_games_dict.items(), start=1):
                
                #DATA - PULL GAMELOGS
                results = get_gamelogs(
                        league_selection=league_selection,
                        event_id=game_id,
                        headers_list=headers_list
                )

                players_gamelog = results['players']
                teams_gamelog = results['teams']

                #DATA - APPEND GAMELOGS
                players_gamelogs.append(players_gamelog)
                teams_gamelogs.append(teams_gamelog)

                #PROGRESS - CALCULATE PROGRESS BETWEEN START AND END PERCENTAGES
                updated_pct = (
                        games_start_pct + 
                        (game / games_to_pull) * 
                        (games_end_pct - games_start_pct)
                )

                #PROGRESS - UPDATE PROGRESS BAR AND PROGRESS TEXT
                update_progress(
                        progress_bar=progress_bar, 
                        progress_text=progress_text,
                        pct=updated_pct,
                        msg=f'Data - Pulling Game {game} of {games_to_pull} - (Game_ID: {game_id})...'
                )

        ############################################################################################ 
        #DATA - COBMINE NEW GAMELOGS ROWS
        ############################################################################################ 

        #PROGRESS - UPDATE PROGRESS BAR AND PROGRESS TEXT
        update_progress(
                progress_bar=progress_bar, 
                progress_text=progress_text,
                pct=0.85,
                msg='Data - Combining Gamelogs and Calculating Efficiencies...'
        )
        
        if (
                (not all(df.empty for df in players_gamelogs)) and 
                (not all(df.empty for df in teams_gamelogs))
        ):

                ##################################################################################### 
                #DATA - PLAYERS GAMELOGS
                ##################################################################################### 

                #DATA - CONCATENATE NEW GAMELOGS TOGETHER IN DATAFRAME
                new_players_gamelogs_df = pd.concat(players_gamelogs, ignore_index=True)    

                #DATA - ADD GAME_ID_PLAYER_ID UNIQUE IDENTIFIERS
                new_players_gamelogs_df['Game_ID_Player_ID'] = (
                        new_players_gamelogs_df['Game_ID'].astype(str) +
                        '_' +
                        new_players_gamelogs_df['Player_ID'].astype(str)
                )

                #DATA - REMOVE DUPLICATES OF GAME_ID_PLAYER_ID
                new_players_gamelogs_df = new_players_gamelogs_df.drop_duplicates(
                        subset='Game_ID_Player_ID',
                        keep='first'
                )

                ##################################################################################### 
                #DATA - TEAMS GAMELOGS
                ##################################################################################### 
                
                #DATA - CONCATENATE NEW GAMELOGS TOGETHER IN DATAFRAME
                new_teams_gamelogs_df = pd.concat(teams_gamelogs, ignore_index=True)
                
                #DATA - ADD GAME_ID_TEAM_ID UNIQUE IDENTIFIERS
                new_teams_gamelogs_df['Game_ID_Team_ID'] = (
                        new_teams_gamelogs_df['Game_ID'].astype(str) +
                        '_' +
                        new_teams_gamelogs_df['Team_ID'].astype(str)
                )

                #DATA - REMOVE DUPLICATES OF GAME_ID_TEAM_ID
                new_teams_gamelogs_df = new_teams_gamelogs_df.drop_duplicates(
                        subset='Game_ID_Team_ID',
                        keep='first'
                )

                #DATA - COMBINE GAME_ID FOR TEAMS GAMELOGS
                teams_results = calculate_game_id(df=new_teams_gamelogs_df)

                #DATA - TEAMS GAMELOGS / HOME GAMELOGS / AWAY GAMELOGS / BOXSCORES
                new_teams_gamelogs_df = teams_results['combined_df']
                new_home_gamelogs = teams_results['home_df']
                new_away_gamelogs = teams_results['away_df']
                new_boxscores = new_teams_gamelogs_df[[
                        'Game_ID',                #GAME_ID
                        'Game_Date',              #GAME_DATE
                        'Team_Name',              #TEAM_NAME
                        'Home_Away',              #HOME_AWAY
                        'PTS',                    #PTS
                        'Opp_Team_Name',          #OPP_TEAM_NAME
                        'Opp_Home_Away',          #OPP_HOME_AWAY
                        'Opp_PTS'                 #OPP_PTS
                ]].copy()                

                ##################################################################################### 
                #DATA - WRITE PLAYERS STATS TO DATABASE IF NOT EXIST
                ##################################################################################### 
                
                if players_gamelogs_table_name not in db_existing_tables:

                        if new_players_gamelogs_df is not None and not new_players_gamelogs_df.empty:
                        
                                #DATA - WRITE PLAYERS STATS TO DATABASE
                                replace_db_table(
                                        new_df=new_players_gamelogs_df,
                                        table_name=players_gamelogs_table_name,
                                        engine=engine,
                                        key_column_name='Game_ID_Player_ID'
                                )

                        #############################################################################
                        #DATA - DEFINE PLAYERS GAMELOGSS
                        #############################################################################
                        
                        #RETURN - PLAYERS GAMELOGS
                        players_gamelogs_df = new_players_gamelogs_df

                else:

                        #DATA - APPEND PLAYERS STATS TO DATABASE
                        append_db_table_rows(
                                 new_df=new_players_gamelogs_df,
                                 table_name=players_gamelogs_table_name,
                                 engine=engine,
                                 key_column_name='Game_ID_Player_ID'
                        )

                        #############################################################################
                        #DATA - DEFINE PLAYERS GAMELOGSS
                        #############################################################################
                        
                        #RETURN - PULL NEW PLAYERS GAMELOGS
                        players_gamelogs_df = select_table(
                                table_name=players_gamelogs_table_name,
                                engine=engine
                        )       

                ##################################################################################### 
                #DATA - WRITE TEAMS STATS TO DATABASE IF NOT EXIST
                ##################################################################################### 

                if teams_gamelogs_table_name not in db_existing_tables:                

                        #DATA - WRITE NEW GAMELOGS AND BOXSCORES TABLES TO DATABASE
                        teams_gamelogs_tables = [
                                (new_teams_gamelogs_df, teams_gamelogs_table_name, 'Game_ID'),
                                (new_home_gamelogs, home_gamelogs_table_name, 'Game_ID'),
                                (new_away_gamelogs, away_gamelogs_table_name, 'Game_ID'),
                                (new_boxscores, boxscores_table_name, 'Game_ID')
                        ]

                        for df_to_write, table_name, key in teams_gamelogs_tables:
                                
                                if df_to_write is not None and not df_to_write.empty:
                                        
                                        replace_db_table(
                                                new_df=df_to_write,
                                                table_name=table_name,
                                                engine=engine,
                                                key_column_name=key
                                        )

                        #############################################################################
                        #DATA - DEFINE TEAMS GAMELOGS / HOME GAMELOGS / AWAY GAMELOGS / BOXSCORES
                        ############################################################################# 
                        
                        #RETURN - TEAMS GAMELOGS / HOME GAMELOGS / AWAY GAMELOGS / BOXSCORES
                        teams_gamelogs_df = new_teams_gamelogs_df
                        home_gamelogs = new_home_gamelogs
                        away_gamelogs = new_away_gamelogs
                        boxscores = new_boxscores
                
                else:

                        #DATA - APPEND NEW GAMELOGS AND BOXSCORES TABLES TO DATABASE
                        teams_gamelogs_tables = [
                                (new_teams_gamelogs_df, teams_gamelogs_table_name, 'Game_ID'),
                                (new_home_gamelogs, home_gamelogs_table_name, 'Game_ID'),
                                (new_away_gamelogs, away_gamelogs_table_name, 'Game_ID'),
                                (new_boxscores, boxscores_table_name, 'Game_ID')
                        ]                        

                        for df_to_write, table_name, key in teams_gamelogs_tables:
                                append_db_table_rows(
                                         new_df=df_to_write,
                                         table_name=table_name,
                                         engine=engine,
                                         key_column_name=key
                                )                        

                        #############################################################################
                        #DATA - DEFINE TEAMS GAMELOGS / HOME GAMELOGS / AWAY GAMELOGS / BOXSCORES
                        #############################################################################

                        #RETURN - PULL NEW TEAMS GAMELOGS
                        teams_gamelogs_df = select_table(
                                table_name=teams_gamelogs_table_name,
                                engine=engine
                        )    

                        #RETURN - PULL NEW HOME GAMELOGS
                        home_gamelogs = select_table(
                                table_name=home_gamelogs_table_name,
                                engine=engine
                        )  

                        #RETURN - PULL NEW AWAY GAMELOGS
                        away_gamelogs = select_table(
                                table_name=away_gamelogs_table_name,
                                engine=engine
                        )  

                        #RETURN - PULL NEW BOXSCORES
                        boxscores = select_table(
                                table_name=boxscores_table_name,
                                engine=engine
                        )  

                ##################################################################################### 
                #DATA - CALCULATE AWAY & HOME OFFENSIVE & DEFENSIVE GAMELOGS & EFFICIENCY
                #####################################################################################
                
                #DATA - CALCULATION COLUMNS
                teams_gamelogs_calculation_columns = [
                        'FG',                  
                        'FGA',
                        'FG%',
                        '3PM',
                        '3PA',
                        '3P%',
                        'FT',
                        'FTA',
                        'FT%',
                        'ORB',
                        'DRB',
                        'TRB',
                        'AST',
                        'STL',
                        'BLK',
                        'TOV',
                        'PF',
                        'PTS'
                ]

                #DATA - OFFENSIVE AND DEFENSIVE EFFIICINECY RENAME DICTIONARY
                teams_offensive_defensive_efficiency_dict = {
                        'Opp_Team_ID': 'Team_ID',
                        'Opp_Team_Name': 'Team_Name',
                        'Opp_Home_Away': 'Home_Away',
                        'Opp_FG': 'FG',
                        'Opp_FGA': 'FGA',
                        'Opp_FG%': 'FG%',
                        'Opp_3PM': '3PM',
                        'Opp_3PA': '3PA',
                        'Opp_3P%': '3P%',
                        'Opp_FT': 'FT',
                        'Opp_FTA': 'FTA',
                        'Opp_FT%': 'FT%',
                        'Opp_ORB': 'ORB',
                        'Opp_DRB': 'DRB',
                        'Opp_TRB': 'TRB',
                        'Opp_AST': 'AST',
                        'Opp_STL': 'STL',
                        'Opp_BLK': 'BLK',
                        'Opp_TOV': 'TOV',
                        'Opp_PF': 'PF',
                        'Opp_PTS': 'PTS',
                }  

                ##################################################################################### 
                #DATA - CALCULATE TEAM AVERAGES - HOME & AWAY - OFFENSE
                ##################################################################################### 
                
                #DATA - OFFENSIVE STATISTICS - AWAY
                away_off_df = teams_gamelogs_df[
                        ['Game_Date', 'Game_ID', 'Team_Name', 'Home_Away'] + 
                        teams_gamelogs_calculation_columns
                ]

                away_off_df = away_off_df.rename(columns=teams_offensive_defensive_efficiency_dict)

                #DATA - CALCULATE AWAY OFFENSIVE EFFICIENCY
                avg_away_off = calculate_off_def(
                        gamelog_df=away_gamelogs,
                        merge_df=teams_ids,
                        bb_calc_cols=teams_gamelogs_calculation_columns
                )

                #DATA - CALCULATE HOME OFFENSIVE EFFICIENCY
                home_off_df = teams_gamelogs_df[
                        ['Game_Date', 'Game_ID', 'Opp_Team_Name', 'Opp_Home_Away'] + 
                        ['Opp_' + col for col in teams_gamelogs_calculation_columns]
                ]

                home_off_df = home_off_df.rename(columns=teams_offensive_defensive_efficiency_dict)

                #DATA - CALCULATE HOME OFFENSIVE EFFICIENCY
                avg_home_off = calculate_off_def(
                        gamelog_df=home_gamelogs,
                        merge_df=teams_ids,
                        bb_calc_cols=teams_gamelogs_calculation_columns
                )

                ##################################################################################### 
                #DATA - CALCULATE TEAM AVERAGES - HOME & AWAY - DEFENSE
                ##################################################################################### 

                #DATA - DEFENSIVE STATISTICS - AWAY
                away_def_df = teams_gamelogs_df[
                        ['Game_Date', 'Game_ID', 'Team_Name', 'Home_Away'] + 
                        ['Opp_' + col for col in teams_gamelogs_calculation_columns]
                ]

                away_def_df = away_def_df.rename(columns=teams_offensive_defensive_efficiency_dict)

                #DATA - CALCULATE AWAY DEFENSIVE EFFICIENCY
                avg_away_def = calculate_off_def(
                        gamelog_df=away_def_df,
                        merge_df=teams_ids,
                        bb_calc_cols=teams_gamelogs_calculation_columns
                )
                
                #DATA - DEFENSIVE STATISTICS - HOME
                home_def_df = teams_gamelogs_df[
                        ['Game_Date', 'Game_ID', 'Opp_Team_Name', 'Opp_Home_Away'] +
                        teams_gamelogs_calculation_columns
                ]

                home_def_df = home_def_df.rename(columns=teams_offensive_defensive_efficiency_dict)

                #RETURN - HOME DEFENSIVE EFFICIENCY
                avg_home_def = calculate_off_def(
                        gamelog_df=home_def_df,
                        merge_df=teams_ids,
                        bb_calc_cols=teams_gamelogs_calculation_columns
                )

                ##################################################################################### 
                #DATA - WRITE TABLES TO DATABASE
                ##################################################################################### 

                home_away_off_def_tables = [
                        (away_off_df, df_away_off_table_name, 'Game_ID'),
                        (home_off_df, df_home_off_table_name, 'Game_ID'),
                        (away_def_df, df_away_def_table_name, 'Game_ID'),
                        (home_def_df, df_home_def_table_name, 'Game_ID'),
                        (avg_away_def, avg_away_def_table_name, 'Team_ID'),
                        (avg_home_def, avg_home_def_table_name, 'Team_ID'),
                        (avg_away_off, avg_away_off_table_name, 'Team_ID'),
                        (avg_home_off, avg_home_off_table_name, 'Team_ID')
                ]

                for df_to_write, table_name, key in home_away_off_def_tables:

                        if df_to_write is not None and not df_to_write.empty:
                                
                                replace_db_table(
                                        new_df=df_to_write,
                                        table_name=table_name,
                                        engine=engine,
                                        key_column_name=key
                                )
        
        else:
                
                #####################################################################################
                #DATA - PULL DATABASE TABLES IF EXISTS
                #####################################################################################
                try:
                
                        ############################################################################
                        #DATA - DEFINE PLAYERS GAMELOGSS
                        ############################################################################
                        
                        #RETURN - PULL NEW PLAYERS GAMELOGS
                        players_gamelogs_df = select_table(
                                table_name=players_gamelogs_table_name,
                                engine=engine
                        )     
        
                        ############################################################################
                        #DATA - DEFINE TEAMS GAMELOGS / HOME GAMELOGS / AWAY GAMELOGS / BOXSCORES
                        ############################################################################
        
                        #RETURN - PULL NEW TEAMS GAMELOGS
                        teams_gamelogs_df = select_table(
                                table_name=teams_gamelogs_table_name,
                                engine=engine
                        )    
        
                        #RETURN - PULL NEW HOME GAMELOGS
                        home_gamelogs = select_table(
                                table_name=home_gamelogs_table_name,
                                engine=engine
                        )  
        
                        #RETURN - PULL NEW AWAY GAMELOGS
                        away_gamelogs = select_table(
                                table_name=away_gamelogs_table_name,
                                engine=engine
                        )  
        
                        #RETURN - PULL NEW BOXSCORES
                        boxscores = select_table(
                                table_name=boxscores_table_name,
                                engine=engine
                        )  
        
                        ############################################################################
                        #DATA - DEFINE TEAMS GAMELOGS / HOME GAMELOGS / AWAY GAMELOGS / BOXSCORES
                        ############################################################################
               
                        #RETURN - PULL AWAY OFFENSIVE GAMELOGS
                        away_off_df = select_table(
                                table_name=df_away_off_table_name,
                                engine=engine
                        )
        
                        #RETURN - PULL HOME OFFENSIVE GAMELOGS
                        home_off_df = select_table(
                                table_name=df_home_off_table_name,
                                engine=engine
                        )
        
                        #RETURN - PULL AWAY DEFENSIVE GAMELOGS
                        away_def_df = select_table(
                                table_name=df_away_def_table_name,
                                engine=engine
                        )
        
                        #RETURN - PULL HOME DEFENSIVE GAMELOGS
                        home_def_df = select_table(
                                table_name=df_home_def_table_name,
                                engine=engine
                        )
        
                        #RETURN - PULL AVG AWAY DEFENSIVE EFFICIENCY
                        avg_away_def = select_table(
                                table_name=avg_away_def_table_name,
                                engine=engine
                        )
        
                        #RETURN - PULL AVG HOME DEFENSIVE EFFICIENCY
                        avg_home_def = select_table(
                                table_name=avg_home_def_table_name,
                                engine=engine
                        )
        
                        #RETURN - PULL AVG AWAY OFFENSIVE EFFICIENCY
                        avg_away_off = select_table(
                                table_name=avg_away_off_table_name,
                                engine=engine
                        )
        
                        #RETURN - PULL AVG HOME OFFENSIVE EFFICIENCY
                        avg_home_off = select_table(
                                table_name=avg_home_off_table_name,
                                engine=engine
                        )

                #####################################################################################
                #RETURN - EMPTY DATAFRAMES IF NOT EXISTS
                #####################################################################################
                
                except Exception as e:
                
                        players_gamelogs_df = pd.DataFrame()
                        teams_gamelogs_df = pd.DataFrame()
                        home_gamelogs = pd.DataFrame()
                        away_gamelogs = pd.DataFrame()
                        boxscores = pd.DataFrame()
                        away_off_df = pd.DataFrame()
                        home_off_df = pd.DataFrame()
                        away_def_df = pd.DataFrame()
                        home_def_df = pd.DataFrame()
                        avg_away_def = pd.DataFrame()
                        avg_home_def = pd.DataFrame()
                        avg_away_off = pd.DataFrame()
                        avg_home_off = pd.DataFrame()
        
        ############################################################################################
        #DATA - PLAYERS ROSTER
        ############################################################################################            

        #PROGRESS - UPDATE PROGRESS BAR AND PROGRESS TEXT
        update_progress(
                progress_bar=progress_bar, 
                progress_text=progress_text,
                pct=0.90,
                msg='Data - Pulling Teams Rosters...'
        )

        #PROGRESS - TEAMS ROSTERS TO PULL
        teams_rosters_to_pull = len(teams_ids)

        #PROGRESS - DEFINE START AND END PERCENTAGES
        teams_rosters_start_pct = 0.90
        teams_rosters_end_pct = 0.95
        
        #DATA - PULL TEAMS ROSTER
        for team, team_id in enumerate(teams_ids['Team_ID'], start=1):
                
                team_roster = get_team_roster(
                        league_selection=league_selection,
                        team_id=team_id,
                        headers_list=headers_list
                )

                teams_rosters.append(team_roster)

                #PROGRESS - CALCULATE PROGRESS BETWEEN START AND END PERCENTAGES
                updated_pct = (
                        teams_rosters_start_pct + 
                        (team / teams_rosters_to_pull) * 
                        (teams_rosters_end_pct - teams_rosters_start_pct)
                )

                #PROGRESS - UPDATE PROGRESS BAR AND PROGRESS TEXT
                update_progress(
                        progress_bar=progress_bar, 
                        progress_text=progress_text,
                        pct=updated_pct,
                        msg=f'Data - Pulling Team {team} of {teams_rosters_to_pull} - (Team_ID: {team_id}...'
                )        

        #PROGRESS - UPDATE PROGRESS BAR AND PROGRESS TEXT
        update_progress(
                progress_bar=progress_bar, 
                progress_text=progress_text,
                pct=1.00,
                msg='Data - Appending Teams rosters...'
        )
        
        #DATA - CHECK IF LIST IS NOT EMPTY
        if any(not df.empty for df in teams_rosters):
                
                #DATA - COMBINE DATAFRAMES TOGETHER
                teams_rosters_pre_merge = pd.concat(teams_rosters, ignore_index=True)
                
                #RETURN - ADD TEAM_NAME TO COLUMN
                teams_rosters_df = teams_rosters_pre_merge.merge(
                        teams_ids[['Team_ID', 'Abbreviation', 'Team_Name']],
                        on='Team_ID',
                        how='left'
                )

                #RETURN - PLAYERS LIST
                players_list = teams_rosters_df['Player'].tolist()

                #DATA - ONLY WRITE ROSTER IF CURRENT SEASON
                if (
                        (nba_season_year == season and league_selection == 'nba') or 
                        (mbb_season_year == season and league_selection == 'mens-college-basketball')
                ):

                        if teams_rosters_df is not None and not teams_rosters_df.empty:
                                
                                #DATA - WRITE TEAMS ROSTERS TO DATABASE
                                replace_db_table(
                                        new_df=teams_rosters_df,
                                        table_name=players_roster_table_name,
                                        engine=engine,
                                        key_column_name='Player_ID'
                                )                       
        
        else:
                #RETURN - EMPTY TEAMS ROSTERS
                teams_rosters_df = pd.DataFrame()

                #RETURN - PLAYERS LIST
                players_list = []
        
        ############################################################################################ 
        #DATA - RESULTS DICTIONARY           
        ############################################################################################ 
        
        results_dict = {'players_gamelogs_df': players_gamelogs_df,
                        'players_list': players_list,
                        'injury_df': injury_df,

                        'teams_df': teams_ids,
                        'teams_list': teams_list,
                        'teams_rosters_df': teams_rosters_df,
                        'teams_gamelogs_df': teams_gamelogs_df,
                        'away_gamelogs': away_gamelogs,
                        'home_gamelogs': home_gamelogs,
                        'boxscores': boxscores,

                        'avg_away_def': avg_away_def,
                        'avg_home_def': avg_home_def,
                        'avg_away_off': avg_away_off,
                        'avg_home_off': avg_home_off,
                        'df_away_off': away_off_df,
                        'df_home_off': home_off_df,
                        'df_away_def': away_def_df,
                        'df_home_def': home_def_df
                        }

        return results_dict 

######################################################################################################

#HELPER FUNCTION - UPDATES PROGRESS BAR
def update_progress(
        progress_bar = None,
        progress_text = None,
        pct: float = None,
        msg: str = None
):
        '''
        Function - Updates Streamlit Progress Bar

        Parameters
        - progress_bar: Progress Bar
        - progress_text: Progress Text
        - pct: Percentage of Progress in a Decimal (Float) Format
        - msg: Message of the Progress Text
        '''

        if progress_bar is not None:
                progress_bar.progress(pct)
        if progress_text is not None:
                progress_text.text(msg)

######################################################################################################

#FUNCTION TO GET BASKETBALL TEAMS DATA FROM SPORTSDATAVERSE API (NBA & NCAAB)
def get_teams_data(league_selection: str, 
                   bb_teams_drop_cols: list, 
                   bb_col_headers: list, 
                   bb_calc_cols: list,
                   season: int):    

        '''
        Function - Pulls Basketball Teams Data

        Parameters
        - league_selection: League Selection

        Returns
        - Teams Gamelogs: pd.DataFrame of Teams Gamelogs
        - Teams Rosters: pd.DataFrame of Teams Rosters
        '''
                           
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
        df_away_off = gamelogs[['Game_Date', 'Game_ID', 'Team_Name', 'Home_Away'] + bb_calc_cols]
        df_away_off = df_away_off.rename(columns=bb_off_def_rename_dict)

        avg_away_off = calculate_off_def(gamelog_df=away_gamelogs,
                                         merge_df=teams,
                                         bb_calc_cols=bb_calc_cols)

        #OFFENSIVE STATISTICS - HOME
        df_home_off = gamelogs[['Game_Date', 'Game_ID', 'Opp_Team_Name', 'Opp_Home_Away'] + ['Opp_' + col for col in bb_calc_cols]]
        df_home_off = df_home_off.rename(columns=bb_off_def_rename_dict)

        avg_home_off = calculate_off_def(gamelog_df=home_gamelogs,
                                         merge_df=teams,
                                         bb_calc_cols=bb_calc_cols)

        ######################################################################################################
        #CALCULATING TEAM AVERAGES - HOME & AWAY - DEFENSE
        ######################################################################################################
        
        #DEFENSIVE STATISTICS - AWAY
        df_away_def = gamelogs[['Game_Date', 'Game_ID', 'Team_Name', 'Home_Away'] + ['Opp_' + col for col in bb_calc_cols]]
        df_away_def = df_away_def.rename(columns=bb_off_def_rename_dict)

        avg_away_def = calculate_off_def(gamelog_df=df_away_def,
                                         merge_df=teams,
                                         bb_calc_cols=bb_calc_cols)

        #DEFENSIVE STATISTICS - HOME
        df_home_def = gamelogs[['Game_Date','Game_ID', 'Opp_Team_Name', 'Opp_Home_Away'] + bb_calc_cols]
        df_home_def = df_home_def.rename(columns=bb_off_def_rename_dict)

        avg_home_def = calculate_off_def(gamelog_df=df_home_def,
                                         merge_df=teams,
                                         bb_calc_cols=bb_calc_cols)

        ######################################################################################################
        #RESULTS DICT
        ######################################################################################################
        
        results_dict = {'teams_list': teams_list,
                        'teams_df': teams,
                        'gamelogs': gamelogs,
                        'away_gamelogs': away_gamelogs,
                        'home_gamelogs': home_gamelogs,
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
        
#FUNCTION TO GET BASKETBALL PLAYERS DATA (NBA & NCAAB)
def get_players_data(league_selection: str, 
                     player_drop_cols: list, 
                     player_col_headers: list, 
                     season: int):

        '''
        Function - Pulls Basketball Player Data

        Parameters
        - league_selection: League Selection

        Returns
        - Players Gamelogs: pd.DataFrame of Players Gamelogs
        - Players Stats: pd.DataFrame of Players Stats
        '''
                             
        #PREVIOUS SEASON SELECTION
        previous_season = season - 1
                       
        #LEAGUE SELECTION - PREVIOUS SEASON & CURRENT SEASON
        if league_selection == 'mbb':
                players_stats = sdv.mbb.load_mbb_player_boxscore(seasons=season, return_as_pandas=True)
                previous_players_stats = sdv.mbb.load_mbb_player_boxscore(seasons=previous_season, return_as_pandas=True)
        elif league_selection == 'nba':
                players_stats = sdv.nba.load_nba_player_boxscore(seasons=season, return_as_pandas=True)
                previous_players_stats = sdv.nba.load_nba_player_boxscore(seasons=previous_season, return_as_pandas=True)

        ######################################################################################################
        #CURRENT SEASON
        ######################################################################################################

        #DEFINE THE COLUMNS TO DROP & RENAME
        columns_to_drop = [col for col in player_drop_cols if col in players_stats.columns]
        columns_to_rename = {col: new_col for col, new_col in player_col_headers.items() if col in players_stats.columns}
                       
        #PLAYER STATS DATAFRAME
        players_stats = players_stats.drop(columns=columns_to_drop).rename(columns=columns_to_rename)

        #DROP COLUMNS WHERE PLAYER ID AND PLAYER NAME ARE NONE
        players_stats = players_stats[~(players_stats.duplicated(subset='Game_ID') &
                                        players_stats['Player_ID'].isna() &
                                        players_stats['Player'].isna()
                                       )]

        #CONVERT GAME_DATE COLUMN TO DATETIME IF NOT ALREADY
        players_stats['Game_Date'] = pd.to_datetime(players_stats['Game_Date'])

        #PLAYERS ROSTER DATAFRAME
        players_roster = players_stats[['Player_ID', 'Player', 'Position', 'Team_Name', 'Headshot', 'Game_Date']]
                       
        ######################################################################################################
        #PREVIOUS SEASON
        ######################################################################################################

        #DEFINE THE COLUMNS TO DROP & RENAME
        previous_columns_to_drop = [col for col in player_drop_cols if col in previous_players_stats.columns]
        previous_columns_to_rename = {col: new_col for col, new_col in player_col_headers.items() if col in previous_players_stats.columns}
                       
        #PLAYER STATS DATAFRAME
        previous_players_stats = previous_players_stats.drop(columns=previous_columns_to_drop).rename(columns=previous_columns_to_rename)

        #DROP COLUMNS WHERE PLAYER ID AND PLAYER NAME ARE NONE
        previous_players_stats = previous_players_stats[~(previous_players_stats.duplicated(subset='Game_ID') &
                                                          previous_players_stats['Player_ID'].isna() &
                                                          previous_players_stats['Player'].isna()
                                                          )]
                             
        #CONVERT GAME_DATE COLUMN TO DATETIME IF NOT ALREADY
        previous_players_stats['Game_Date'] = pd.to_datetime(previous_players_stats['Game_Date'])
  
        #PLAYERS ROSTER DATAFRAME
        previous_players_roster = previous_players_stats[['Player_ID', 'Player', 'Position', 'Team_Name', 'Headshot', 'Game_Date']]

        ######################################################################################################
        #PLAYERS ROSTER COMBINED
        ######################################################################################################

        #COMBINING PREVIOUS SEASON & CURRENT SEASON PLAYERS
        players_roster = pd.concat([players_roster, previous_players_roster], ignore_index=True)
                       
        #PLAYERS ROSTER DATAFRAME - KEEP ONLY THE MOST RECENT ROW FOR EACH PLAYER
        players_roster = (players_roster.sort_values(by=['Player_ID', 'Game_Date'], ascending=[True, False]) #SORT PLAYER_ID & GAME_DATE DESCENDING
                                        .drop_duplicates(subset='Player_ID', keep='first')
                                        .drop(columns=['Game_Date'])
                         )
                             
        #PLAYERS LISTING
        players_list = players_roster['Player'].tolist()

        ######################################################################################################
        #CLEANUP - HANDLE NULL VALUES ON PLAYER_ID FOR ROSTER AND PLAYER STATS
        ######################################################################################################
                             
        #PLAYER STATS - HANDLE NULL VALUES IN PLAYER ID
        if players_stats['Player_ID'].isna().sum() > 0:
                stats_start_id = 1000001
                stats_missing_player_ids = players_stats['Player_ID'].isna()
                stats_unique_ids = np.arange(stats_start_id, stats_start_id + stats_missing_player_ids.sum())

                #PLAYER STATS - ASSIGN UNIQUE IDENTIFIERS TO MISSING PLAYER_ID VALUES
                players_stats.loc[stats_missing_player_ids, 'Player_ID'] = stats_unique_ids

        #PLAYERS ROSTER - HANDLE NULL VALUES IN PLAYER ID
        if players_roster['Player_ID'].isna().sum() > 0:
                roster_start_id = 1000001
                roster_missing_player_ids = players_roster['Player_ID'].isna()
                roster_unique_ids = np.arange(roster_start_id, roster_start_id + roster_missing_player_ids.sum())   

                #PLAYER ROSTER - ASSIGN UNIQUE IDENTIFIERS TO MISSING PLAYER_ID VALUES
                players_roster.loc[roster_missing_player_ids, 'Player_ID'] = roster_unique_ids                             
                
        #COMBINING STRINGS OF PLAYER_ID
        players_stats['Game_ID_Player_ID'] = players_stats['Game_ID'].astype(str) + '_' + players_stats['Player_ID'].astype(str)

        #FINAL CHECK DROPPING DUPLICATES OF GAME_ID_PLAYER_ID COMBINING STRINGS OF PLAYER_ID
        players_stats = players_stats.drop_duplicates(subset='Game_ID_Player_ID', keep='first')
        
        #RETURN RESULTS DICTIONARY                     
        results_dict = {'players_stats': players_stats,
                        'players_roster': players_roster,
                        'players_list': players_list,
                        }

        return results_dict 

######################################################################################################

#CLEANING ROWS OF SPORTSDATAVERSE API CALL
def combine_game_id(df: pd.DataFrame,
                    drop_cols: list,
                    rename_cols: list,
                    game_id_col: str, 
                    col_headers: dict):
                            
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

######################################################################################################

#HELPER FUNCTION - GET TEAMS SCHEDULES
def get_gamelogs(
        league_selection: str,
        event_id: int,
        limit=200,
        show_error=False,
        headers_list: list = None
):
        
        '''
        Function - Pulls the Team and Players of an Event from a League

        Parameters
        - league_selection: League Selection
        - event_id: Event ID for a Specific Game
        - limit: Amount of Entries to Pull - Default is 200
        - show_error: Display Error - Default is True
        - headers_list: List of Headers for Web Browser Simulation

        Returns
        - player_df: pd.DataFrame of Players Stats
        - team_df: pd.DataFrame of Teams Stats
        '''       

        #DATA - SELECT RANDOM HEADER
        headers = random.choice(headers_list)
        
        #DATA - API URL
        url = (f'https://site.api.espn.com/apis/site/v2/sports/basketball/'
               f'{league_selection}/summary?'
               f'event={event_id}/'
        )
        
        r = requests.get(url)
        data = r.json()

        #DATA - IMPLEMENT URL CODE
        if r.status_code != 200:
                if show_error:
                        st.info(f'API Returned Status {r.status_code}')        

        #DATA - DEFINE SECTION
        gamelog = data['boxscore']

        #DATA - DEFINE GAME DATE & FORMAT IN YYYY-MM-DD
        game_date_str = data.get('header', {}).get('competitions', [])[0].get('date')

        if game_date_str:
                game_date = datetime.fromisoformat(game_date_str.replace('Z', '+00:00'))
                game_date = game_date.strftime('%Y-%m-%d')
        else:
                game_date = None
                
        #DATA - INITIALIZE BOX SCORES / TEAM / PLAYER LISTS
        team_scores = {}
        teams_list = []        
        players_list = []
        
        ##############################################################################################
        #DATA - BOX SCORES & WINNER
        ##############################################################################################

        for comp in data.get('header', {}).get('competitions', []):
                
                for competitor in comp.get('competitors', []):
                        
                        #DATA - TEAM ID
                        team_id = competitor.get('team', {}).get('id')
                        team_scores[team_id] = int(competitor.get('score', 0))
        
        ##############################################################################################
        #DATA - TEAMS
        ##############################################################################################
        
        #DATA - NAVIGATE TO GAMELOG
        for t in gamelog.get('teams', []):

                #DATA - TEAM INFO
                team_info = t.get('team', {})

                #DATA - TEAM ID
                team_id = team_info.get('id')

                #DATA - TEAMS STATS COLUMNS
                team_stats_columns = {
                        'fieldGoalsMade-fieldGoalsAttempted': 'FGM_FGA',
                        'fieldGoalPct': 'FG%',
                        'threePointFieldGoalsMade-threePointFieldGoalsAttempted': '3PM_3PA',
                        'threePointFieldGoalPct': '3P%',
                        'freeThrowsMade-freeThrowsAttempted': 'FTM_FTA',
                        'freeThrowPct': 'FT%',
                        'totalRebounds': 'TRB',
                        'offensiveRebounds': 'ORB',
                        'defensiveRebounds': 'DRB',
                        'assists': 'AST',
                        'steals': 'STL',
                        'blocks': 'BLK',
                        'turnovers': 'TOV',
                        'totalTechnicalFouls': 'Technical_Fouls',
                        'flagrantFouls': 'Flagrant_Fouls',
                        'turnoverPoints': 'TOV_PTS',
                        'fastBreakPoints': 'Fast_Break_PTS',
                        'pointsInPaint': 'PTS_In_Paint',
                        'fouls': 'PF',
                        'largestLead': 'Largest_Lead'
                }
                
                #DATA - INITIALIZE TEAM STATS DICTIONARY
                team_stats = {
                        'Game_ID': event_id,
                        'Game_Date': game_date,
                        'Team_ID': team_id,
                        'Team_Name': team_info.get('displayName'),
                        'Abbreviation': team_info.get('abbreviation'),
                        'Logo': team_info.get('logo'),
                        'Home_Away': t.get('homeAway'),
                        'PTS': team_scores.get(team_id)
                }

                #DATA - STATISTICS INTO LABELLED COLUMNS
                for stat in t.get('statistics', []):
                        stat_name = stat.get('name')
                        display_value = stat.get('displayValue')
                        
                        if stat_name in team_stats_columns:
                                col_name = team_stats_columns[stat_name]

                                #DATA - SPLIT MAKES & ATTEMPTS FROM SPLIT
                                if col_name in ['FGM_FGA', '3PM_3PA', 'FTM_FTA']:
                                        if isinstance(display_value, str) and '-' in display_value:
                                                made, attempted = display_value.split('-')
                                                if col_name == 'FGM_FGA':
                                                        team_stats['FG'] = int(made)
                                                        team_stats['FGA'] = int(attempted)

                                                elif col_name == '3PM_3PA':
                                                        team_stats['3PM'] = int(made)
                                                        team_stats['3PA'] = int(attempted)

                                                elif col_name == 'FTM_FTA':
                                                        team_stats['FT'] = int(made)
                                                        team_stats['FTA'] = int(attempted)

                                #DATA - STORE ALL OTHER STATS AS IS
                                else:
                                        #DATA - CONVERT TO FLOAT OR INT IF NUMERIC (REMOVE % FIRST)
                                        if isinstance(display_value, str):
                                                display_value = display_value.replace('%', '')
                                                display_value = float(display_value)
                                        
                                        team_stats[col_name] = display_value

                teams_list.append(team_stats)

        #DATA - TEAMS DATAFRAME
        teams_df = pd.DataFrame(teams_list)

        ##############################################################################################
        #DATA - PLAYERS
        ##############################################################################################

        #DATA - NAVIGATE TO GAMELOG
        for p in gamelog.get('players', []):

                #DATA - TEAM INFO
                team_info = p.get('team', {})
                team_name = team_info.get('displayName')
                team_abbr = team_info.get('abbreviation')

                #DATA - PLAYERS STATS COLUMNS
                player_stats_columns = {
                        'minutes': 'MP',
                        'fieldGoalsMade-fieldGoalsAttempted': 'FGM_FGA',
                        'threePointFieldGoalsMade-threePointFieldGoalsAttempted': '3PM_3PA',
                        'freeThrowsMade-freeThrowsAttempted': 'FTM_FTA',
                        'offensiveRebounds': 'ORB',
                        'defensiveRebounds': 'DRB',
                        'rebounds': 'TRB',
                        'assists': 'AST',
                        'steals': 'STL',
                        'blocks': 'BLK',
                        'turnovers': 'TOV',
                        'fouls': 'PF',
                        'plusMinus': 'Plus_Minus',
                        'points': 'PTS'
                }
                
                #DATA - INITIALIZE PLAYER STATS DICTIONARY
                for stat_group in p.get('statistics', []):
                        stat_keys = stat_group.get('keys', [])

                        for player in stat_group.get('athletes', []):
                        
                                #DATA - PLAYER INFO
                                player_info = player.get('athlete', {})

                                #DATA - INITIALIZE PLAYER STATS DICTIONARY
                                player_stats = {
                                        'Game_ID': event_id,
                                        'Game_Date': game_date,
                                        'Player_ID': player_info.get('id'),
                                        'Player': player_info.get('displayName'),
                                        'Team_Name': team_name,
                                        'Abbreviation': team_abbr,
                                        'Starter': player.get('starter'),
                                        'Did_Not_Play': player.get('didNotPlay'),
                                        'Ejected': player.get('ejected'),
                                        'Reason': player.get('reason'),
                                        'Headshot':  player_info.get('headshot', {}).get('href'),
                                        'Position': player_info.get('position', {}).get('abbreviation')
                                }

                                #DATA - MAP STATS TO COLUMNS
                                stats = player.get('stats', [])

                                #DATA - ZIP UP THE STATS TO THE COLUMNS
                                stats_dict = dict(zip(stat_keys, stats))
                                stats_dict_mapped = {
                                        player_stats_columns.get(k, k): v for k, v in stats_dict.items()
                                }
                                
                                for col_name, display_value in stats_dict_mapped.items():

                                        #DATA - SPLIT MAKES & ATTEMPTS FROM SPLIT
                                        if col_name in ['FGM_FGA', '3PM_3PA', 'FTM_FTA']:
                                                if isinstance(display_value, str) and '-' in display_value:
                                                        made, attempted = display_value.split('-')
                                                        if col_name == 'FGM_FGA':
                                                                player_stats['FG'] = int(made)
                                                                player_stats['FGA'] = int(attempted)
                        
                                                        elif col_name == '3PM_3PA':
                                                                player_stats['3PM'] = int(made)
                                                                player_stats['3PA'] = int(attempted)
        
                                                        elif col_name == 'FTM_FTA':
                                                                player_stats['FT'] = int(made)
                                                                player_stats['FTA'] = int(attempted)

                                        #DATA - STORE ALL OTHER STATS AS IS
                                        else:
                                                
                                                #DATA - CONVERT TO FLOAT OR INT IF NUMERIC (REMOVE % FIRST)
                                                if isinstance(display_value, str):
                                                        display_value = display_value.replace('%', '')
                                                        try:
                                                                display_value = float(display_value)      
                                                        except:
                                                                pass
                                        
                                                player_stats[col_name] = display_value
                        
                                players_list.append(player_stats)

        #DATA - PLAYERS DATAFRAME
        players_df = pd.DataFrame(players_list)

        return {
                'teams': teams_df, 
                'players': players_df
        }

######################################################################################################

#HELPER FUNCTION - GET TEAMS CURRENT ROSTER
def get_team_roster(
        league_selection: str,
        team_id: int,
        limit=400,
        show_error=False,
        headers_list: list = None
):

        '''
        Function - Pulls Current Team Roster for a League

        Parameters
        - league_selection: League Selection
        - team_id: Team ID
        - limit: Amount of Entries to Pull - Default is 400
        - show_error: Display Error - Default is True
        - headers_list: List of Headers for Web Browser Simulation

        Returns
        - team_roster: pd.DataFrame of Current Team Roster
        '''       

        #DATA - SELECT RANDOM HEADER
        headers = random.choice(headers_list)
        
        #DATA - API URL
        url = (f'https://site.api.espn.com/apis/site/v2/sports/basketball/'
               f'{league_selection}/teams/'
               f'{team_id}/roster'
        )
        
        r = requests.get(url)
        data = r.json()

        #DATA - IMPLEMENT URL CODE
        if r.status_code != 200:
                if show_error:
                        st.info(f'API Returned Status {r.status_code}')        

        #DATA - INITIALIZE ROSTER LIST
        roster_list = []

        for player in data['athletes']:
                
                #DATA - INITIALIZE ROSTER DICTIONARY
                roster_player = {
                        'Player_ID': player.get('id'),
                        'Player': player.get('displayName'),
                        'Team_ID': team_id,
                        'Weight_Pounds': player.get('weight'),
                        'Height_Inches': player.get('height'),
                        'Headshot': player.get('headshot', {}).get('href'),
                        'Age': player.get('age'),
                        'Position': player.get('position', {}).get('abbreviation')
                }                

                roster_list.append(roster_player)

        roster_df = pd.DataFrame(roster_list)

        return roster_df

######################################################################################################

#HELPER FUNCTION - GET TEAMS SCHEDULES
def get_teams_schedule(
        league_selection: str,
        season: int,
        team_id: int,
        season_type=2,
        limit=200,
        show_error=False,
        headers_list: list = None
):
        
        '''
        Function - Pulls a Team's Schedule

        Parameters
        - league_selection: League Selection
        - season: Selected Season
        - team_id: Team ID for selection
        - season_type: Selection of Games - Default is Regular Season (2)
                - 1 = Pre-Season
                - 2 = Regular Season
                - 3 = Post Season
        - limit: Amount of Entries to Pull - Default is 200
        - show_error: Display Error - Default is True
        - headers_list: List of Headers for Web Browser Simulation

        Returns
        - games_df: pd.DataFrame of Team Schedule
        '''       

        #DATA - SELECT RANDOM HEADER
        headers = random.choice(headers_list)
        
        #DATA - API URL
        url = (f'https://site.api.espn.com/apis/site/v2/sports/basketball/'
               f'{league_selection}/'
               f'teams/{team_id}/'
               f'schedule?season={season}&'
               f'seasontype={season_type}'
        )
        
        r = requests.get(url)
        data = r.json()

        #DATA - IMPLEMENT URL CODE
        if r.status_code != 200:
                if show_error:
                        st.info(f'API Returned Status {r.status_code}')        

        #DATA - SCHEDULE LIST
        games_list = []

        #DATA - NAVIGATE TO EVENTS
        events_data = data['events']     

        for game in events_data:
                #DATA - EVENT ID
                game_id = game.get('id')

                #DATA - GAME DATE
                game_date = game.get('date')
                if game_date:
                        game_date = datetime.fromisoformat(game_date.replace('Z', '+00:00')).date()

                #DATA - SEASON TYPE INFO
                season_type = game.get('seasonType', {}).get('name')

                #DATA - TEAMS
                for competition in game.get('competitions', []):
                        for competitor in competition.get('competitors', []):
                                team_info = competitor.get('team', {})

                                #DATA - TEAMS - LOGO
                                logo = None
                                if team_info.get('logos'):
                                        logo = team_info['logos'][0].get('href')

                                games_list.append({
                                        'Game_ID': game_id,
                                        'Game_Date': game_date,
                                        'Season_Type': season_type,
                                        'Team_ID': team_info.get('id'),
                                        'Team_Name': team_info.get('displayName'),
                                        'Abbreviation': team_info.get('abbreviation'),
                                        'Home_Away': competitor.get('homeAway'),
                                        'Logo': logo
                                })

        #DATA - CONVERT TO DATAFRAME
        games_df = pd.DataFrame(games_list)
        
        return games_df

######################################################################################################

#HELPER FUNCTION - GET TEAMS IDS
def get_teams_ids(
        league_selection: str,
        limit=400,
        show_error=False,
        headers_list: list = None
):
        
        '''
        Function - Pulls Team IDs for a League

        Parameters
        - league_selection: League Selection
        - limit: Amount of Entries to Pull - Default is 400
        - show_error: Display Error - Default is True
        - headers_list: List of Headers for Web Browser Simulation

        Returns
        - Team ID: pd.DataFrame of Teams ID
        '''

        #DATA - SELECT RANDOM HEADER
        headers = random.choice(headers_list)
        
        #DATA - API URL
        url = (f'https://site.api.espn.com/apis/site/v2/sports/basketball/'
               f'{league_selection}/teams?'
               f'limit={limit}'
        )
        r = requests.get(url, headers=headers)
        data = r.json()

        #DATA - IMPLEMENT URL CODE
        if r.status_code != 200:
                if show_error:
                        st.info(f'API Returned Status {r.status_code}')
        
        #DATA - NAVIGATE TO TEAMS LIST
        teams_data = data['sports'][0]['leagues'][0]['teams']

        #DATA - EXTRACT REQUIRED FIELDS
        teams_list = []
        for i in teams_data:
                team = i['team']
                logo = team['logos'][0]['href'] if team.get('logos') else None

                teams_list.append({
                        'Team_ID': team.get('id'),
                        'Abbreviation': team.get('abbreviation'),
                        'Team_Name': team.get('displayName'),
                        'Location': team.get('location'),
                        'Logo': logo
                })

        #DATA - CONVERT TO DATAFRAME
        teams_df = pd.DataFrame(teams_list)

        return teams_df

######################################################################################################

#HELPER FUNCTION - COMBINE GAME IDS TO FLATTEN EACH EVENT INTO ROWS
def calculate_game_id(df: pd.DataFrame):
        
        '''
        Function - Combines Game_ID of Teams Gamelogs Together

        Parameters
        - df: pd.DataFrame containing the Teams Gamelogs

        Returns
        - away_df: pd.DataFrame containing Away Teams Gamelogs
        - home_df: pd.DataFrame containing Home Teams Gamelogs
        - combined_df: pd.DataFrame containing Clean Teams Gamelogs
        '''        

        #DATA - SPLIT HOME AND AWAY DATAFRAMES
        away_df = df[df['Home_Away'] == 'away'].copy()
        home_df = df[df['Home_Away'] == 'home'].copy()

        #DATA - ADD PREFIX (OPP_) TO COLUMN HEADERS
        combined_home_df = home_df.add_prefix('Opp_')
        combined_away_df = away_df

        #DATA - FIX THE OPP_GAME_ID COLUMN NAME SO MERGE CAN HAPPEN
        combined_home_df = combined_home_df.rename(columns={'Opp_Game_ID': 'Game_ID'})
        
        #DATA - MERGE HOME AND AWAY DATAFRAMES ON GAME_ID
        combined_df = pd.merge(
                combined_away_df, 
                combined_home_df, 
                on='Game_ID',
                how='inner'
        )
 
        return {
                'away_df': away_df,
                'home_df': home_df,
                'combined_df': combined_df
        }          

######################################################################################################

#FUNCTION TO GET BASKETBALL PLAYERS DATA FROM SCRAPING BASKETBALL REFERENCE FOR INJURY DATA
def get_injury_data(
        limit=200,        
        show_error=True,
        headers_list: list = None
):

        '''
        Function - Pulls Latest Injuries Data for Players in a League

        Parameters
        - limit: Amount of Entries to Pull - Default is 200
        - show_error: Display Error - Default is True
        - headers_list: List of Headers for Web Browser Simulation
        
        Returns
        injury_df: pd.DataFrame with Columns: Player, Team, Date, Description
        '''

        #DATA - SELECT RANDOM HEADER
        headers = random.choice(headers_list)
        
        #DATA - API URL
        injury_url = 'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/injuries'
        r = requests.get(injury_url, headers=headers)
        
        if r.status_code != 200:
                if show_error:
                        st.info(f'ESPN Injuries API Returned Status {r.status_code}')

        data = r.json()

        injury_data = []

        for team in data.get('injuries', []):
                team_name = team.get('displayName')
                team_injuries = team.get('injuries', [])

                for injury_log in team_injuries:
                        player_info = injury_log.get('athlete', {})
                        headshot_url = player_info.get('headshot', {}).get('href')

                        if headshot_url:
                                player_id = headshot_url.split('/')[-1].split('.')[0]

                        else:
                                player_id = None
                                
                        injury_data.append({
                                'Player_ID': player_id,
                                'Player': player_info.get('displayName'),
                                'Team': team_name,
                                'Date': injury_log.get('date'),
                                'Status': injury_log.get('status'),
                                'Description': injury_log.get('shortComment')
                        })
        
        #CONVERT TO A DATAFRAME
        injury_df = pd.DataFrame(injury_data)

        #REPLACE DUPLICATE NAMES
        injury_df = injury_df.drop_duplicates(subset='Player', keep='first')

        #REPLACE NAMES IN INJURY DATAFRAME TO MATCH SPORTSDATAVERSE API
        injury_df = replace_names(df=injury_df, 
                                  column_name='Player', 
                                  replace_dict=player_names_replacement_dict)

        #REPLACE NAMES WITH THE INJURY DATAFRAME

        #CONVERT THE DATE COLUMN TO DATETIME FORMAT & FORMAT DATE COLUMN TO DD/MM/YY
        injury_df['Date'] = pd.to_datetime(injury_df['Date'], errors='coerce', utc=True)
        injury_df['Date'] = injury_df['Date'].dt.strftime('%y/%m/%d')          
        
        return injury_df

######################################################################################################
# API - GET ODDS FROM ODDS APID
######################################################################################################

#FUNCTION TO EXTRACT PLAYER ODDS FROM ODDS DATAFRAME
def extract_player_odds(odds_df: pd.DataFrame,
                        odds_dict: dict,
                        selected_odds_type: str,
                        ):
                         
        #EMPTY LIST TO STORE PROCESSED DATA
        odds_temp_dict = {}

        #ITERATE OVER THE ODDS DATAFRAME    
        for _, row in odds_df.iterrows():
                #UNIQUE KEY TO IDENTIFY EACH PLAYER, BOOKMAKER, AND GAME
                unique_key = (row['commence_time'], 
                              row['bookmaker'], 
                              row['home_team'], 
                              row['away_team'], 
                              row['description'], 
                              row[odds_dict[selected_odds_type]])

                #IF UNIQUE KEY NOT IN TEMP_DICT INITIALIZE ENTRY
                if unique_key not in odds_temp_dict:
                        odds_temp_dict[unique_key] = {'game_date': row['commence_time'],
                                                      'bookmaker': row['bookmaker'],
                                                      'home_team': row['home_team'],
                                                      'away_team': row['away_team'],
                                                      'selected_player': row['description'],
                                                      'player_prop': selected_odds_type,
                                                      'selected_props': row[odds_dict[selected_odds_type]],
                                                      'over_line': None,
                                                      'under_line': None
                                                       }
                #ASSIGN VALUES BASED ON OUTCOME_NAME
                if row['outcome_name'] == 'Over':
                        odds_temp_dict[unique_key]['over_line'] = row['price']
                elif row['outcome_name'] == 'Under':
                        odds_temp_dict[unique_key]['under_line'] = row['price']

        odds_data_list = list(odds_temp_dict.values())
        odds_df_updated = pd.DataFrame(odds_data_list)
        
        return_dict = {'odds_temp_dict': odds_temp_dict,
                       'odds_df_updated': odds_df_updated,
                       'odds_data_list': odds_data_list
                      }

        return return_dict

######################################################################################################

#FUNCTION TO GET THE ODDS
def get_odds(sport_key: str,
             regions: str,
             odds_api_key: str,
             odds_type: str):

        #EMPTY LIST OF DATAFRAMES TO STORE RESULTS
        odds_results_list = []

        #EVENTS DATAFRAME PULL - FUNCTION
        events_df = get_events_odds_api(sport_key=sport_key,
                                        odds_api_key=odds_api_key)

        #ODDS API PULL - URL FOR MONEYLINES AND SPREADS
        if odds_type == 'h2h,spreads':
                                      
                odds_url = f'https://api.the-odds-api.com/v4/sports/{sport_key}/odds?apiKey={odds_api_key}&regions={regions}&markets=h2h,spreads&oddsFormat=decimal'

                #ODDS API PULL - MAKE THE REQUEST
                response = requests.get(odds_url)

                #ODDS API PULL - RETURN THE RESULT
                if response.status_code == 200:
                        results = response.json()

                        #LOOP THROUGH EVENTS
                        for event in results:

                                #INITIATE DICTIONARY TO STORE DATA FOR THIS GAME
                                game_data = {'id': event['id'],
                                             'game_date': event['commence_time'],
                                             'home_team': event['home_team'],
                                             'away_team': event['away_team']
                                              }
                                
                                #LOOP THROUGH THE BOOKMAKERS
                                for bookmaker in event['bookmakers']:
                                        bookmaker_name = bookmaker['title']

                                        #TEMPORARY STORAGE FOR MARKET DATA
                                        moneyline_home = None
                                        moneyline_away = None
                                        home_spread = None
                                        home_spread_price = None
                                        away_spread = None
                                        away_spread_price = None
                                    
                                        #LOOP THROUGH THE MARKETS
                                        for market in bookmaker['markets']:

                                                #PROCESS MONEYLINES
                                                if market['key'] == 'h2h':
                                                
                                                        #LOOP THROUGH THE OUTCOMES
                                                        for outcome in market['outcomes']:

                                                                if outcome['name'] == event['home_team']:
                                                                        moneyline_home = outcome['price']
                                                                        
                                                                elif outcome['name'] == event['away_team']:
                                                                        moneyline_away = outcome['price']

                                                #PROCESS SPREADS
                                                elif market['key'] == 'spreads':

                                                        #LOOP THROUGH THE OUTCOMES
                                                        for outcome in market['outcomes']:

                                                                if outcome['name'] == event['home_team']:
                                                                        home_spread = outcome['point']
                                                                        home_spread_price = outcome['price']

                                                                elif outcome['name'] == event['away_team']:
                                                                        away_spread = outcome['point']
                                                                        away_spread_price = outcome['price']
                                                                        
                                        #APPEND THE DATA TO THE LIST
                                        odds_results_list.append({**game_data,
                                                                  'bookmaker': bookmaker_name,
                                                                  'home_ml_decimal_odds': moneyline_home,
                                                                  'away_ml_decimal_odds': moneyline_away,
                                                                  'home_spread': home_spread,
                                                                  'away_spread': away_spread,
                                                                  'home_spread_price': home_spread_price,
                                                                  'away_spread_price': away_spread_price
                                                                 })

                else:
                        #401 - RESPONSE FOR UNAUTHORIZED ACCESS (INVALID API KEY)
                        #403 - RESPONSE FOR FORBIDDEN (RATE LIMIT EXCEEDED OR PERMISSION ISSUE)
                        #429 - RESPONSE FOR TOO MANY REQUESTS (RATE LIMIT EXCEEDED)
                        #500 - INTERNAL SERVER ERROR
                        #503 - SERVICES UNAVAILABLE
                        #400 - BAD REQUEST
                        #404 - NOT FOUND
                        return response.status_code     
                  
        ######################################################################################################                                                        
                     
        #ODDS API PULL - URL FOR PLAYER PROPS
        elif odds_type in ('player_points', 
                           'player_rebounds',
                           'player_assists',
                           'player_threes',
                           'player_blocks',
                           'player_steals',
                           'player_blocks_steals',
                           'player_turnovers',
                           'player_points_rebounds_assists',
                           'player_points_rebounds',
                           'player_points_assists'
                           ):
                                        
                #EXTRACT IDS & APPEND TO DATA LIST                       
                for _, event in events_df.iterrows():
                        eventId = event['id']
                                     
                        odds_url = f'https://api.the-odds-api.com/v4/sports/{sport_key}/events/{eventId}/odds?apiKey={odds_api_key}&regions={regions}&markets={odds_type}&oddsFormat=decimal'                
                  
                        #ODDS API PULL - MAKE THE REQUEST
                        response = requests.get(odds_url)

                        #ODDS API PULL - RETURN THE RESULT
                        if response.status_code == 200:
                                result = response.json()

                                #EXTRACT EVENT-LEVEL INFO FROM THE RESULT
                                event_info = {'id': result['id'],
                                              'sport_key': result['sport_key'],
                                              'sport_title': result['sport_title'],
                                              'commence_time': result['commence_time'],
                                              'home_team': result['home_team'],
                                              'away_team': result['away_team'],
                                             }
                                
                                #LOOP THROUGH BOOKMAKERS
                                for bookmaker in result['bookmakers']:
                                        
                                        #LOOP THROUGH MARKETS                                        
                                        for market in bookmaker['markets']:

                                                #LOOP THROUGH PROP TYPES
                                                if market['key'] == odds_type:
                                                        
                                                        for outcome in market['outcomes']:
                                                                player_prop = {**event_info,
                                                                               'bookmaker': bookmaker['title'],
                                                                               'market': market['key'],
                                                                               'outcome_name': outcome['name'],
                                                                               'description': outcome['description'],
                                                                               'price': outcome['price'],
                                                                               odds_type: outcome.get('point', None)
                                                                              }
        
                                                                #APPEND THE DATA TO THE LIST
                                                                odds_results_list.append(player_prop)

                        else:
                                #401 - RESPONSE FOR UNAUTHORIZED ACCESS (INVALID API KEY)
                                #403 - RESPONSE FOR FORBIDDEN (RATE LIMIT EXCEEDED OR PERMISSION ISSUE)
                                #429 - RESPONSE FOR TOO MANY REQUESTS (RATE LIMIT EXCEEDED)
                                #500 - INTERNAL SERVER ERROR
                                #503 - SERVICES UNAVAILABLE
                                #400 - BAD REQUEST
                                #404 - NOT FOUND
                                return response.status_code
               
        #CONVERT TO DATAFRAME
        odds_df = pd.DataFrame(odds_results_list)
                     
        #SUMMARY OF RESULTS DICTIONARY
        results_dict = {'odds_df': odds_df,
                        'events_df': events_df,
                        'odds_results_list': odds_results_list
                       }
                     
        return results_dict

######################################################################################################

#FUNCTION TO GET EVENTS TO PASS INTO THE ODDS API FUNCTION
def get_events_odds_api(sport_key: str,
                        odds_api_key: str):

        #DEFINE THE URL
        events_url = f'https://api.the-odds-api.com/v4/sports/{sport_key}/events?apiKey={odds_api_key}'

        #MAKE THE REQUEST
        response = requests.get(events_url)

        #RETURN THE RESULT
        if response.status_code == 200:
                results = response.json()
                df_columns = ['id', 'sport_key', 'sport_title', 'commence_time', 'home_team', 'away_team']

                #CONVERT TO DATAFRAME
                events_df = pd.DataFrame(results, columns=df_columns)
                events_df['commence_time'] = pd.to_datetime(events_df['commence_time'])

                return events_df
                
        else:
                #401 - RESPONSE FOR UNAUTHORIZED ACCESS (INVALID API KEY)
                #403 - RESPONSE FOR FORBIDDEN (RATE LIMIT EXCEEDED OR PERMISSION ISSUE)
                #429 - RESPONSE FOR TOO MANY REQUESTS (RATE LIMIT EXCEEDED)
                #500 - INTERNAL SERVER ERROR
                #503 - SERVICES UNAVAILABLE
                #400 - BAD REQUEST
                #404 - NOT FOUND
                return response.status_code

######################################################################################################
# DATABASE FUNCTIONS
######################################################################################################

#DATABASE FUNCTION - INITIALIZE THE ENGINE AND STORE IN CACHE RESOURCE
@st.cache_resource
def get_engine(db_url: str):
        return create_engine(db_url)

######################################################################################################

#DATABASE FUNCTION - APPEND ROWS TO TABLE
def append_db_table_rows(new_df: pd.DataFrame,
                         table_name: str,
                         engine: Engine,
                         key_column_name: str):
                                 
        try:
                #CHECK IF TABLE EXISTS
                inspector = inspect(engine)
                if inspector.has_table(table_name):
                        #TABLE EXISTS - FETCH EXISTING DATA
                        db_df = pd.read_sql_table(table_name, con=engine)

                        #CHECK IF THE ID COLUMN EXISTS/IS CORRECT
                        pk_columns = inspector.get_pk_constraint(table_name)['constrained_columns']

                        if not pk_columns or key_column_name not in pk_columns:
                                #SET THE ID COLuMN IF NO KEY COLUMN
                                set_id_column_table(table_name=table_name,
                                                    key_column_name=key_column_name,
                                                    engine=engine)
                  
                        #FIND NEW ROWS IN API DATAFRAME NOT IN DB DATAFRAME
                        new_rows_df = new_df[~new_df[key_column_name].isin(db_df[key_column_name])]

                        #APPEND NEW ROWS TO THE TABLE
                        if not new_rows_df.empty:
                                new_rows_df.to_sql(table_name, con=engine, if_exists='append', index=False)
                                return True, len(new_rows_df), new_rows_df
                        else:
                                return True, 0, pd.DataFrame()
                  
                else:
                        #TABLE DOES NOT EXIST - CREATE NEW TABLE
                        new_df.to_sql(table_name, con=engine, if_exists='fail', index=False)

                        #SET THE ID COLUMN
                        set_id_column_table(table_name=table_name,
                                            key_column_name=key_column_name,
                                            engine=engine)
                        
                        return True, len(new_df), new_df
                  
        except Exception as e:
                return False, 0, pd.DataFrame()

######################################################################################################

#CONNECT TO DATABASE, EXECUTE QUERY, AND CLOSE CONNECTION
def execute_query(query: str, 
                  engine: Engine,
                  params: dict = None):

        try:
                with engine.begin() as connection:
                        #EXECUTE THE QUERY
                        result = connection.execute(text(query), params or {})

                        #FETCH ALL ROWS
                        if result.returns_rows:
                                return result.fetchall()

        except Exception as e:
                st.error(f'Error Executing Query - execute_query: {e}')
                return None

######################################################################################################

#DATABASE FUNCTION - PULL DATA FROM TABLE (ST.CACHE_DATA UNAVAILABLE)
def get_db_table(table_names: list,
                 engine: Engine,
                 show_error=True):
                   
        #INITIALIZE EMPTY DICTIONARY TO STORE THE TABLES
        tables_data = {}
        error_tables_list = []
                   
        for table_name in table_names:
                #SET THE QUERY
                query = f'SELECT * FROM {table_name}'
                                 
                try:
                        with engine.connect() as connection:
                                result = connection.execute(text(query))
                                if result.returns_rows:
                                        data = result.fetchall()
                                        columns = result.keys()
                                        df = pd.DataFrame(data, columns=columns)
                                        tables_data[table_name] = df
                                  
                except Exception as e:
                        error_tables_list.append(table_name)
                        tables_data[table_name] = pd.DataFrame()

        if error_tables_list:
                if show_error:
                        with st.expander('Error Log'):
                                for error in error_tables_list:
                                        st.info(f'Error Executing "get_db_table" for {error}')
                
                        st.stop()

                else:
                        pass

        return tables_data

######################################################################################################

#DATABASE FUNCTION - PULL NULL RESULTS FROM COLUMN IN SELECTED TABLE
def get_db_null_table(engine: Engine,
                      table_name: str,
                      column_name: str):
                              
        query = f'SELECT * FROM {table_name} WHERE "{column_name}" IS NULL'  

        with engine.connect() as connection:
                result = connection.execute(text(query))
                if result.returns_rows:
                        data = result.fetchall()
                        columns = result.keys()
                        return pd.DataFrame(data, columns=columns)

                else:
                        return pd.DataFrame()

######################################################################################################

#DATABASE FUNCTION - DELETE ROW BY ID
def delete_db_rows(engine: Engine,
                   table_name: str,
                   row_id: int):

        query = f'DELETE FROM {table_name} WHERE "ID" = {row_id}'

        with engine.begin() as connection:
                connection.execute(text(query))

######################################################################################################

#FUNCTION TO GET LAST ID IN THE DATABASE
def get_max_id(table_name: str,
               id_column: str,
               engine: Engine):
                 
        query = f'SELECT MAX("{id_column}") FROM {table_name}'

        with engine.connect() as connection:
                result = connection.execute(text(query))
                data = result.fetchone()

        return data[0] if data[0] is not None else 0

######################################################################################################

#REPLACE DATABASE TABLE
def replace_db_table(new_df: pd.DataFrame,
                     table_name: str,
                     engine: Engine,
                     key_column_name: str):

        try:
                #REPLACE WITH NEW DATAFRAME
                new_df.to_sql(name=table_name, con=engine, if_exists='replace', index=False)

                #SET ID COLUMN QUERY
                set_id_column_table(table_name=table_name,
                                    key_column_name=key_column_name,
                                    engine=engine)

                return True
                
        except Exception as e:
                st.error(f'Error Executing Query - replace_db_table: {e}')
                return False

######################################################################################################

#REPLACE MULTIPLE EXISTING DATABASE TABLES
def replace_multiple_db_tables(table_dict: dict,
                               engine: Engine):

        results = {}

        for table_name, table_info in table_dict.items():
                try:
                        #EXTRACT DATAFRAME AND KEY COLUMN NAME
                        new_df = table_info['dataframe']
                        key_column_name = table_info['key_column']

                        #REPLACE THE DATABASE TABLE
                        replace_db_table(new_df=new_df, 
                                         table_name=table_name, 
                                         key_column_name=key_column_name,
                                         engine=engine)

                        results[table_name] = True
                        
                except Exception as e:
                        st.error(f'Error Replacing Table {table_name} - replace_multiple_db_tables: {e}')
                        results[table_name] = False
                        
        return results

######################################################################################################

#SELECT TABLE FROM DATABASE
def select_table(table_name: str,
                 engine: Engine):
        #QUERY
        query = text(f'SELECT * FROM {table_name}')
                
        #PULL TABLE
        with engine.connect() as connection:
                result = connection.execute(query)
                rows = result.fetchall()
                column_names = result.keys()

        df = pd.DataFrame(rows, columns=column_names)

        return df

######################################################################################################

#DATABASE FUNCTION - SET ID COLUMN
def set_id_column_table(table_name: str,
                        key_column_name: str,
                        engine: Engine):

        try:
                #CHECK IF TABLE AND COLUMN EXIST
                table_column_query = text(f"""SELECT column_name
                                              FROM information_schema.columns
                                              WHERE table_name = '{table_name}' AND column_name = '{key_column_name}'
                                           """)

                with engine.connect() as connection:
                        result = connection.execute(table_column_query).fetchone()

                if not result:
                        return False
                        
                #QUERY
                alter_query = text(f'''
                                    ALTER TABLE {table_name}
                                    ADD CONSTRAINT {table_name}_pk PRIMARY KEY ("{key_column_name}");
                                    ''')

                #ESTABLISH AND CLOSE CONNECTION
                with engine.begin() as connection:
                        connection.execute(alter_query)

                return True

        except Exception as e:
                st.warning(f'Error Executing Query - set_id_column_table: {e}')
                return False

######################################################################################################

#FUNCTION TO UPLOAD DATABASE FUNCTIONALITY TO UPLOAD TABLES TO DATABASE
def upload_csv_to_db(uploaded_file, table_name):
        if uploaded_file is not None:
                df = pd.read_csv(uploaded_file)

                df.to_sql(table_name, con=engine, if_exists='replace', index=False)

                st.success(f'{table_name} Uploaded to DB')

        else:
                st.warning('Upload CSV')

######################################################################################################

# FUNCTION TO FETCH ROWS WITH NONE VALUES & ADD W/L FOR MONEYLINES & SPREADS
def update_bets_results(engine: Engine, 
                        player_api_df: pd.DataFrame = None,
                        team_api_df: pd.DataFrame = None,
                        progress_col = None,
                        today = None,
                        league_selection = None,
                        ):
                          
        ######################################################################################################
        # DEFINE QUERY FOR RESULT
        ######################################################################################################
        query = f'SELECT * FROM model_tracker WHERE "Bet_Return" IS NULL'
                          
        with engine.begin() as connection:
                result = connection.execute(text(query))
                data = result.fetchall()
                columns = result.keys()
                db_df = pd.DataFrame(data, columns=columns)
          
                #CONVERT THE GAME_DATE COLUMN TO DATE
                if player_api_df is not None:
                        player_api_df['Game_Date'] = pd.to_datetime(player_api_df['Game_Date']).dt.date
          
                if db_df.empty:
                        with progress_col[0]:
                                st.success('No New Bets')
                                return
          
                else:
                        # DETERMINE IF BET WAS WON OR LOST
                        for idx, row in db_df.iterrows():
                                
                                ######################################################################################################
                                # LOCATE THE SPECIFIC PROP TO SEARCH A MATCH
                                ######################################################################################################
                          
                                prop_category = row['Prop_Category']
                                player_team = row['Player_Team']
                                prop_type = row['Prop_Type']
                                prop = float(row['Prop'])
                                over_under = row['Over_Under']
                                bet_date = row['Bet_Date']

                                #CONVERT BET DATE TO DATE
                                bet_date = datetime.strptime(bet_date, '%Y-%m-%d').date()
                                
                                #OBTAIN WINNING BETS - TRY/EXCEPT STATEMENT TO HANDLE INDEX ERRORS
                                try:
                                        
                                        ######################################################################################################
                                        # FIND CORRESPONDING ROW IN API DATAFRAME WITH THE PROP TYPE
                                        ######################################################################################################
                                  
                                        # PLAYER PROP CATEGORY
                                        if prop_category == 'Player Prop' and player_api_df is not None:
                                              
                                                # MATCH DATAFRAME
                                                match = player_api_df[(player_api_df['Player'] == player_team) &
                                                               (player_api_df['Game_Date'] == bet_date)]       
        
                                                # PROP TYPE - STL_BLK
                                                if prop_type == 'STL_BLK':
                                                        actual_value = float(match.iloc[0]['STL']) + float(match.iloc[0]['BLK'])
        
                                                # PROP TYPE - PTS_AST_TRB
                                                elif prop_type == 'PTS_AST_TRB':
                                                        actual_value = (float(match.iloc[0]['PTS']) +
                                                                        float(match.iloc[0]['AST']) +
                                                                        float(match.iloc[0]['TRB']))
        
                                                # PROP TYPE - PTS_AST
                                                elif prop_type == 'PTS_AST':
                                                        actual_value = (float(match.iloc[0]['PTS']) +
                                                                        float(match.iloc[0]['AST']))
                                                  
                                                # PROP TYPE - AST_TRB
                                                elif prop_type == 'AST_TRB':
                                                        actual_value = (float(match.iloc[0]['AST']) +
                                                                        float(match.iloc[0]['TRB']))
                                                  
                                                # PROP TYPE - PTS_TRB
                                                elif prop_type == 'PTS_TRB':
                                                        actual_value = (float(match.iloc[0]['PTS']) +
                                                                        float(match.iloc[0]['TRB']))
                                          
                                                # PROP TYPE - PTS
                                                elif prop_type in ('PTS', 'TRB', 'AST', 'STL', 'BLK', 'TOV', '3PM'):
                                                        actual_value = float(match.iloc[0][prop_type])
        
                                                # CALCULATE IF W/L BET
                                                if (over_under == 'Over' and actual_value > prop) or (over_under == 'Under' and actual_value < prop):
                                                        db_df.at[idx, 'Result'] = 'WON'
                                                else:
                                                        db_df.at[idx, 'Result'] = 'LOST'
        
                                        # MONEYLINE OR SPREAD CATEGORY
                                        elif prop_category in ('Moneyline', 'Spread') and team_api_df is not None:                                          
                                                # MATCH DATAFRAME - TEAM NAME IN TEAM_NAME OR OPP_TEAM_NAME
                                                match = team_api_df[((team_api_df['Team_Name'] == player_team) | (team_api_df['Opp_Team_Name'] == player_team)) &
                                                               (team_api_df['Game_Date'] == bet_date)]
                                          
                                                # PROP TYPE - MONEYLINE
                                                if prop_type == 'Moneyline':
                                                        actual_value = float(match.iloc[0]['PTS']) - float(match.iloc[0]['Opp_PTS'])
        
                                                        if (match.iloc[0]['Team_Name'] == player_team and actual_value > 0) or (
                                                                match.iloc[0]['Opp_Team_Name'] == player_team and actual_value < 0):
                                                                db_df.at[idx, 'Result'] = 'WON'
                                                        else:
                                                                db_df.at[idx, 'Result'] = 'LOST'
        
                                                # PROP TYPE - SPREAD
                                                elif prop_type == 'Spread':
                                                        if match.iloc[0]['Team_Name'] == player_team:
                                                                if over_under == 'Favorite':
                                                                        actual_value = float(match.iloc[0]['PTS']) - float(match.iloc[0]['Opp_PTS'])
                                                                elif over_under == 'Underdog':
                                                                        actual_value = float(match.iloc[0]['Opp_PTS']) - float(match.iloc[0]['PTS'])
        
                                                        elif match.iloc[0]['Opp_Team_Name'] == player_team:
                                                                if over_under == 'Favorite':
                                                                        actual_value = float(match.iloc[0]['Opp_PTS']) - float(match.iloc[0]['PTS'])
                                                                elif over_under == 'Underdog':
                                                                        actual_value = float(match.iloc[0]['PTS']) - float(match.iloc[0]['Opp_PTS'])
        
                                                        # CALCULATE IF W/L BET
                                                        if (over_under == 'Favorite' and actual_value > prop) or (
                                                                over_under == 'Underdog' and actual_value < prop):
                                                                db_df.at[idx, 'Result'] = 'WON'
                                                        else:
                                                                db_df.at[idx, 'Result'] = 'LOST'
        
                                                # NO MATCH FOUND
                                                if match.empty:
                                                        st.warning('Match Not Found - Check Date')
        
                                        # CALCULATE RETURN BASED ON WAGER AND ODDS
                                        wager = float(row['Bet_Wager'])
                                        odds = float(row['Odds'])
                                        odds_type = row['Odds_Type']
        
                                        ######################################################################################################
                                        # AMERICAN VS DECIMAL ODDS - CALCULATION
                                        ######################################################################################################
        
                                        # AMERICAN ODDS
                                        if odds_type == 'American':
                                                if odds > 0:
                                                        bet_return = wager * (odds / 100) if db_df.at[idx, 'Result'] == 'WON' else 0
                                                else:
                                                        bet_return = wager / (abs(odds) / 100) if db_df.at[idx, 'Result'] == 'WON' else 0
        
                                        # DECIMAL ODDS
                                        elif odds_type == 'Decimal':
                                                bet_return = wager * odds if db_df.at[idx, 'Result'] == 'WON' else 0
        
                                        # SETTING THE BET RETURN
                                        db_df.at[idx, 'Bet_Return'] = bet_return
                                        
                                except (TypeError, IndexError) as e:
                                        if isinstance(e, TypeError):
                                                #PASS IF TODAY HAS NOT BEEN UPDATED YET
                                                if str(bet_date) == str(today):
                                                        continue

                                                else:
                                                
                                                        row["Bet_Return"] = None
                                                        row["Result"] = None
        
                                                        #PROVIDE RESULT FOR ERROR
                                                        with progress_col[0]:
                                                                if prop_category == 'Player Prop':
                                                                        st.warning(f'Error Updating (Type) - {bet_date} - {player_team} {over_under} {prop} {prop_type}')
        
                                                                elif prop_category == 'Moneyline':
                                                                        st.warning(f'Error Updating (Type) - {bet_date} - {player_team} {prop_type}')
        
                                                                elif prop_category == 'Spread':
                                                                        st.warning(f'Error Updating (Type) - {bet_date} - {player_team} {prop} {prop_type}')

                                        elif isinstance(e, IndexError):

                                                #PASS IF TODAY HAS NOT BEEN UPDATED YET
                                                if str(bet_date) == str(today):
                                                        continue

                                                else:
                                          
                                                        row["Bet_Return"] = None
                                                        row["Result"] = None
        
                                                        #PROVIDE RESULT FOR ERROR
                                                        with progress_col[0]:
                                                                if prop_category == 'Player Prop':
                                                                        st.warning(f'Error Updating (Index) - {bet_date} - {player_team} {over_under} {prop} {prop_type}')
        
                                                                elif prop_category == 'Moneyline':
                                                                        st.warning(f'Error Updating (Index) - {bet_date} - {player_team} {prop_type}')
        
                                                                elif prop_category == 'Spread':
                                                                        st.warning(f'Error Updating (Index) - {bet_date} - {player_team} {prop} {prop_type}')
                        
                        ######################################################################################################
                        # UPDATE MODIFIED ROWS IN THE DATABASE
                        ######################################################################################################
                        for idx, row in db_df.iterrows():

                                try:
                                        update_query = text(f"""
                                                            UPDATE model_tracker 
                                                            SET "Bet_Return" = {float(row["Bet_Return"])}, "Result" = '{str(row["Result"])}'
                                                            WHERE "ID" = {int(row["ID"])}
                                                            """)  
                                  
                                        connection.execute(update_query)

                                except (TypeError, ValueError) as e:
                                        continue

                        #DISPLAY RESULTS
                        with progress_col[0]:
                                st.success('Bets Updated')

######################################################################################################
######################################################################################################
# VISUALIZATION & BACKTEST FUNCTIONS
######################################################################################################
######################################################################################################

@st.cache_data
def line_chart_visualization(df: pd.DataFrame,
                             date_column: str,
                             value_column: str,
                             chart_title: str,
                             x_column_name: str,
                             y_column_name: str):

        #CONVERT DATE COLUMN FORMAT TO DATETIME
        df[date_column] = pd.to_datetime(df[date_column])

        #CREATE LINE CHART
        fig = px.line(
                df,
                x=date_column,
                y=value_column,
                title=chart_title,
                labels={date_column: x_column_name,
                        value_column: y_column_name})

        return fig

######################################################################################################

#BAR CHART VISUALIZATION
@st.cache_data
def bar_chart_visualization(df: pd.DataFrame,
                            x_column: str,
                            y_column: str,
                            chart_title: str,
                            x_column_name: str,
                            y_column_name: str):
                              
        #BAR CHART FIGURE
        fig = px.bar(df, 
                     x=x_column, 
                     y=y_column, 
                     title=chart_title, 
                     labels={x_column: x_column_name,
                             y_column: y_column_name})

        return fig
                    
######################################################################################################

#PIE CHART VISUALIZATION - BINARY COUNT
@st.cache_data
def pie_chart_visualization(df: pd.DataFrame,
                            win_column: str,
                            loss_column: str,
                            chart_title: str):

        #TOTAL WIN AND LOSS COUNTS
        total_win_count = df[win_column].sum()
        total_loss_count = df[loss_column].sum()

        #CREATE DATAFRAME FOR THE PIE CHART
        data = {'Outcome': ['Win', 'Loss'],
                'Count': [total_win_count, total_loss_count]
               }

        pie_chart_df = pd.DataFrame(data)

        #PIE CHART FIGURE
        fig = px.pie(pie_chart_df,
                     values='Count',
                     names='Outcome',
                     title=chart_title)

        return fig

######################################################################################################

#FUNCTION TO CALCULATE CUMULATIVE PROFIT & LOSS AND RETURN FIGURE
def calculate_cumulative_profit_loss(filtered_model_tracker: pd.DataFrame,
                                     new_cumulative_return = True,
                                     ):

        #RESET INDEX FOR CUMULATIVE SUM OF TOTAL RETURNS
        profit_loss_data = filtered_model_tracker.reset_index()
        profit_loss_data['Bet_Index'] = profit_loss_data.index + 1
        
        #CALCULATE CUMULATIVE RETURNS FOR ORIGINAL AND NEW PROFIT/LOSS
        profit_loss_data['Original_Cumulative_Return'] = profit_loss_data['Original_Profit_Loss'].cumsum()

        if new_cumulative_return == False:
                pass

        else:        
                profit_loss_data['New_Cumulative_Return'] = profit_loss_data['New_Profit_Loss'].cumsum()

        #DOWNSAMPLED DATA - DISPLAYING NTH DATAPOINT IN THE GRAPH AND FIRST AND LAST DATA POINTS
        downsampled_profit_loss_data = profit_loss_data.iloc[::5]
        downsampled_profit_loss_data = pd.concat([profit_loss_data.head(1), 
                                                  downsampled_profit_loss_data,
                                                  profit_loss_data.tail(1)]).drop_duplicates()

        if new_cumulative_return == False:
                #PROFIT LOSS CUMULATIVE RETURN GRAPHING
                cumulative_profit_loss_data = downsampled_profit_loss_data.melt(id_vars=['Bet_Index'],
                                                                                value_vars=['Original_Cumulative_Return'],
                                                                                var_name='Return_Type',
                                                                                value_name='Cumulative_Return')

        else:
                #PROFIT LOSS CUMULATIVE RETURN GRAPHING
                cumulative_profit_loss_data = downsampled_profit_loss_data.melt(id_vars=['Bet_Index'],
                                                                                value_vars=['Original_Cumulative_Return', 'New_Cumulative_Return'],
                                                                                var_name='Return_Type',
                                                                                value_name='Cumulative_Return')
                                             
        #DEFINE THE FIGURE GRAPH
        cumulative_profit_loss_fig = px.line(cumulative_profit_loss_data,
                                             x='Bet_Index',
                                             y='Cumulative_Return',
                                             color='Return_Type',
                                             title='Profit & Loss Cumulative Comparison',
                                             labels={'Bet_Index': 'Bet Index', 'Cumulative_Return': 'Cumulative Return'},
                                             markers=True)

        #ADD HORIZONTAL LINE AT X = 0 FOR BREAK-EVEN
        cumulative_profit_loss_fig.add_trace(go.Scatter(x=cumulative_profit_loss_data['Bet_Index'],
                                                        y=[0] * len(cumulative_profit_loss_data),
                                                        mode='lines',
                                                        name='Break-Even',
                                                        line=dict(dash='dash', color='red')))
        
        #UPDATE THE FIGURE LAYOUT
        cumulative_profit_loss_fig.update_layout(legend_title_text='EV Calculation',
                                                 xaxis_title='Bet Number',
                                                 yaxis_title='Cumulative Return')

        return cumulative_profit_loss_fig

######################################################################################################
######################################################################################################
# BUTTON FUNCTIONS
######################################################################################################
######################################################################################################

#CALCULATE EV IN BACKTEST MODEL
def calculate_backtest_model_tracker_button():
        st.session_state.calculate_backtest_model_tracker = True

######################################################################################################

#RESET PLAYERS PAGE NUMBER
def reset_players_page_number():
        st.session_state.players_page_number = 1

######################################################################################################

#RESET TEAMS PAGE NUMBER
def reset_teams_page_number():
        st.session_state.teams_page_number = 1    

######################################################################################################

#BUTTON FUNCTION - PULL TEAMS DATA FROM API
def teams_api_pull_button():
        st.session_state.teams_api_pull_button_count += 1
        st.session_state.teams_db_pull_button_count = 0

######################################################################################################

#BUTTON FUNCTION - PULL PLAYERS DATA FROM API
def players_api_pull_button():
        st.session_state.players_api_pull_button_count += 1
        st.session_state.players_db_pull_button_count = 0

######################################################################################################

#BUTTON FUNCTION - APPEND DATA FROM API TO DATABASE
def append_db_tables_button():
        st.session_state.append_db_tables_button_count += 1

######################################################################################################

#BUTTON FUNCTION - PULL TEAMS DATA FROM DATABASE
def teams_db_pull_button():
        st.session_state.teams_db_pull_button_count += 1
        st.session_state.teams_api_pull_button_count = 0

######################################################################################################

#BUTTON FUNCTION - PULL TEAMS DATA FROM DATABASE
def players_db_pull_button():
        st.session_state.players_db_pull_button_count += 1
        st.session_state.players_api_pull_button_count = 0

######################################################################################################

#BUTTON FUNCTION - UPDATE TEAMS DATABASE BETS WITH API DATA (W/L)
def teams_update_api_db_bets_button():
        st.session_state.teams_update_api_db_bets_button_count += 1

######################################################################################################

#BUTTON FUNCTION - UPDATE PLAYERS DATABASE BETS WITH API DATA (W/L)
def players_update_api_db_bets_button():
        st.session_state.players_update_api_db_bets_button_count += 1

######################################################################################################

#BUTTON FUNCTION - ADD OVER BET TO DATABASE BETTING TRACKER
def append_db_over_bets_button():
        st.session_state.append_db_over_bets_button_count += 1
        st.session_state.append_db_under_bets_button_count = 0

######################################################################################################

#BUTTON FUNCTION - ADD UNDER BET TO DATABASE BETTING TRACKER
def append_db_under_bets_button():
        st.session_state.append_db_under_bets_button_count += 1
        st.session_state.append_db_over_bets_button_count = 0

######################################################################################################

#BUTTON FUNCTION - ADD AWAY MONEYLINE BET TO DATABASE BETTING TRACKER
def append_db_away_ml_bets_button():
        st.session_state.append_db_away_ml_bets_button_count += 1
        st.session_state.append_db_ud_cov_bets_button_count = 0
        st.session_state.append_db_home_ml_bets_button_count = 0
        st.session_state.append_db_fav_cov_bets_button_count = 0

######################################################################################################

#BUTTON FUNCTION - ADD HOME MONEYLINE BET TO DATABASE BETTING TRACKER
def append_db_home_ml_bets_button():
        st.session_state.append_db_home_ml_bets_button_count += 1
        st.session_state.append_db_ud_cov_bets_button_count = 0
        st.session_state.append_db_away_ml_bets_button_count = 0
        st.session_state.append_db_fav_cov_bets_button_count = 0

######################################################################################################

#BUTTON FUNCTION - ADD FAVORITE COVER BET TO DATABASE BETTING TRACKER
def append_db_fav_cov_bets_button():
        st.session_state.append_db_fav_cov_bets_button_count += 1
        st.session_state.append_db_ud_cov_bets_button_count = 0
        st.session_state.append_db_away_ml_bets_button_count = 0
        st.session_state.append_db_home_ml_bets_button_count = 0
        
######################################################################################################

#BUTTON FUNCTION - ADD UNDERDOG COVER BET TO DATABASE BETTING TRACKER
def append_db_ud_cov_bets_button():
        st.session_state.append_db_ud_cov_bets_button_count += 1
        st.session_state.append_db_away_ml_bets_button_count = 0
        st.session_state.append_db_home_ml_bets_button_count = 0
        st.session_state.append_db_fav_cov_bets_button_count = 0

######################################################################################################

#BUTTON FUNCTION - PULL ODDS API
def odds_api_pull_button():
        st.session_state.odds_api_pull_button_count +=1

######################################################################################################

#BUTTON FUNCTION - UPDATE RUN TEST
def run_test_button():
        st.session_state.run_test_button += 1

######################################################################################################
######################################################################################################
# BASIC CALCULATION FUNCTIONS
######################################################################################################
######################################################################################################

#APPLY EXPONENTIAL DECAY OF STATISTICS BEYOND A THRESHOLD - POSITIVE 
def apply_decay(is_positive_stat: bool,
                stat_min_simulations: np.array,
                minutes_simulations: np.array,
                mp_optimal: float,
                alpha: float):

        #POSITIVE STATS - DECAY
        if is_positive_stat:
                updated_stat_min = stat_min_simulations * np.exp(-alpha * (minutes_simulations - mp_optimal))

        #NEGATIVE STATS - GROWTH
        else:
                updated_stat_min = stat_min_simulations * np.exp(alpha * (minutes_simulations - mp_optimal))

        #NO GROWTH OR DECAY BELOW OPTIMAL MINUTES
        updated_stat_min[minutes_simulations <= mp_optimal] = stat_min_simulations[minutes_simulations <= mp_optimal]

        return updated_stat_min

######################################################################################################

#LEAGUE AVERAGE - OFFENSIVE POSSESSIONS - AWAY
def calc_possessions(df: pd.DataFrame, 
                     adj_ob_tips: float, 
                     adj_ft_poss: float):
        df['Possessions'] = adj_ob_tips * (df['FGA'] + df['TOV'] + adj_ft_poss * df['FTA'] - df['ORB'])
        return df

######################################################################################################

#LEAGUE AVERAGE - CALCULATE MEDIAN STATISTICS
def calc_median_stats(df: pd.DataFrame, 
                      df_name: str, 
                      drop_cols: list):       
                        
        df_adj = df.drop(columns=drop_cols).median()
        df_adj_dict = df_adj.to_dict()
        df_adj_dict['Team_Name'] = df_name
        new_df = pd.DataFrame([df_adj_dict])
        return new_df

######################################################################################################

#FUNCTION CALCULATE NEW EV RESULTS COLUMN
def calculate_new_ev_result(row):
        #CASE 1: EV OR KELLY CRITERION SUGGESTS LOST AND RESULT IS LOST OR WIN AND RESULT IS WIN
        if (((row['New_Expected_Value'] < 0 or row['New_Kelly_Criterion'] < 0) and row['Result'] == 'LOST') or \
           ((row['New_Expected_Value'] > 0 and row['New_Kelly_Criterion'] > 0) and row['Result'] == 'WON')):
                return 'WON'

        #CASE 2: EV OR KELLY CRITERION SUGGESTS LOST AND RESULT IS WIN OR WIN AND RESULT IS LOST
        elif (((row['New_Expected_Value'] < 0 or row['New_Kelly_Criterion'] < 0) and row['Result'] == 'WON') or \
             ((row['New_Expected_Value'] > 0 and row['New_Kelly_Criterion'] > 0) and row['Result'] == 'LOST')):
                return 'LOST'

######################################################################################################

#CALCULATING GAME DENSITY FACTOR
def calculate_game_density_factor(df: pd.DataFrame):
        game_density_factors = []

        #ITERATE OVER ROW AND CALCULATE THE GAME DENSITY FACTOR
        for index, row in df.iterrows():
                current_date = row['Game_Date']

                #GET THE DATES OF GAMES WITHIN 7 DAYS FROM CURRENT DATE
                games_in_past_week = df[(df['Game_Date'] <= current_date) & (df['Game_Date'] > current_date - timedelta(days=7))]

                #CALCULATE THE GAME DENSITY FACTOR
                game_density_factor = len(games_in_past_week) / 7
                game_density_factors.append(game_density_factor)

        #ADD GAME DENSITY FACTOR COLUMN TO DATAFRAME
        df['Game_Density_Factor'] = game_density_factors

        return df

######################################################################################################

#FUNCTION TO CALCULATE HOME OFF / HOME DEF / AWAY OFF / AWAY DEF
def calculate_off_def(gamelog_df: pd.DataFrame,
                      merge_df: pd.DataFrame,
                      bb_calc_cols: list):

        calculated_df = gamelog_df.groupby('Team_Name')[bb_calc_cols].median().reset_index()
        calculated_df['Team_Name'] = calculated_df['Team_Name'].astype(str)
        calculated_df = pd.merge(merge_df, calculated_df, how='left', left_on='Team_Name', right_on='Team_Name')
                             
        return calculated_df

######################################################################################################

#STANDARD DEVIATION OF GAMELOGS
def calculate_std_deviation(team_df: pd.DataFrame, 
                            stat_column: str):
                              
        std_dev = team_df[stat_column].std(ddof=0)
        return std_dev

######################################################################################################

#STANDARD DEVIATION FOR MuLTIPLE STATS
def calculate_all_std_deviations(team_df: pd.DataFrame, 
                                 prefix: str, 
                                 exclude_cols=None):
                                   
        std_devs = {}

        if exclude_cols is None:
                exclude_cols = set()

        if isinstance(exclude_cols, list):
                exclude_cols = set(exclude_cols)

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

#EXTRACT STRING BEFORE DELIMITER IN DATAFRAME
def extract_delimiter_dataframe(df: pd.DataFrame, 
                                column_name: str, 
                                delimiter: str):
                                  
        return df[column_name].str.split(delimiter).str[0]

######################################################################################################

#FOUL OUT PERCENTAGE CALCULATION
def foul_out_per(df: pd.DataFrame, 
                 column_name: str):
                   
        filtered_df = df[df[column_name] > 6]
        count_above_six = len(filtered_df)
        total_rows = len(df)
        percentage_above_six = count_above_six / total_rows * 100
        return percentage_above_six

######################################################################################################

#OBTAIN KEY BY VALUE
def get_key_by_value(d: dict, 
                     value: str):
                       
        for key, val in d.items():
                if val == value:
                        return key
        return None

######################################################################################################

#DEFINE GENERALIZED POSITIONS
def general_position(pos: list):
        if pos in ['SG', 'G', 'PG', 'GF']:
                return 'G'
        if pos in ['SF', 'PF', 'F']:
                return 'F'
        if pos in ['FC', 'C']:
                return 'C'

######################################################################################################

#FUNCTION TO DETERMINE NBA SEASON YEAR
def get_nba_season_year(current_date,
                        current_year):
        
        #NBA SEASON RUNS FROM OCTOBER TO MAY
        if current_date.month >= 10: #OCTOBER TO DECEMBER (NBA SEASON START)
                return current_year + 1

        elif current_date.month <= 5: #JANUARY TO MAY (ONGOING NBA SEASON)
                return current_year

        else:
                return current_year #NOT IN NBA SEASON

######################################################################################################

#FUNCTION TO DETERMINE NCAAB SEASON YEAR
def get_ncaab_season_year(current_date,
                          current_year):

        #NCAAB SEASON RUNS FROM NOVEMBER TO APRIL
        if current_date.month >= 11: #NOVEMBER TO DECEMBER (NCAAB SEASON START)
                return current_year + 1

        elif current_date.month <= 4: #JANUARY TO APRIL (ONGOING NCAAB SEASON)
                return current_year

        else:
                return current_year #NOT IN NCAAB SEASON

######################################################################################################

#LEAGUE AVERAGE STATS FUNCTION
def league_avg_stats_calc(df: pd.DataFrame):
        avg_stats = {
                     'avg_fg': df['FG'].median(), 
                     'avg_fga': df['FGA'].median(), 
                     'avg_fg_per': df['FG%'].median(), 
                     'avg_three_pt': df['3PM'].median(), 
                     'avg_three_pta': df['3PA'].median(), 
                     'avg_three_pt_per': df['3P%'].median(), 
                     'avg_ft': df['FT'].median(), 
                     'avg_fta': df['FTA'].median(), 
                     'avg_ft_per': df['FT%'].median(), 
                     'avg_orb': df['ORB'].median(), 
                     'avg_drb': df['DRB'].median(), 
                     'avg_trb': df['TRB'].median(), 
                     'avg_ast': df['AST'].median(), 
                     'avg_stl': df['STL'].median(), 
                     'avg_blk': df['BLK'].median(), 
                     'avg_tov': df['TOV'].median(), 
                     'avg_foul': df['PF'].median(), 
                     'avg_pts': df['PTS'].median(), 
                     'avg_poss': df['Possessions'].median() 
                     } 
        
        return avg_stats

######################################################################################################

#HELPER FUNCTION TO MAP LEAGUE AVERAGE STATS TO DICTIONARY
def map_league_avg_stats(results: list):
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

#MINUTES PLAYED CALCULATION
def minutes_played(time_str: str):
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

#OBTAIN STATISTICS FROM DATAFRAME
def obtain_team_stats(df: pd.DataFrame, 
                      obtain_team_stats_list: list, 
                      team_name_column: str, 
                      team_name: str):
        stats = {}

        #GET THE ROW CORRESPONDING TO THE TEAM NAME
        team_row = df[df[team_name_column] == team_name]
  
        #ITERATE OVER THE REQUIRED TEAM STATS REQUIRED STATS
        for stat in obtain_team_stats_list:
                if stat in df.columns:
                        stats[stat] = team_row.iloc[0][stat]
        
        return stats  

######################################################################################################

#PER POSSESSION TEAM STATS (PACE ADJUSTED STATS) FUNCTION
def per_possession_stats(df: pd.DataFrame):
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
                        df.loc[:, new_col] = df[numerator_cols] / df[denominator_cols]
                except KeyError:
                        #SKIP CALCULATION IF REQUIRED COLUMNS ARE MISSING
                        pass
                except ZeroDivisionError:
                        #SET TO 0 OR HANDLE DIVISION BY 0
                        df.loc[:, new_col] = 0
                        
        return df

######################################################################################################

#REMOVE ACCENTS FROM STRINGS
def replace_names(df: pd.DataFrame, 
                  column_name: str, 
                  replace_dict: dict):
                    
        df[column_name] = df[column_name].replace(replace_dict)
        return df

######################################################################################################

#REMOVE ACCENTS FROM STRINGS
def replace_list_dict_names(data_list: list, 
                            selected_player_key: str, 
                            replace_dict: dict):
                              
        for item in data_list:
                if selected_player_key in item:
                        player_name = item[selected_player_key]
                        if player_name in replace_dict:
                                item[selected_player_key] = replace_dict[player_name]

        return data_list

######################################################################################################

#REPLACE COLUMN NAMES
def replace_col_names(df: pd.DataFrame, 
                      replace_dict: dict):
        df.rename(columns=replace_dict, inplace=True)
        return df

######################################################################################################

#SEARCH WORD IN DATAFRAME
def search_dataframe(df: pd.DataFrame, 
                     column_name: str, 
                     word: str):
        return df[df[column_name].str.contains(word, case=False, na=False)]

######################################################################################################

#SEARCH & RETURN VALUE
def search_and_return(df: pd.DataFrame, 
                      search_column: str, 
                      search_value: str, 
                      return_column: str):
                        
        result = df.loc[df[search_column] == search_value, return_column]
        return result.iloc[0] if not result.empty else None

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
