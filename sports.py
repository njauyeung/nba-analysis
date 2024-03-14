from bs4 import BeautifulSoup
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

#HEADERS & AUTHENTICATION
headerList =[{'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
        'accept-encoding': 'gzip, deflate, br',
        'accept-language': 'en-US,en;q=0.8',
        'upgrade-insecure-requests': '1',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/105.0.0.0 Safari/537.36'},
             
          {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
              'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
              'Accept-Charset': 'ISO-8859-1,utf-8;q=0.7,*;q=0.3',
              'Accept-Encoding': 'none',
              'Accept-Language': 'en-US,en;q=0.8',
              'Connection': 'keep-alive'}]

headers = random.choice(headerList)

#PLAYER STATS
def points_scored(row):
  return row['made_three_point_field_goals']*3 + (row['made_field_goals']-row['made_three_point_field_goals'])*2 + row['made_free_throws']

def get_playerStats(game_date):
  game_year = game_date.year
  game_month = game_date.month
  game_day = game_date.day
  playerStatsURL = 'https://www.basketball-reference.com/friv/dailyleaders.fcgi?month=3&day=5&year=2023'
  response = requests.get(url=playerStatsURL, headers=headers)
  if response.status_code ==200:
    soup = BeautifulSoup(response.content, 'html.parser')
    table = soup.find('table', {'class': 'sortable stats_table now_sortable', 'id': 'stats'})

    #CHECK IF TABLE WAS FOUND
    if table:
      rows = table.find_all('tr')
      for row in rows:
        cells = row.find_all(['th', 'td'])
        for cell in cells:
          st.write(cell.text.strip())
        st.write(response)
    #CONVERT RESPONSE CONTENT TO JSON
    data = response.json()
    playerStats = pd.DataFrame(data)
  else:
    st.write(f"Error: {response.status_code}")
  return playerStats

start_date = datetime(2024, 3, 7).date()
playerStats = get_playerStats(start_date)
st.dataframe(playerStats)

'''
#START DATE & END DATE & CURRENT DATE
start_date = datetime(2024, 3, 7).date()
end_date = datetime.now().date()
current_date = start_date

st.write(start_date)
test_df = get_playerStats(start_date)
st.dataframe(test_df)

#DEFINE AN EMPTY LIST TO STORE THE DATES & EMPTY DATAFRAME TO STORE PLAYER STATS
dates = []
all_playerStats = pd.DataFrame()

#RUNNING FOR LOOP
while current_date <= end_date:
  dates.append(current_date)
  current_date += timedelta(days=1)

  try:
    playerStats = get_playerStats(current_date)
    playerStats['Game Date'] = current_date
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
'''
