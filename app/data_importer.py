from abc import ABC, abstractmethod
import pandas as pd
import os

class data_importer(ABC):

    @abstractmethod
    def data_import(self):
        pass


class spotify_importer(data_importer):
    def __init__(self):
        self.expected_columns = ["ts", "master_metadata_track_name", "master_metadata_album_artist_name", "master_metadata_album_album_name", "spotify_track_uri", "skipped", "ms_played"]

    def data_import(self, data_folder = "data/"):
        """
        Import data from spotify from a given storage, and output a panda data frame.

        :param data_folder: default "data/", folder where the spotify data is stored
        :return: returns the source, and a pandas dataframe containing the tracks played, related metadata, timestamp, and spotify url.
        """ 
        # Fetch all json files in the directory, import, check format, and append to a list
        dataframes = []
        for filename in os.listdir(data_folder):

            if filename.endswith(".json"): # Check if the file is a json file, if not skip it
                streaming_data = pd.read_json(os.path.join(data_folder, filename))
            else:
                print(f"File {filename} is not a json file, skipping it.")
                continue

            if all(col in streaming_data.columns.values.tolist() for col in self.expected_columns): # Check if the dataframe contains the expected columns, if not skip it
                streaming_data = streaming_data.dropna(subset=["master_metadata_track_name"]) # Filter out plays that weren't music
                streaming_data = streaming_data[self.expected_columns] # Keep only the expected columns
                dataframes.append(streaming_data)
            else:
                print(f"File {filename} does not match spotify format, skipping it.")
                continue
        
        # Formating of the output
        if len(dataframes) > 1:
            streaming_data = pd.concat(dataframes, ignore_index=True)
            print(f"Data imported successfully from spotify from {len(dataframes)} sources.")
        elif len(dataframes) == 1:
            streaming_data = dataframes[0]
            print(f"Data imported successfully from spotify from 1 source.")
        else:
            raise ValueError("No json files found in the directory, or no file matching spotify format found in the directory.")
        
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