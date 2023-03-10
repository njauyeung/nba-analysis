from datetime import datetime, timezone
import datetime as dt
import pandas as pd
import notion
import numpy as np
import tweepy
import requests
import re
import json
import streamlit as st
from notion_key import notion_secret, notion_id, authorization_url, oauth_client_secret, oauth_client_id

st.markdown(notion_secret)
st.markdown(notion_id)
st.markdown(authorization_url)
st.markdown(oauth_client_secret)
st.markdown(oauth_client_id)

headers = {
            "Authorization": "Bearer" + oauth_client_secret,
            "Content-Type": "application/json",
            "Notion-Version": "2023-03-10"
            }

def get_pages():
            url = f"https://api.notion.com/v1/databases/{oauth_client_id}/query"
            payload = {"page_size": 10}
            response = requests.post(url, json=payload, headers=headers)
            
            #Test
            st.markdown(response)
            
            data = response.json()
            
            #Test
            st.markdown(data)
  
            results = data["results"]
            return results

pages = get_pages()
for page in pages:
          page_id = page["id"]
          props = page["properties"]
          player = props["Player"]["rich_text"][0]["text"]["content"]
          position = props["Position"]["rich_text"][0]["text"]["content"]
          team = props["Team"]["rich_text"][0]["text"]["content"]
          ppg = props["PPG"]["rich_text"][0]["text"]["content"]
          rpg = props["RPG"]["rich_text"][0]["text"]["content"]
          apg = props["APG"]["rich_text"][0]["text"]["content"]
          fgper = props["FG%"]["rich_text"][0]["text"]["content"]
          ftper = props["FT%"]["rich_text"][0]["text"]["content"]
          threeptper = props["3PT%"]["rich_text"][0]["text"]["content"]
          st.markdown(player, position, team, ppg, rpg, apg, fgper, ftper, threeptper)

"""
#Reading the DataBase
def readDatabase(id):
            readUrl = f"https://api.notion.com/v1/databases/{id}/query"
            res - requests.request("GET", readUrl, headers=headers)
  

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
