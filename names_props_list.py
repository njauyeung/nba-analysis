######################################################################################################
# LEAGUE SELECTION
######################################################################################################

league_selection_dict = {
                        'NBA': 'nba',
                        'NCAAB': 'mbb'
                        }

######################################################################################################
# PROPS LIST
######################################################################################################

props = ['TRB',
         '3PM',
         'PTS',
         'AST',
         'STL',
         'BLK',
         'TOV',
         'STL_BLK',
         'PTS_AST_TRB',
         'PTS_AST',
         'AST_TRB',
         'PTS_TRB'
        ]

######################################################################################################
# BB - TEAMS - COLUMN HEADERS (SPORTSDATAVERSE)
######################################################################################################

bb_teams_drop_cols = ['team_uid',
                      'team_slug',
                      'team_short_display_name',
                      'team_name',
                      'team_nickname',
                      'team_color',
                      'team_alternate_color',
                      'team_is_active',
                      'team_is_all_star',
                      'team_logos',
                      'team_location',
                        ]

######################################################################################################
# BB - PLAYERS - COLUMN HEADERS (SPORTSDATAVERSE)
######################################################################################################

player_drop_cols = ['season_type',
                    'season',
                    'game_date_time',
                    'team_id',
                    'team_name',
                    'team_location',
                    'team_short_display_name',
                    'athlete_jersey',
                    'athlete_short_name',
                    'athlete_position_name',
                    'team_uid',
                    'team_slug',
                    'team_logo',
                    'team_abbreviation',
                    'team_color',
                    'team_alternate_color',
                    'team_winner',
                    'opponent_team_name',
                    'opponent_team_location',
                    'opponent_team_abbreviation',
                    'opponent_team_logo',
                    'opponent_team_color',
                    'opponent_team_alternate_color',
                   ]

player_col_headers = {'game_id': 'Game_ID',
                      'game_date': 'Game_Date',
                      'athlete_id': 'Player_ID',
                      'athlete_display_name': 'Player',
                      'minutes': 'MP',
                      'field_goals_made': 'FG',
                      'field_goals_attempted': 'FGA',
                      'three_point_field_goals_made': '3PM',
                      'three_point_field_goals_attempted': '3PA',
                      'free_throws_made': 'FT',
                      'free_throws_attempted': 'FTA',
                      'offensive_rebounds': 'ORB',
                      'defensive_rebounds': 'DRB',
                      'rebounds': 'TRB',
                      'assists': 'AST',
                      'steals': 'STL',
                      'blocks': 'BLK',
                      'turnovers': 'TOV',
                      'fouls': 'PF',
                      'plus_minus': 'Plus_Minus',
                      'points': 'PTS',
                      'starter': 'Starter',
                      'ejected': 'Ejected',
                      'did_not_play': 'Did_Not_Play',
                      'reason': 'Reason',
                      'active': 'Active',
                      'athlete_headshot_href': 'Headshot',
                      'athlete_position_abbreviation': 'Position',
                      'team_display_name': 'Team_Name',
                      'team_score': 'Team_PTS',
                      'home_away': 'Home_Away',
                      'opponent_team_id': 'Opp_Team_ID',
                      'opponent_team_display_name': 'Opp_Team_Name',
                      'opponent_team_score': 'Opp_Team_PTS',
                      }

######################################################################################################
# BB - BOX SCORE DATA - COLUMN HEADERS (SPORTSDATAVERSE)
######################################################################################################

bb_drop_cols = ['season_type',
                   'game_date_time',
                   'team_uid',
                   'team_slug',
                   'team_name',
                   'team_location',
                   'team_short_display_name',
                   'team_color',
                   'team_alternate_color',
                   'team_winner',
                   'turnovers',
                   'opponent_team_uid',
                   'opponent_team_slug',
                   'opponent_team_name',
                   'opponent_team_location',
                   'opponent_team_short_display_name',
                   'opponent_team_color',
                   'opponent_team_alternate_color',
                   'opponent_team_id',
                   'opponent_team_id',
                   'opponent_team_abbreviation',
                   'opponent_team_display_name',
                   'opponent_team_logo',
                   'opponent_team_score',
                   'season',
                   'team_turnovers',
                   'technical_fouls',
                  ]

