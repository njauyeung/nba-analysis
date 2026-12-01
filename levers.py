######################################################################################################
#INHERENT LEVERS - BASIC STATISTICAL LEVERS BUILT-INTO MODEL
# A. PACE ADJUSTMENT FOR PER-POSSESSION STATISTICS TO PROVIDE A ONE-TO-ONE COMPARISON
# B. FOUL-OUT PERCENTAGES BASED ON HISTORICAL PERSONAL FOULS GIVEN
# C. MINUTE AND STAT/MINUTE CALCULATIONS AND SIMULATIONS ADJUSTED FOR POSSESSIONS
######################################################################################################

######################################################################################################
#LEVER #1 - STATISTICS REDSITRIBUTION FOR PLAYERS BASED ON THEIR INDIVIDUAL POSITIONS
######################################################################################################

stat_pos_weights = {
                    'G': {'MP': 0.2,'PTS': 0.22, 'TRB': 0.05, 'AST': 0.26, '3PM': 0.18, 'STL': 0.15, 'BLK': 0.05, 'TOV': 0.1},
                    'F': {'MP': 0.2,'PTS': 0.23, 'TRB': 0.22, 'AST': 0.22, '3PM': 0.22, 'STL': 0.14, 'BLK': 0.1, 'TOV': 0.1},
                    'C': {'MP': 0.2,'PTS': 0.19, 'TRB': 0.20, 'AST': 0.05, '3PM': 0.01, 'STL': 0.05, 'BLK': 0.22, 'TOV': 0.1}
                    }

######################################################################################################
#LEVER #2 - POSSESSIONS CALCULATION (OFFENSE & DEFENSE)
# 97% IS FOR TIPS OUT OF BOUNDS BY DEFENSIVE PLAYERS W/O OFFENSIVE REBOUND
# 44% IS FOR NOT ALL FT'S MAKING UP POSSESSIONS LIKE AND-1'S, TECHNICAL FOULS, AND >2 FT'S PER POSS
######################################################################################################

adj_ob_tips = 0.97
adj_ft_poss = 0.44

######################################################################################################
#LEVER #3 - DECAY RATE - ALPHA & DECAY FACTOR
# PLAYERS WITH HIGHER PER SHOULD EXPERIENCE LOWER DROP-OFF OF PERFORMANCE WHEN MINUTES EXCEED MEDIAN
# MINUTES PLAYED ON A LOGARITHMIC DECAY GRAPH

# ALPHA CALCULATION: ALPHA = BASE_ALPHA * (1 - (LEAGUE ADJUSTED PER - 1) * DECAY_FACTOR)
# DECAY CALCULATION: SEE 'APPLY_DECAY' FUNCTION
#                    STAT/MIN SIMULATIONS ^ (-ALPHA * (MINUTES SIMULATIONS - MEDIAN MINUTES))
######################################################################################################

#BASE ALPHA AND DECAY FACTORS
base_alpha = 0.04
decay_factor = 0.07

#UPPER AND LOWER BOUNDS FOR EXTREME ALPHA CASE HANDLING
min_alpha = 0.03
max_alpha = 0.05

######################################################################################################
#LEAGUE AVERAGE PLAYER EFFICIENCY RATING (PER)
# IMPORTANT: unadj_per is calculated as a PER-MINUTE figure (sum of stat averages / avg MP).
# This value is ~0.70-1.20 per minute for NBA players, NOT the traditional per-game PER scale
# of 15 (which measures per-game production). Using 15 here caused league_adj_per to collapse
# to ~0.05 for all players, making the decay rate effectively flat across all skill levels.
# 0.80 = empirically calibrated league-average per-minute efficiency on the model's formula.
######################################################################################################

league_avg_per = 0.80

######################################################################################################
#PARTIAL KELLY FACTOR FOR BET ADJUSTMENTS
######################################################################################################

bankroll_lever = 50
partial_kelly_factor = 0.05

######################################################################################################
#LEVER #4A - HIGHER WEIGHTING ON LAST 3 GAMES COMPARED TO HISTORICAL GAMES PLAYED
#MINUTES CALCULATION - (1 - FOUL-OUT PERCENTAGE [AUTO-CALCULATED]) x (
#                      (1 - LAST-3 WEIGHTING - INJURY WEIGHTING) x MINUTES SIMULATION + 
#                      LAST-3 WEIGHTING x LAST-3 MINUTES SIMULATION +
#                      INJURY WEIGHTING x INJURY MINUTES SIMULATION +

