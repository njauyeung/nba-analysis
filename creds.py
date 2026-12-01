import os
from dotenv import load_dotenv

######################################################################################################
# LOAD SETTINGS
# - Streamlit Cloud: values come from the app's Secrets panel (st.secrets)
# - Local:           values come from .env (or .streamlit/secrets.toml)
######################################################################################################

load_dotenv()


def get_secret(name: str, default: str = '', section: str = None) -> str:
        '''
        Returns a secret. Looks in st.secrets[section][name.lower()], then st.secrets[name],
        then environment variables.
        '''
        try:
                import streamlit as st
                if section and section in st.secrets and name.lower() in st.secrets[section]:
                        return str(st.secrets[section][name.lower()])
                if name in st.secrets:
                        return str(st.secrets[name])
        except Exception:
                pass
        return os.getenv(name, default)


######################################################################################################
# THE ODDS API - API KEYS
######################################################################################################

odds_api_key_dict = {
                     f'odds_api_key_{i}': get_secret(f'ODDS_API_KEY_{i}', '', section='odds_api')
                     for i in range(1, 16)
                     }
