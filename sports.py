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
  game_year = game_date.year
  game_month = game_date.month
  game_day = game_date.day
  playerStats = pd.DataFrame(client.player_box_scores(day=game_day, month=game_month, year=game_year))
  return playerStats

#START DATE & END DATE & CURRENT DATE
start_date = datetime(2024, 3, 7).date()
end_date = datetime.now().date()
current_date = start_date

test_df = get_playerStats(start_date)
st.dataframe(test_df)

#DEFINE AN EMPTY LIST TO STORE THE DATES & EMPTY DATAFRAME TO STORE PLAYER STATS
dates = []
all_playerStats = pd.DataFrame()

#RUNNING FOR LOOP
while current_date.date() <= end_date:
  dates.append(current_date.date())
  current_date += timedelta(days=1)

  try:
    playerStats = get_playerStats(current_date)
    playerStats['Game Date'] = pd.to_datetime(game_date)
    pd.concat([all_playerStats, playerStats], ignore_index=True)
  except:
    pass

st.dataframe(all_playerStats)

#DISPLAYING PLAYER STATS
all_playerStats['Points Scored'] = all_playerStats.apply(points_scored, axis=1)
st.dataframe(all_playerStats)

#DOWNLOADING THE STATS
csv_filename = "PlayerStats.csv"
if all_playerStats.to_csv(csv_filename, index=False) is not None:
    st.download_button("Download", csv_filename)
else:
    st.write("Error: Unable to generate CSV file")
