from datetime import datetime, timezone
import datetime as dt
import pandas as pd
from nba_list import columns_list, season_list
import notion
import numpy as np
import tweepy
import random
import requests
import time
import re
import json
import streamlit as st
from notion_key import NOTION_SECRET, NOTION_ID, AUTHORIZATION_URL, OAUTH_CLIENT_SECRET, OAUTH_CLIENT_ID

headers = {
    "Authorization": f"Bearer {NOTION_SECRET}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
            }
'''
#HEADERS TO FOOL ADAM SILVER
nba_headers = {
    "Connection": "keep-alive",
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

per_mode = "Totals"
dfs = []

for season_id in season_list:
    player_info_url = "https://stats.nba.com/stats/leaguedashplayerstats?College=&Conference=&Country=&DateFrom=&DateTo=&Division=&DraftPick=&DraftYear=&GameScope=&GameSegment=&Height=&LastNGames=0&LeagueID=00&Location=&MeasureType=Base&Month=0&OpponentTeamID=0&Outcome=&PORound=0&PaceAdjust=N&PerMode={}&Period=0&PlayerExperience=&PlayerPosition=&PlusMinus=N&Rank=N&Season={}&SeasonSegment=&SeasonType=Regular%20Season&ShotClockRange=&StarterBench=&TeamID=0&VsConference=&VsDivision=&Weight=".format(per_mode, season_id)
    nba_response = requests.get(url=player_info_url, headers=nba_headers).json()
    player_info = nba_response["resultSets"][0]["rowSet"]
    df = pd.DataFrame(player_info, columns=columns_list)
    df['season_id'] = season_id
    dfs.append(df)
    time.sleep(random.randint(1,3))

final_df = pd.concat(dfs, sort=False)
st.dataframe(final_df)

@st.cache
def convert_df(df):
    return df.to_csv().encode('utf-8')

nba_data = convert_df(final_df)

st.download_button(label='Download', data=nba_data, file_name='nba_data.csv', mime='text/csv')

#SAVING TO CSV
final_df.to_csv('nba_data.csv', index=False)


#GET A SPECIFIC SEASON FROM THE DATAFRAME
season_df = df.loc['season_id'] == '2013-14']

#GET A SPECIFIC PLAYER ID COLUMN
players_df = final_df[['player_id', 'player_name']]
'''

#GETTING DATABASE
def get_pages(num_pages=None):
    url = f"https://api.notion.com/v1/databases/{NOTION_ID}/query"
    
    get_all = num_pages is None
    page_size = 100 if get_all else num_pages

    payload = {"page_size": page_size}
    response = requests.post(url, json=payload, headers=headers)
    data = response.json()
    results = data["results"]
    while data["has_more"] and get_all:
        payload = {"page_size": page_size, "start_cursor": data["next_cursor"]}
        url = f"https://api.notion.com/v1/databases/{NOTION_ID}/query"
        response = requests.post(url, json=payload, headers=headers)
        data = response.json()
        results.extend(data["results"])

    #LOOK AT FILE
    with open('db.json', 'w', encoding='utf8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    return results

#READING THE DATABASE
pages = get_pages()
notion_dataframe = []

for page in pages:
    page_id = page["id"]
    props = page["properties"]
    player = pd.DataFrame({"Player": props["Player"]["title"][0]["text"]["content"]}, index=[0])
    st.dataframe(player)
    position = pd.DataFrame({"Position": props["Position"]["rich_text"][0]["text"]["content"]}, columns=["Position"])
    team = pd.DataFrame({"PPG": props["Team"]["rich_text"][0]["text"]["content"]}, columns=["Team"])
    ppg = pd.DataFrame({"RPG": props["PPG"]["rich_text"][0]["text"]["content"]}, columns=["PPG"])
    rpg = pd.DataFrame({"APG": props["RPG"]["rich_text"][0]["text"]["content"]}, columns=["RPG"])
    apg = pd.DataFrame({"RPG": props["APG"]["rich_text"][0]["text"]["content"]}, columns=["APG"])
    fgper = pd.DataFrame({"FG%": props["FG%"]["rich_text"][0]["text"]["content"]}, columns=["FG%"])
    ftper = pd.DataFrame({"FT%": props["FT%"]["rich_text"][0]["text"]["content"]}, columns=["FT%"])
    threeptper = pd.DataFrame({"3PT%": props["3PT%"]["rich_text"][0]["text"]["content"]}, columns=["3PT%"])
            
    notion_dataframe.append(player)
    notion_dataframe.append(position) 
    notion_dataframe.append(team)           
    notion_dataframe.append(ppg) 
    notion_dataframe.append(rpg) 
    notion_dataframe.append(apg) 
    notion_dataframe.append(fgper) 
    notion_dataframe.append(ftper) 
    notion_dataframe.append(threeptper) 

nba_dataframe = pd.concat(notion_dataframe, sort=False)

st.dataframe(nba_dataframe)


'''
#UPDATE DATA IN THE DATABASE
def update_page(page_id: str, data: dict):
    url = f"https://api.notion.com/v1/pages/{page_id}"
    payload = {"properties": data}
    res = requests.patch(url, json=payload, headers=headers)
    print(res.status_code)
    return res

#DEFINE THE VARIABLES TO UPDATE THE PAGE
#PAGE ID FROM DB.JSON
page_id = "77f0eddc-16e6-4522-8472-57db941fcff4"
new_player = "Ja Morant"
update_data = {"Player": {"title": [{"text": {"content": new_player}}]}}

#RUN THE FUNCTION
update_page(page_id, update_data)



#DELETE ENTRY IN THE DATABASE
def delete_page(page_id: str):
    url = f"https://api.notion.com/v1/pages/{page_id}"
    payload = {"archived": True}
    res = requests.patch(url, json=payload, headers=headers)
    print(res.status_code)
    return res

#PAGE ID FROM DB.JSON
page_id = "77f0eddc-16e6-4522-8472-57db941fcff4"

#RUN THE FUNCTION
delete_page(page_id)



#CREATING DATA IN DATABASE
def create_page(data: dict):
    create_url = "https://api.notion.com/v1/pages"
    payload = {"parent": {"database_id": NOTION_ID}, "properties": data}
    res = requests.post(create_url, headers=headers, json=payload)
    print(res.status_code)
    return res

new_player = "Ja Morant"
new_position = "PG"
new_team = "Grizzlies"
new_ppg = "27.4"
new_rpg = "8.2"
new_apg = "6.6"
new_fgper = "47.5"
new_ftper = "90.2"
new_threeptper = "41.1"

data = {
    "Player": {"title": [{"text": {"content": new_player}}]},
    "Position": {"rich_text": [{"text": {"content": new_position}}]},
    "Team": {"rich_text": [{"text": {"content": new_team}}]},
    "PPG": {"rich_text": [{"text": {"content": new_ppg}}]},
    "RPG": {"rich_text": [{"text": {"content": new_rpg}}]},
    "APG": {"rich_text": [{"text": {"content": new_apg}}]},
    "FG%": {"rich_text": [{"text": {"content": new_fgper}}]},
    "FT%": {"rich_text": [{"text": {"content": new_ftper}}]},
    "3PT%": {"rich_text": [{"text": {"content": new_threeptper}}]}
}

#RUN THE FUNCTION
create_page(data)
'''
