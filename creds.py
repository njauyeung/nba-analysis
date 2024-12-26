######################################################################################################
# RENDER - SQL CONNECTION STRING
######################################################################################################

#BUILDING DATABASE
db_username = 'analyst_user'
db_password = '681sRTLc0VripIn73j5qvC5xbZQoo9iM'
db_host = 'dpg-ctm9q523esus739nt8ig-a'
db_port = '5432'
db_name = 'analyst'

#DATABASE STRING
db_url = f'postgresql://{db_username}:{db_password}@{db_host}:{db_port}/{db_name}'
