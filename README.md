## Summary
This app has five main parts - a Stats Viewer (for viewing player stats and Fantasy categories in H2H), a Backtest Simulation (for analyzing levers in the Teams and Players Simulation), a Teams Simulation (simulating scores and spreads of selected matchups), a Players Simulation (simulating player prop calculations) and a Dashboard (showing win/loss percentages of the model and powered by a backend SQL database). The app will deploy a Monte Carlo simulation for statistics and scores in the NBA and the NCAAB up to 1 million times. The model will pull NBA and NCAAB data from the Sportsdataverse API, process the data using Python, update and append the data in the Render SQL Database, and subsequently will compare live odds from Sportsbooks pulled from Odds-API to determine the expected value (EV) and the optimal bet size given an inputed bankroll (calculated using the Kelly Criterion).

## Teams Simulation Inputs
The model will calculate Home Team and Away Team pace and diametric efficiencies of the matchup will be used to simulate the total scores and spreads of the matchup.

## Players Simulation
The model will calculate based on historical mean minutes, standard deviation of minutes, mean statistics, standard deviation of statistics adjusted for possessions based on Home Team and Away Team pace and diametric efficiencies to simulate an expected player prop. Additional variables such as foul out percentage, redistribution of minutes and statistics for injured players, player efficiency rating (PER) for logarithmic statistics decay of positive statistics (i.e. Points, Rebounds, Assists) and growth of negative statistics (i.e. Turnovers, FGA, FTA), game density factors, blowouts affecting starters and role/bench player minutes, and a larger weighting of the last 3 games the player has played to simulate this calculation. 

## Disclaimer
This app is not intended to be used to make decisions on the projected statistics of the playerse.
