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

#BOX SCORES
def points_scored(row):
  return row['made_three_point_field_goals']*3 + (row['made_field_goals']-row['made_three_point_field_goals'])*2 + row['made_free_throws']

boxScores = pd.DataFrame(client.player_box_scores(day=1, month=2, year=2017))
boxScores['Points Scored'] = boxScores.apply(points_scored, axis=1)

st.dataframe(boxScores)
boxScores_csv = boxScores.to_csv().encode('utf-8')
st.download_button("Download", boxScores_csv)
