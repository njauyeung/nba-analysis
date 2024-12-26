######################################################################################################
# RENDER - SQL CONNECTION STRING
######################################################################################################

#BUILDING DATABASE
db_username = 'postgres'
db_password = 'aSPEIFRS1357!'
db_host = 'db.coysujcwzejrqhudorlo.supabase.co'
db_port = '5432'
db_name = 'postgres'

#DATABASE STRING
db_url = f'postgresql+psycopg2://{db_username}:{db_password}@{db_host}:{db_port}/{db_name}?sslmode=require'
