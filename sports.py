from basketball_reference_web_scraper import client
from datetime import datetime, timezone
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
  playerStats['Points Scored'] = playerStats.apply(points_scored, axis=1)
  playerStats['Game Date'] = pd.to_datetime(game_date)
  return playerStats

#DISPLAY
playerStats = get_playerStats("2017-02-01")
st.dataframe(playerStats)

#DOWNLOADING THE STATS
st.write(type(playerStats))
playerStats_csv = playerStats.to_csv("Player Stats")
st.download_button("Download", playerStats_csv)
