######################################################################################################
#INHERENT LEVERS - BASIC STATISTICAL LEVERS BUILT-INTO MODEL
######################################################################################################

# A. PACE ADJUSTMENT FOR PER-POSSESSION STATISTICS TO PROVIDE A ONE-TO-ONE COMPARISON
# B. FOUL-OUT PERCENTAGES BASED ON HISTORICAL PERSONAL FOULS GIVEN
# C. MINUTE AND STAT/MINUTE CALCULATIONS AND SIMULATIONS ADJUSTED FOR POSSESSIONS

######################################################################################################
#LEVER #1 - STATISTICS REDSITRIBUTION FOR PLAYERS BASED ON THEIR INDIVIDUAL POSITIONS
######################################################################################################

stat_pos_weights = {
                    'G': {'PTS': 0.3, 'AST': 0.4, '3P': 0.4, 'STL': 0.3},
                    'F': {'PTS': 0.3, 'TRB': 0.3, 'FG': 0.3, 'STL': 0.1},
                    'C': {'PTS': 0.2, 'TRB': 0.4, 'BLK': 0.4}
                    }

######################################################################################################
#LEVER #2 - POSSESSIONS CALCULATION (OFFENSE & DEFENSE)
######################################################################################################

#96% IS FOR TIPS OUT OF BOUNDS BY DEFENSIVE PLAYERS W/O OFFENSIVE REBOUND
#44% IS FOR NOT ALL FT'S MAKING UP POSSESSIONS LIKE AND-1'S, TECHNICAL FOULS, AND >2 FT'S PER POSS

adj_ob_tips = 0.96
adj_ft_poss = 0.44

######################################################################################################
#LEVER #3 - HOME & AWAY OFFENSIVE EFFICIENCY ADJUSTMENTS (4% HIGHER FOR HOME TEAMS & VICE VERSA)
######################################################################################################

adj_home_off_eff = 1.04
adj_away_off_eff = 0.96

######################################################################################################
#LEVER #4 - HIGHER WEIGHTING ON LAST 3 GAMES COMPARED TO HISTORICAL GAMES PLAYED
######################################################################################################

weight_last3 = 0.64

######################################################################################################
#LEVER #5 - BLOWOUT GAMES MINUTES ADJUSTMENTS
######################################################################################################

# A. IF A GAME IS RESULTING IN A BLOWOUT (i.e. ABS VALUE OF SCORE IS > THRESHOLD), THEN DETERMINE
#    THE PLAYER'S AMOUNT OF MINUTES PLAYED ON AVERAGE TO DETERMINE IF THEY ARE A STAR PLAYER OR A
#    ROLE PLAYER. IF THEY ARE A ROLE PLAYER, INCREASE MINUTES, AND IF THEY ARE A START PLAYER, DE-
#    CREASE MINUTES

#POINTS THRESHOLD FOR A SIGNIFICANT REDUCTION IN MINUTES
min_threshold_30 = 30
min_threshold_25 = 25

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