bb_col_headers = {'game_id': 'Game_ID',
                  'game_date': 'Game_Date',
                  'team_id': 'Team_ID',
                  'team_abbreviation': 'Abbreviation',
                  'team_display_name': 'Team_Name',
                  'team_logo': 'Logo',
                  'team_home_away': 'Home_Away',
                  'team_score': 'PTS',
                  'assists': 'AST',
                  'blocks': 'BLK',
                  'defensive_rebounds': 'DRB',
                  'fast_break_points': 'Fast_Break_PTS',
                  'field_goal_pct': 'FG%',
                  'field_goals_made': 'FG',
                  'field_goals_attempted': 'FGA',
                  'flagrant_fouls': 'Flagrant_Fouls',
                  'fouls': 'PF',
                  'free_throw_pct': 'FT%',
                  'free_throws_made': 'FT',
                  'free_throws_attempted': 'FTA',
                  'largest_lead': 'Largest_Lead',
                  'offensive_rebounds': 'ORB',
                  'points_in_paint': 'PTS_In_Paint',
                  'steals': 'STL',
                  'three_point_field_goal_pct': '3P%',
                  'three_point_field_goals_made': '3PM',
                  'three_point_field_goals_attempted': '3PA',
                  'total_rebounds': 'TRB',
                  'total_technical_fouls': 'Technical_Fouls',
                  'total_turnovers': 'TOV',
                  'turnover_points': 'TOV_PTS',
                  }

######################################################################################################
# BB - CALCULATION - COLUMN HEADERS (SPORTSDATAVERSE)
######################################################################################################

