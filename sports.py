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

######################################################################################################

#NOTION HEADERS
headers = {
    "Authorization": f"Bearer {NOTION_SECRET}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
            }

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

######################################################################################################

#SCRAPING NBA DATA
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

pulled_data_df = pd.concat(dfs, sort=False)

nba_pulled_df = pd.DataFrame().assign(Player=pulled_data_df['player_id'],
                          Team=pulled_data_df['team_abbreviation'],
                          Age=pulled_data_df['age'],
                          Season=pulled_data_df['season_id'],
                          PTS=pulled_data_df['pts'],
                          AST=pulled_data_df['ast'],
                          REB=pulled_data_df['reb'],
                          STL=pulled_data_df['stl'],
                          BLK=pulled_data_df['blk'],
                          TOV=pulled_data_df['tov'],
                          FG_Per=pulled_data_df['fg_pct'],
                          FT_Per=pulled_data_df['ft_pct'],
                          Three_PT_Per=pulled_data_df['fg3_pct'],
                          Plus_Minus=pulled_data_df['plus_minus'],
                          Games_Played=pulled_data_df['gp'],
                          Wins=pulled_data_df['w'],
                          Losses=pulled_data_df['l'],
                          Win_Per=pulled_data_df['w_pct'],
                          FGM=pulled_data_df['fgm'],
                          FGA=pulled_data_df['fga'],
                          FG3M=pulled_data_df['fg3m'],
                          FG3A=pulled_data_df['fg3a'],
                          FTM=pulled_data_df['ftm'],
                          FTA=pulled_data_df['fta'],
                          Minutes=pulled_data_df['min'],
                          OREB=pulled_data_df['oreb'],
                          DREB=pulled_data_df['dreb'],
                          BLKA=pulled_data_df['blka'],
                          PF=pulled_data_df['pf'],
                          PFD=pulled_data_df['pfd'],
                          NBA_Fantasy_PTS=pulled_data_df['nba_fantasy_pts'],
                          DD2=pulled_data_df['dd2'],
                          TD3=pulled_data_df['td3']
                         )

nba_pulled_df = nba_pulled_df.astype(str)

######################################################################################################

#GETTING/READING NOTION DATABASE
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

    return results

pages = get_pages()
notion_dataframe = []

for page in pages:
    page_id = page["id"]
    props = page["properties"]
    player = props["Player"]["title"][0]["text"]["content"]
    team = props["Team"]["rich_text"][0]["text"]["content"]
    age = props["Age"]["rich_text"][0]["text"]["content"]
    season = props["Season"]["rich_text"][0]["text"]["content"]         
    points = props["PTS"]["rich_text"][0]["text"]["content"]
    assists = props["AST"]["rich_text"][0]["text"]["content"]
    rebounds = props["REB"]["rich_text"][0]["text"]["content"]
    steals = props["STL"]["rich_text"][0]["text"]["content"]                      
    blocks = props["BLK"]["rich_text"][0]["text"]["content"]
    turnovers = props["TOV"]["rich_text"][0]["text"]["content"]    
    fgper = props["FG_Per"]["rich_text"][0]["text"]["content"]
    ftper = props["FT_Per"]["rich_text"][0]["text"]["content"]
    threeptper = props["Three_PT_Per"]["rich_text"][0]["text"]["content"]
    plusminus = props["Plus_Minus"]["rich_text"][0]["text"]["content"]
    games_played = props["Games_Played"]["rich_text"][0]["text"]["content"]                      
    wins = props["Wins"]["rich_text"][0]["text"]["content"]
    losses = props["Losses"]["rich_text"][0]["text"]["content"]
    winper = props["Win_Per"]["rich_text"][0]["text"]["content"]
    fgm = props["FGM"]["rich_text"][0]["text"]["content"]
    fga = props["FGA"]["rich_text"][0]["text"]["content"]                      
    fg3m = props["FG3M"]["rich_text"][0]["text"]["content"]
    fg3a = props["FG3A"]["rich_text"][0]["text"]["content"]
    ftm = props["FTM"]["rich_text"][0]["text"]["content"]
    fta = props["FTA"]["rich_text"][0]["text"]["content"]
    minutes = props["Minutes"]["rich_text"][0]["text"]["content"]                      
    oreb = props["OREB"]["rich_text"][0]["text"]["content"]
    dreb = props["DREB"]["rich_text"][0]["text"]["content"]
    blka = props["BLKA"]["rich_text"][0]["text"]["content"]
    pf = props["PF"]["rich_text"][0]["text"]["content"]
    pfd = props["PFD"]["rich_text"][0]["text"]["content"]                      
    fantasy_pts = props["NBA_Fantasy_PTS"]["rich_text"][0]["text"]["content"]
    dd2 = props["DD2"]["rich_text"][0]["text"]["content"]
    td3 = props["TD3"]["rich_text"][0]["text"]["content"]
    
    player_df = pd.DataFrame({"Player": player,
                              "Team": team,
                              "Age": age,
                              "Season": season,
                              "PTS": points,
                              "AST": assists,
                              "REB": rebounds,
                              "STL": steals,
                              "BLK": blocks,
                              "TOV": turnovers,
                              "FG_Per": fgper,
                              "FT_Per": ftper,
                              "Three_PT_Per": threeptper,
                              "Plus_Minus": plusminus,
                              "Games_Played": games_played,
                              "Wins": wins,
                              "Losses": losses,
                              "Win_Per": winper,
                              "FGM": fgm,
                              "FGA": fga,
                              "FG3M": fg3m,
                              "FG3A": fg3a,
                              "FTM": ftm,
                              "FTA": fta,
                              "Minutes": minutes,
                              "OREB": oreb,
                              "DREB": dreb,
                              "BLKA": blka,
                              "PF": pf,
                              "PFD": pfd,
                              "NBA_Fantasy_PTS": fantasy_pts,
                              "DD2": dd2,
                              "TD3": td3
                             }, index=[0])
    
    notion_dataframe.append(player_df)

