from abc import ABC, abstractmethod
from os import listdir, path, remove
from json import load, JSONDecodeError, dump, dumps
from urllib import response 
import time
from requests_cache import CachedSession
from datetime import datetime
from PyBlyss.utils import input_credentials
import pandas as pd
from . import __version__

class DataImporter(ABC):

    @abstractmethod
    def data_import(self):
        pass


class SpotifyImporter(DataImporter):
    def __init__(self):
        self.expected_col = ['ts', 'master_metadata_track_name', 'master_metadata_album_artist_name', 'master_metadata_album_album_name', 'spotify_track_uri', 'skipped', 'ms_played']

    def data_import(self, data_folder = 'data/'):
        '''
        Import data from Spotify from a given storage, and output a panda data frame.

        :param data_folder: default 'data/', folder where the spotify data is stored
        :return: returns the source, and a pandas dataframe containing the tracks played, related metadata, timestamp, and spotify url.
        '''
        # Fetch all json files in the directory, import, check format, and append to a list
        dataframes = []
        for filename in listdir(data_folder):

            if filename.endswith('.json'): # Check if the file is a json file, if not skip it
                streaming_data = pd.read_json(path.join(data_folder, filename))
            else:
                print(f'File {filename} is not a json file, skipping it.')
                continue

            if all(col in streaming_data.columns.values.tolist() for col in self.expected_col): # Check if the dataframe contains the expected columns, if not skip it
                streaming_data = streaming_data.dropna(subset=['master_metadata_track_name']) # Filter out plays that weren't music
                streaming_data = streaming_data[self.expected_col] # Keep only the expected columns
                dataframes.append(streaming_data)
            else:
                print(f'File {filename} does not match spotify format, skipping it.')
                continue

        # Formating of the output
        if len(dataframes) > 1:
            streaming_data = pd.concat(dataframes, ignore_index=True)
            print(f'Data imported successfully from spotify from {len(dataframes)} sources.')
        elif len(dataframes) == 1:
            streaming_data = dataframes[0]
            print('Data imported successfully from spotify from 1 source.')
        else:
            raise ValueError(
                'No json files found in the directory, or no file matching spotify format found in the directory. \n \
                    Please check if you provided the right path, and if the files match Spotify format.'
                )

        streaming_data.rename(columns =
                              {'master_metadata_track_name': 'track',
                               'master_metadata_album_album_name': 'album',
                               'master_metadata_album_artist_name': 'artist',
                               'spotify_track_uri': 'token_source',
                               'ms_played': 'time_played',}, 
                               inplace = True
                               )
        streaming_data['ts'] = pd.to_datetime(streaming_data['ts'])

        return streaming_data

'''
codes for last.fm API, following https://www.last.fm/api/errorcodes
INVALID_SERVICE = (2, 'Invalid service - This service does not exist')
INVALID_METHOD = (3, 'Invalid Method - No method with that name in this package')
AUTHENTICATION_FAILED = (4, 'Authentication Failed - You do not have permissions to access the service')
INVALID_FORMAT = (5, 'Invalid format - This service doesn't exist in that format')
INVALID_PARAMETERS = (6, 'Invalid parameters - Your request is missing a required parameter')
INVALID_RESOURCE = (7, 'Invalid resource specified')
OPERATION_FAILED = (8, 'Operation failed - Something else went wrong')
INVALID_SESSION_KEY = (9, 'Invalid session key - Please re-authenticate')
INVALID_API_KEY = (10, 'Invalid API key - You must be granted a valid key by last.fm')
SERVICE_OFFLINE = (11, 'Service Offline - This service is temporarily offline. Try again later.')
INVALID_METHOD_SIGNATURE = (13, 'Invalid method signature supplied')
TEMPORARY_ERROR = (16, 'The service is temporarily unavailable, please try again.')
SUSPENDED_API_KEY = (26, 'API Key Suspended - This application is not allowed to make requests to the web services')
RATE_LIMIT_EXCEEDED = (29, 'Rate Limit Exceded - Your IP has made too many requests in a short period, exceeding our API guidelines')
'''

