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

#MINUTES THRESHOLD
min_threshold_30 = 30
min_threshold_25 = 25

#MINUTE RANGES AS TUPLES (MIN, MAX)
min_ranges = [
            (35, float('inf')),  # >= 35
            (34, 35),  # 34 <= min < 35
            (33, 34),  # 33 <= min < 34
            (32, 33),  # 32 <= min < 33
            (31, 32),  # 31 <= min < 32
            (30, 31),  # 30 <= min < 31
            (29, 30),  # 29 <= min < 30
            (28, 29),  # 28 <= min < 29
            (27, 28),  # 27 <= min < 28
            (20, 27),  # 20 <= min < 27
            (19, 20),  # 19 <= min < 20
            (18, 19),  # 18 <= min < 19
            (17, 18),  # 17 <= min < 18
            (16, 17),  # 16 <= min < 17
            (15, 16),  # 15 <= min < 16
            (14, 15),  # 14 <= min < 15
            (13, 14),  # 13 <= min < 14
            (12, 13),  # 12 <= min < 13
            (11, 12),  # 11 <= min < 12
            (10, 11),  # 10 <= min < 11
            (0, 10)    # < 10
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
