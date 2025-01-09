######################################################################################################
# SUPABASE - SQL CONNECTION STRING
######################################################################################################

#BUILDING DATABASE
db_username = 'postgres.coysujcwzejrqhudorlo'
db_password = 'aSPEIFRS1357!'
db_host = 'aws-0-us-east-2.pooler.supabase.com'
db_port = '5432'
db_name = 'postgres'

#DATABASE STRING
db_url = f'postgresql+psycopg2://{db_username}:{db_password}@{db_host}:{db_port}/{db_name}?sslmode=require'

######################################################################################################
# THE ODDS API - API KEY
######################################################################################################

#API KEY
odds_api_key = 'd3e14e6a048c551fd7f42defbe227bb7'

#ODDS API BASE URL
odds_api_base_url = 'https://api.the-odds-api.com/v4/sports'
