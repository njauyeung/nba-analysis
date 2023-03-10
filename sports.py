import pandas as pd
import numpy as np
import tweepy
import requests
import re
import json
import streamlit as st

headers = {"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36"}
news_url = "http://site.api.espn.com/apis/site/v2/sports/basketball/nba/news"
r = requests.get(news_url, headers=headers)
data = r.json()
st.markdown(data)