bb_calc_cols = ['FG',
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

bb_off_def_rename_dict = {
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

######################################################################################################
# NBA STATISTICS - RENAME DICTIONARY
######################################################################################################

rename_dict = {
        'GP': 'G',
        'MPG': 'MP',
        'PPG': 'PTS',
        'FGM': 'FG',
        'FGA': 'FGA',
        'FG%': 'FG%',
        '3P': '3PM',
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
        'PF': 'PF',
        'Opp_3P': 'Opp_3PM'
        }

######################################################################################################
# TEAM STATS - RENAME LIST
######################################################################################################

team_stats_columns = ['Tm_PTS', 
                      'Opp_PTS', 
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
                      'TRB', 
                      'AST', 
                      'STL', 
                      'BLK', 
                      'TOV', 
                      'PF', 
                      'Opp_FG', 
                      'Opp_FGA', 
                      'Opp_FG%', 
                      'Opp_3PM', 
                      'Opp_3PA', 
                      'Opp_3P%', 
                      'Opp_FT', 
                      'Opp_FTA', 
                      'Opp_FT%', 
                      'Opp_ORB', 
                      'Opp_TRB', 
                      'Opp_AST', 
                      'Opp_STL', 
                      'Opp_BLK', 
                      'Opp_TOV', 
                      'Opp_PF'
                        ]

######################################################################################################
# PLAYER STATS - RENAME LIST
######################################################################################################

player_stats_columns = ['MP', 
                         'PTS', 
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
                         'Possessions', 
                         'FG/Poss', 
                         'FGA/Poss', 
                         'FG%/Poss', 
                         '3P/Poss', 
                         '3PA/Poss', 
                         '3P%/Poss', 
                         'FT/Poss', 
                         'FTA/Poss', 
                         'FT/Poss', 
                         'ORB/Poss', 
                         'DRB/Poss', 
                         'TRB/Poss', 
                         'AST/Poss', 
                         'STL/Poss', 
                         'BLK/Poss', 
                         'TOV/Poss', 
                         'PF/Poss', 
                         'PTS/Poss'
                        ]

######################################################################################################
# OBTAIN TEAM STATS FUNCTION - LIST COLUMNS
######################################################################################################

obtain_team_stats_list = ['FG', 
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
                          'PTS', 
                          'Possessions', 
                          'FG/Poss', 
                          'FGA/Poss', 
                          'FG%/Poss', 
                          '3PM/Poss', 
                          '3PA/Poss', 
                          '3P%/Poss', 
                          'FT/Poss', 
                          'FTA/Poss', 
                          'FT%/Poss', 
                          'ORB/Poss', 
                          'DRB/Poss', 
                          'TRB/Poss', 
                          'AST/Poss', 
                          'STL/Poss', 
                          'BLK/Poss', 
                          'TOV/Poss', 
                          'PF/Poss', 
                          'PTS/Poss'
                         ]


######################################################################################################
# NBA - TEAMS
######################################################################################################

nba_teams = ['Minnesota Timberwolves',
            'New York Knicks',
            'Orlando Magic',
            'Cleveland Cavaliers',
            'Boston Celtics',
            'Miami Heat',
            'Denver Nuggets',
            'New Orleans Pelicans',
            'Memphis Grizzlies',
            'Houston Rockets',
            'Los Angeles Clippers',
            'Philadelphia 76ers',
            'Oklahoma City Thunder',
            'Chicago Bulls',
            'Brooklyn Nets',
            'Phoenix Suns',
            'Portland Trail Blazers',
            'Golden State Warriors',
            'Charlotte Hornets',
            'Milwaukee Bucks',
            'Sacramento Kings',
            'Dallas Mavericks',
            'Los Angeles Lakers',
            'Toronto Raptors',
            'San Antonio Spurs',
            'Detroit Pistons',
            'Utah Jazz',
            'Atlanta Hawks',
            'Indiana Pacers',
            'Washington Wizards'
            ]

nba_team_cd = {'MIN':'Minnesota Timberwolves',
               'NYK':'New York Knicks',
               'ORL':'Orlando Magic',
               'CLE':'Cleveland Cavaliers',
               'BOS':'Boston Celtics',
               'MIA':'Miami Heat',
               'DEN':'Denver Nuggets',
               'NOP':'New Orleans Pelicans',
               'MEM':'Memphis Grizzlies',
               'HOU':'Houston Rockets',
               'LAC':'Los Angeles Clippers',
               'PHI':'Philadelphia 76ers',
               'OKC':'Oklahoma City Thunder',
               'CHI':'Chicago Bulls',
               'BRK':'Brooklyn Nets',
               'PHO':'Phoenix Suns',
               'POR':'Portland Trail Blazers',
               'GSW':'Golden State Warriors',
               'CHO':'Charlotte Hornets',
               'MIL':'Milwaukee Bucks',
               'SAC':'Sacramento Kings',
               'DAL':'Dallas Mavericks',
               'LAL':'Los Angeles Lakers',
               'TOR':'Toronto Raptors',
               'SAS':'San Antonio Spurs',
               'DET':'Detroit Pistons',
               'UTA':'Utah Jazz',
               'ATL':'Atlanta Hawks',
               'IND':'Indiana Pacers',
               'WAS':'Washington Wizards'
                }

######################################################################################################
# NBA PLAYERS - REPLACEMENT DICT
######################################################################################################

player_names_replacement_dict = { 
                                  #################################################
                                  #ACCENTED PLAYERS
                                  #################################################
                                  'Armel Traoré': 'Armel Traore',
                                  'Bogdan Bogdanović': 'Bogdan Bogdanovic',
                                  'Bojan Bogdanović': 'Bojan Bogdanovic',
                                  'Dario Šarić': 'Dario Saric',
                                  'Dennis Schröder': 'Dennis Schroder',
                                  'Jonas Valančiūnas': 'Jonas Valanciunas',
                                  'Jusuf Nurkić': 'Jusuf Nurkic',
                                  'Karlo Matković': 'Karlo Matkovic',
                                  'Kristaps Porziņģis': 'Kristaps Porzingis',
                                  'Lester Quiñones': 'Lester Quinones',
                                  'Luka Dončić': 'Luka Doncic',
                                  'Moussa Diabaté': 'Moussa Diabate',
                                  'Nikola Jokić': 'Nikola Jokic',
                                  'Nikola Jović': 'Nikola Jovic',
                                  'Nikola Topić': 'Nikola Topic',
                                  'Nikola Vucevic': 'Nikola Vucevic',
                                  'Skal Labissière': 'Skal Labissiere',
                                  'Tidjane Salaün': 'Tidjane Salaun',
                                  'Vasilije Micić': 'Vasilije Micic',
                                  'Vlatko Čančar': 'Vlatko Cancar',

                                  #################################################
                                  # JR. & SR. PLAYERS
                                  #################################################
                                  'Andre Jackson': 'Andre Jackson Jr.',
                                  'Bruce Brown Jr.': 'Bruce Brown',
                                  'Craig Porter': 'Craig Porter Jr.',
                                  'David Duke': 'David Duke Jr.',
                                  'Derrick Jones': 'Derrick Jones Jr.',
                                  'Gary Trent': 'Gary Trent Jr.',  
                                  'Jabari Smith': 'Jabari Smith Jr.',
                                  'Jaime Jaquez': 'Jaime Jaquez Jr.',
                                  'Jaren Jackson': 'Jaren Jackson Jr.',
                                  'Jeff Dowtin': 'Jeff Dowtin Jr.',
                                  'Kelly Oubre': 'Kelly Oubre Jr.',
                                  'Kevin Porter': 'Kevin Porter Jr.',
                                  'Larry Nance': 'Larry Nance Jr.',
                                  'Michael Porter': 'Michael Porter Jr.',
                                  'Nick Smith': 'Nick Smith Jr.',
                                  'Patrick Baldwin': 'Patrick Baldwin Jr.',
                                  'Scottie Pippen': 'Scottie Pippen Jr.',
                                  'Terence Shannon': 'Terence Shannon Jr.',
                                  'Tim Hardaway': 'Tim Hardaway Jr.',
                                  'TyTy Washington': 'TyTy Washington Jr.',
                                  'Vince Williams': 'Vince Williams Jr.',
                                  'Wendell Carter': 'Wendell Carter Jr.',
                                  'Wendell Moore': 'Wendell Moore Jr.',
        
                                  #################################################
                                  # III PLAYERS
                                  #################################################
                                  'Dereck Lively': 'Dereck Lively II',
                                  'Gary Payton': 'Gary Payton II',
                                  'Lindy Waters': 'Lindy Waters III',
                                  'Marvin Bagley': 'Marvin Bagley III',
                                  'Ricky Council': 'Ricky Council IV',
                                  'Robert Williams': 'Robert Williams III',        
                                  'Ron Holland': 'Ronald Holland II',
                                  'Trey Jemison': 'Trey Jemison III',
                                  'Trey Murphy': 'Trey Murphy III',

                                  #################################################
                                  # INITIAL PLAYERS
                                  #################################################
                                  'A.J. Johnson': 'AJ Johnson',
        
                                  #################################################
                                  # REMAINING PLAYERS
                                  #################################################
                                  'Alex Sarr': 'Alexandre Sarr',
                                  'Bub Carrington': 'Carlton Carrington',
                                  'Cameron Christie': 'Cam Christie',
                                  'Cui Yongxi': 'Yongxi Cui',
                                  'Dariq-Miller Whitehead': 'Dariq Whitehead',
                                  'Mohamed Bamba': 'Mo Bamba',
                                  'Isiah Crawford': 'Isaiah Crawford',

                                  #################################################
                                  #TBD - PRECATIONARY CHANGES
                                  #################################################
                                  # TBD - JR. & SR. PLAYERS
                                  'B.J. Boston, Jr.': 'Brandon Boston',
                                  'Dennis Smith': 'Dennis Smith Jr.',
                                  'Kevin McCullar': 'Kevin McCullar Jr.',
                                  'Nate Williams Jr.': 'Nate Williams',      
                                  'Paul Reed Jr.': 'Paul Reed', 

                                  # TBD - INITIAL PLAYERS
                                  'A.J. Green': 'AJ Green',
                                  'C.J. McCollum': 'CJ McCollum',
                                  'J.D. Davison': 'JD Davison',
                                  'J.T. Thor': 'JT Thor',
                                  'K.J. Martin': 'KJ Martin',
                                  'K.J. Simpson': 'KJ Simpson',
                                  'P.J. Hall': 'PJ Hall',
                                  'P.J. Tucker': 'PJ Tucker',
                                  'R.J. Barrett': 'RJ Barrett',
                                  'D.J. Steward': 'DJ Steward',

                                  # TBD - III PLAYERS
                                  'Isaiah Stewart II': 'Isaiah Stewart',
                                  'G.G. Jackson': 'GG Jackson II',   

                                  # TBD - REMAINING PLAYERS
                                  'Herb Jones': 'Herbert Jones',    
                                  'Cam Parker': 'Cameron Parker',
                                  'James Huff': 'Jay Huff',
                                  'Moe Wagner': 'Mortiz Wagner',
                                  'Nicolas Claxton': 'Nic Claxton',  
                                }