nba_dataframe = pd.concat(notion_dataframe, sort=False)

######################################################################################################

#COMPARING NBA DATA & NOTION DATABASE FOR NEW VALUES
merged_df = pd.merge(nba_dataframe, nba_pulled_df, how='inner')
final_df = nba_pulled_df[~nba_pulled_df.isin(merged_df)].dropna()

st.markdown('Merged Database Rows')
st.markdown(len(merged_df.index))

st.markdown('Notion Database Rows')
st.markdown(len(nba_dataframe.index))

st.markdown('NBA Pulled Data Rows')
st.markdown(len(nba_pulled_df.index))

st.markdown('New Values Data Rows')
st.markdown(len(final_df.index))

st.dataframe(final_df)
'''
######################################################################################################

#CREATING NEW DATA IN NOTION DATABASE
def create_page(data: dict):
    create_url = "https://api.notion.com/v1/pages"
    payload = {"parent": {"database_id": NOTION_ID}, "properties": data}
    res = requests.post(create_url, headers=headers, json=payload)
    return res
    
for index, row in final_df.iterrows():
    new_player = str(row['player_id'])
    new_team = str(row['team_abbreviation'])
    new_age = str(row['age'])
    new_season = str(row['season_id'])
    new_points = str(row['pts'])
    new_assists = str(row['ast'])
    new_rebounds = str(row['reb'])
    new_steals = str(row['stl'])
    new_blocks = str(row['blk'])
    new_turnovers = str(row['tov'])
    new_fgper = str(row['fg_pct'])
    new_ftper = str(row['ft_pct'])
    new_threeptper = str(row['fg3_pct'])
    new_plusminus = str(row['plus_minus'])
    new_games_played = str(row['gp'])
    new_wins = str(row['w'])
    new_losses = str(row['l'])
    new_winper = str(row['w_pct'])
    new_fgm = str(row['fgm'])
    new_fga = str(row['fga'])
    new_fg3m = str(row['fg3m'])
    new_fg3a = str(row['fg3a'])
    new_ftm = str(row['ftm'])
    new_fta = str(row['fta'])
    new_minutes = str(row['min'])
    new_oreb = str(row['oreb'])
    new_dreb = str(row['dreb'])
    new_blka = str(row['blka'])
    new_pf = str(row['pf'])
    new_pfd = str(row['pfd'])
    new_fantasy_pts = str(row['nba_fantasy_pts'])
    new_dd2 = str(row['dd2'])
    new_td3 = str(row['td3'])

    nba_player_data = {
        "Player": {"title": [{"text": {"content": new_player}}]},
        "Team": {"rich_text": [{"text": {"content": new_team}}]},
        "Age": {"rich_text": [{"text": {"content": new_age}}]},
        "Season": {"rich_text": [{"text": {"content": new_season}}]},
        "PTS": {"rich_text": [{"text": {"content": new_points}}]},
        "REB": {"rich_text": [{"text": {"content": new_rebounds}}]},
        "AST": {"rich_text": [{"text": {"content": new_assists}}]},
        "STL": {"rich_text": [{"text": {"content": new_steals}}]},
        "BLK": {"rich_text": [{"text": {"content": new_blocks}}]},
        "TOV": {"rich_text": [{"text": {"content": new_turnovers}}]},
        "FG_Per": {"rich_text": [{"text": {"content": new_fgper}}]},
        "FT_Per": {"rich_text": [{"text": {"content": new_ftper}}]},
        "Three_PT_Per": {"rich_text": [{"text": {"content": new_threeptper}}]},
        "Plus_Minus": {"rich_text": [{"text": {"content": new_plusminus}}]},
        "Games_Played": {"rich_text": [{"text": {"content": new_games_played}}]},
        "Wins": {"rich_text": [{"text": {"content": new_wins}}]},
        "Losses": {"rich_text": [{"text": {"content": new_losses}}]},
        "Win_Per": {"rich_text": [{"text": {"content": new_winper}}]},
        "FGM": {"rich_text": [{"text": {"content": new_fgm}}]},
        "FGA": {"rich_text": [{"text": {"content": new_fga}}]},
        "FG3M": {"rich_text": [{"text": {"content": new_fg3m}}]},
        "FG3A": {"rich_text": [{"text": {"content": new_fg3a}}]},
        "FTM": {"rich_text": [{"text": {"content": new_ftm}}]},
        "FTA": {"rich_text": [{"text": {"content": new_fta}}]},
        "Minutes": {"rich_text": [{"text": {"content": new_minutes}}]},
        "OREB": {"rich_text": [{"text": {"content": new_oreb}}]},
        "DREB": {"rich_text": [{"text": {"content": new_dreb}}]},
        "BLKA": {"rich_text": [{"text": {"content": new_blka}}]},
        "PF": {"rich_text": [{"text": {"content": new_pf}}]},
        "PFD": {"rich_text": [{"text": {"content": new_pfd}}]},
        "NBA_Fantasy_PTS": {"rich_text": [{"text": {"content": new_fantasy_pts}}]},
        "DD2": {"rich_text": [{"text": {"content": new_dd2}}]},
        "TD3": {"rich_text": [{"text": {"content": new_td3}}]}
    }

    #RUN THE FUNCTION
    create_page(nba_player_data)
'''
######################################################################################################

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

#GET A SPECIFIC SEASON FROM THE DATAFRAME
season_df = df.loc['season_id'] == '2013-14']

#GET A SPECIFIC PLAYER ID COLUMN
players_df = final_df[['player_id', 'player_name']]
'''
