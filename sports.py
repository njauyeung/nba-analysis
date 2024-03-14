from basketball_reference_web_scraper import client
from datetime import datetime, timedelta
import datetime as dt
import pandas as pd
from nba_list import columns_list, season_list
import numpy as np
import random
import requests
import time
import re
import json
import streamlit as st

######################################################################################################

#PLAYER STATS
def points_scored(row):
  return row['made_three_point_field_goals']*3 + (row['made_field_goals']-row['made_three_point_field_goals'])*2 + row['made_free_throws']

def get_playerStats(game_date):
  game_year, game_month, game_day = game_date.split('-')
  playerStats = pd.DataFrame(client.player_box_scores(day=game_day, month=game_month, year=game_year))
  return playerStats

#FOR LOOP FOR START DATE & END DATE
start_date = datetime(2000, 10, 31)
end_date = datetime.now().date()

#DEFINE AN EMPTY LIST TO STORE THE DATES
dates = []

current_date = start_date
while current_date.date() <= end_date:
  dates.append(current_date.date())
  current_date += timedelta(days=1)

st.write(dates)

#DISPLAYING PLAYER STATS
playerStats = get_playerStats("2017-02-01")
playerStats['Points Scored'] = playerStats.apply(points_scored, axis=1)
playerStats['Game Date'] = pd.to_datetime(game_date)
st.dataframe(playerStats)

#DOWNLOADING THE STATS
csv_filename = "PlayerStats.csv"
if playerStats.to_csv(csv_filename, index=False) is not None:
    st.download_button("Download", csv_filename)
else:
    st.write("Error: Unable to generate CSV file")