class LastFMImporter(DataImporter):
    '''
    Import data from last.fm using the API, and output a panda data frame.
    Requires the user to request an API account on the last.fm website: 
    https://www.last.fm/api/account/create

    :attribute credentials_api: dict with api credentials.
  
    :method _get_credentials_api: prompt user for their API credentials, or load saved ones.
    :method _request_api: return API call as a list
    :method _parse_api: parse the data obtained from the API, and output a pandas dataframe.
    :method data_import: import the data from last.fm combining previous methods to pass it to DataStructure.
    '''
    def __init__(self):
        self.credentials_api = None

    def _get_credentials_api(self, invalid_credentials: bool = False ):
        '''
        Retrieve API credentials stored locally, or prompt user to input them

        :argument invalid_credentials : bool allow later call back to the function in case of errors
        '''
        if invalid_credentials:
            print('[!] Invalid API credentials provided. Please enter them again.')
            remove('api_credentials.json')

            input_credentials()

        while True:
            try:
                # Try to load credentials, if error file doesn't exist or not valid
                with open('api_credentials.json', 'r', encoding='utf8') as credentials_file:
                    temp_credentials = load(credentials_file)
                # Retrieve only the required credentials, security against tempering 
                credentials_api = {'username': temp_credentials['username'],
                                #'password': temp_credentials['password'],
                                'api_key': temp_credentials['api_key'],
                                'secret': temp_credentials['secret']}

            # If wrong key (empty credentials), no file, or wrong format
            # Prompt user to input credentials again
            except (FileNotFoundError, JSONDecodeError, KeyError):
                print('[!] No API keys found \n \
                    please request a key from last.fm \n \
                    https://www.last.fm/api/account/create\n \
                    Please input your last.fm credentials :')

                input_credentials()

            else:
                break

        print(f'API credentials loaded successfully.\n \
            with the following information : \n \
            username : {credentials_api['username']} \n \
            api_key : {credentials_api['api_key']} \n \
            secret : {credentials_api['secret']}')

        self.credentials_api = credentials_api

    def _request_api(self):
        '''
        Return the requested data from the API as a list of JSON
        Return False if the request as an error.
        '''
        # Request a range to retrieve data from
        while True:
            print('Enter the date range you wish to retrieve data from at the format DD-MM-YYYY (e.g. 25-11-2024) :')
            date_from = str(input('From :'))
            date_to = str(input('To :'))

            try:
                date_from = datetime.strptime(date_from, '%d-%m-%Y')
                date_to = datetime.strptime(date_to, '%d-%m-%Y')
            except ValueError:
                print('Please enter a suitable date.')
            else:
                if date_to> datetime.today() or date_from > date_to:
                    print('The date entered is outside the range of dates available.\n \
                        Please enter a suitable date.')
                    continue
                else:
                    break

        if date_to > datetime.today():
            date_to = int(datetime.today().timestamp())
        else:
            date_to = int(date_to.timestamp() + 86399)
        date_from = int(date_from.timestamp())

        #Payload for the API request
        headers = {
            'Content-type': 'application/x-www-form-urlencoded',
            'Accept-Charset': 'utf-8',
            'User-Agent': f'PyBlyss/{__version__} '}
        url = 'https://ws.audioscrobbler.com/2.0/'
        sleep = 0.2

        payload = {}
        payload['method'] = 'user.getrecenttracks'
        payload['user'] = self.credentials_api['username']
        payload['api_key'] = self.credentials_api['api_key']
        payload['format'] = 'json'
        payload['limit'] = '200'
        payload['page'] = '1'
        payload['from'] = date_from
        payload['to'] = date_to # Add 23h 59m 59s to the end date to include the whole day)

        responses = []
        total_pages = 1
        session = CachedSession('lastfm_cache', backend='sqlite')

        while int(payload['page']) <= total_pages:
            response = session.get(url, headers=headers, params=payload, timeout=10)
            responses.append(response)
            if payload['page'] == '1':
                total_pages = int(response.json()['recenttracks']['@attr']['totalPages'])

            # Ask user if they want to continue with the amount of data to retrieve
            while True and payload['page'] == '1':
                user_input = input(f'[!]{total_pages} to retrieve\n\
                                   Estimated time : {round(total_pages*(sleep + 0.1)/60)} minute(s). \n\
                                   Do you want to continue? (yes/no): ')
                if user_input.lower() in ['yes', 'y']:
                    print('Continuing...')
                    break
                elif user_input.lower() in ['no', 'n']:
                    print('Exiting...')
                    break
                else:
                    print('Invalid input. Please enter yes/no.')

            if user_input.lower() in ['no', 'n']:
                break

            print(f'{payload['page']}/{total_pages} pages retrieved.')
            payload['page'] = str(int(payload['page']) + 1)

            if not response.from_cache:
                time.sleep(sleep)

            if response.status_code != 200:
                print(response.text)
                responses = False
                break

        return responses

    def _parse_api(self, responses):
        """
        Parse data from last.fm API outputting a pandas dataframe pre-formatted.

        :argument responses: list of JSON responses obtained from the API
        :return: pandas dataframe containing the tracks played, related metadata, timestamp, and source.
        """
        # Isolate and concatenate each sub-frame containing the track info
        list_df = [pd.DataFrame(r.json()['recenttracks']['track']) for r in responses]
        streaming_data = pd.concat(list_df)
        print(streaming_data.dtypes)

        #Remove unused columns, rename, and format ts to timestamp
        streaming_data['artist'] = streaming_data['artist'].apply(lambda x: x['#text'])
        streaming_data['album'] = streaming_data['album'].apply(lambda x: x['#text'])
        streaming_data['date'] = streaming_data['date'].apply(lambda x: x['uts'])
        streaming_data = streaming_data.drop(['image', 'streamable'], axis=1)
        streaming_data.rename(columns =
                              {'name': 'track',
                               'date': 'ts',
                               'mbid': 'token_source',
                               },
                               inplace = True
                               )
        streaming_data = streaming_data.astype({'artist': 'string', 
                                                'album': 'string', 
                                                'track': 'string', 
                                                'token_source': 'string',
                                                'url': 'string',
                                                'ts': 'int'})
        streaming_data['ts'] = pd.to_datetime(streaming_data['ts'])
        print(streaming_data.dtypes)

        return streaming_data

    def data_import(self):
        """
        Retrieve credentials for the last.fm API, request the data, and return a dataframe.

        :return: pandas dataframe containing the tracks played, related metadata, timestamp, and source.
        """
        while True:
            self._get_credentials_api()
            responses = self._request_api()
            if responses is not False:
                break
        streaming_data = self._parse_api(responses)

        return streaming_data