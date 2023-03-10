import pandas as pd
import numpy as np
import tweepy
import requests
import re
import json
import streamlit as st
from notion_key import secret, id

headers = {
            "Authorization": "Bearer" + id,
            "Content-Type": "application/json",
            "Notion-Version": "2022-03-10"
}

def readDatabase(id):
            readUrl = f"https://api.notion.com/v1/databass/{id}"
            res - requests.request("GET", readUrl, headers=headers)
  
"""
#Headers to Fool Adam Silver
headers = {"Connection": "keep-alive",
            "Accept": "application/json, text/plain, */*",
            "x-nba-stats-token": "true",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36",
            "x-nba-stats-origin": "stats",
            "Sec-Fetch-Site": "same-origin",
            "Sec-Fetch-Mode": "cors",
            "Referer": "https://stats.nba.com/",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "en-US,en;q=0.9",
            }

news_url = "http://site.api.espn.com/apis/site/v2/sports/basketball/nba/news"
response = requests.get(news_url, headers=headers).json()
data = r.json()
st.markdown(data)
"""
