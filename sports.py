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
boxScores = pd.DataFrame(client.player_box_scores(day=1, month=2, year=2017))
st.dataframe(boxScores)
