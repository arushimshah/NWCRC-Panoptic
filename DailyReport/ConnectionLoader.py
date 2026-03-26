import json


class ConnectionLoader:

    #    def __init__(self):
    #    with open('../secrets.json') as secrets_file:
    #        self.connection_info = json.load(secrets_file)


    def get_connection_string(self):
        return "DRIVER={SQL Server};SERVER=NWCRC-SQL;DATABASE=PM360Db;UID=PM360User;PWD=ilove1980#;"