#STAT/MIN CALCULATION - (1 - FOUL-OUT PERCENTAGE [AUTO-CALCULATED]) x (
#                       (1 - LAST-3 WEIGHTING - INJURY WEIGHTING) x STAT/MIN SIMULATION + 
#                       LAST-3 WEIGHTING x LAST-3 STAT/MIN SIMULATION +
#                       INJURY WEIGHTING x INJURY STAT/MIN SIMULATION +
######################################################################################################

rolling_games = 20
# CONSTRAINT: last_three_weighting + injury_weighting MUST be <= 0.95
# The full-season weight = (1 - last_three_weighting - injury_weighting).
# If the sum exceeds 1.0 the full-season weight turns negative, inverting its contribution.
last_three_weighting = 0.39
injury_weighting = 0.50

######################################################################################################
#LEVER #4B - TEAM-SPECIFIC CALCULATION OF StATISTICS

teams_stat_factor = 1.00

#UPPER AND LOWER BOUNDS FOR EXTREME TEAM-STAT FACTOR HANDLING
min_team_factor = 0.97
max_team_factor = 1.03

######################################################################################################
#LEVER #5 - FATIGUE AND GAME DENSITY OF PLAYER IN PAST WEEK
# FATIGUE LEVER APPLIES WHEN THE GAME DENSITY FACTOR THRESHOLD OF 50% OF DAYS W/ GAMES IN WEEK MET
# % DECREASE (+) / INCREASE(-) IN STATS (i.e. 0.065 IS 6.5% DECREASE)
######################################################################################################

#GAME DENSITY FACTOR THRESHOLD FOR WHEN GAME DENSITY IS > 50%
game_density_factor_threshold = 0.5

#FATIGUE EFFECTS
fatigue_effects = {
                   'MP': 0.10,
                   'AST': 0.08,  
                   'PTS': 0.10, 
                   '3PM': 0.06, 
                   'STL': 0.10,  
                   'TRB': 0.07,
                   'BLK': 0.06,                
                   'TOV': -0.03
                   }

######################################################################################################
#LEVER #6 - BLOWOUT GAMES MINUTES ADJUSTMENTS
######################################################################################################

# A. IF A GAME IS RESULTING IN A BLOWOUT (i.e. ABS VALUE OF SCORE IS > THRESHOLD), THEN DETERMINE
#    THE PLAYER'S AMOUNT OF MINUTES PLAYED ON AVERAGE TO DETERMINE IF THEY ARE A STAR PLAYER OR A
#    ROLE PLAYER. IF THEY ARE A ROLE PLAYER, INCREASE MINUTES, AND IF THEY ARE A START PLAYER, DE-
#    CREASE MINUTES

#POINTS THRESHOLD FOR A SIGNIFICANT REDUCTION IN MINUTES
min_threshold_30 = 35

#MINUTE RANGES AS TUPLES (MIN, MAX)
min_ranges = [
            (35, float('inf')),  # >= 35 MIN
            (34, 35),  # 34 <= MIN < 35
            (33, 34),  # 33 <= MIN < 34
            (32, 33),  # 32 <= MIN < 33
            (31, 32),  # 31 <= MIN < 32
            (30, 31),  # 30 <= MIN < 31
            (29, 30),  # 29 <= MIN < 30
            (28, 29),  # 28 <= MIN < 29
            (27, 28),  # 27 <= MIN < 28
            (20, 27),  # 20 <= MIN < 27
            (19, 20),  # 19 <= MIN < 20
            (18, 19),  # 18 <= MIN < 19
            (17, 18),  # 17 <= MIN < 18
            (16, 17),  # 16 <= MIN < 17
            (15, 16),  # 15 <= MIN < 16
            (14, 15),  # 14 <= MIN < 15
            (13, 14),  # 13 <= MIN < 14
            (12, 13),  # 12 <= MIN < 13
            (11, 12),  # 11 <= MIN < 12
            (10, 11),  # 10 <= MIN < 11
            (0, 10)    # < 10 MIN
                ]

#ADJUSTMENTS FOR EACH MINUTE RANGE
min_adj = {
            35: -6,
            34: -5.5,
            33: -5,
            32: -4.5,
            31: -4,
            30: -3.5,
            29: -3,
            28: -2.5,
            27: -2,
            20: 0,
            19: 2,
            18: 2.5,
            17: 3,
            16: 3.5,
            15: 4,
            14: 4.5,
            13: 5,
            12: 5.5,
            11: 6,
            10: 6.5,
            0: 7
        }
