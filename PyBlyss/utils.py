from json import dump

def input_credentials():
    '''
    Prompt user to input API credentials, and store them as a JSON locally.
    '''
    username = input('Enter your username: ')
    #password = input('Enter your password: ')
    api_key = input('Enter your API key: ')
    secret = input('Enter your API secret: ')

    credentials_api = {'username': username, 
                        #'password': password, 
                        'api_key': api_key,
                        'secret': secret}

    #Store credentials locally in JSON
    with open('api_credentials.json', 'w', encoding='utf8') as credentials_file:
        dump(credentials_api, credentials_file, indent=4)

'''
from hashlib import md5
def _get_token(self):

        Not used by current version but required for future plans.
        Get token from last.fm, write both token and signature to credentials_api.
        Signature following https://www.last.fm/api/desktopauth section 6.

        api_sig = self.credentials_api['api_sig'] = md5(bytes(
        f'api_key{self.credentials_api['api_key']}'
        f'methodauth.getToken{self.credentials_api['secret']}',
        encoding='utf8')).hexdigest()
        self.credentials_api['api_sig'] = api_sig
'''