

stat_pos_weights = {
                    'G': {'PTS': 0.3, 'AST': 0.4, '3P': 0.4, 'STL': 0.3},
                    'F': {'PTS': 0.3, 'TRB': 0.3, 'FG': 0.3, 'STL': 0.1},
                    'C': {'PTS': 0.2, 'TRB': 0.4, 'BLK': 0.4}
                    }

#POSSESSIONS - OFFENSE & DEFENSE
#96% IS FOR TIPS OUT OF BOUNDS BY DEFENSIVE PLAYERS W/O OFFENSIVE REBOUND
#44% IS FOR NOT ALL FT'S MAKING UP POSSESSIONS LIKE AND-1'S, TECHNICAL FOULS, AND >2 FT'S PER POSSESSION
adj_ob_tips = 0.96
adj_ft_poss = 0.44



#DIAMETRIC SUMS OFFENSIVE EFFICIENCY AND DEFENSIVE EFFICIENCY (HOME EFFICIENCY 4% HIGHER & AWAY EFFICIENCY 4% LOWER)
adj_home_off_eff = 1.04
adj_away_off_eff = 0.96
