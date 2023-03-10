import pandas as pd
import numpy as np
import tweepy
import requests
import re
import json
import streamlit as st

url = "http://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
r = requests.get(url)
data = pd.DataFrame(r)
st.dataframe(data)
