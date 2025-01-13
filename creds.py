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
odds_api_key_dict = {
                     'odds_api_key_1': '10d026e635a21a5f1637f7d18f738496',
                     'odds_api_key_2': 'd3e14e6a048c551fd7f42defbe227bb7',
                     'odds_api_key_3': 'd24414ff51a2137e61e612af3b787f44',
                     }
