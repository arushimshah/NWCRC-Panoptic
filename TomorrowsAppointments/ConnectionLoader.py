import json


class ConnectionLoader:

    def __init__(self):
        with open('../secrets.json') as secrets_file:
            self.connection_info = json.load(secrets_file)


    def get_connection_string(self):
        return self.connection_info.get('CONNECTION_STRING')
    
    