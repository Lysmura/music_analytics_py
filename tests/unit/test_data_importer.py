import unittest
import pandas as pd
from PyBlyss import data_importer


class TestSpotifyImporter(unittest.TestCase):
    """
        Test if the spotifyImporter class correctly imports the data and outputs a 
            pandas dataframewith the expected format. 
        The test will check if the output is a pandas dataframe, if it contains the expected columns 
            and if it raises an error when the file meeting the requirements.
    """
    @classmethod
    def setUp(self):
    # Load test data
        self.streaming_data = data_importer.SpotifyImporter().data_import(data_folder="tests/data/")

    def test_error_format(self):
    # Test if the function doesn't import files with wrong format
        with self.assertRaises(ValueError):
            data_importer.SpotifyImporter().data_import(data_folder="tests/data/wrong_json")

    def test_error_files(self):
    # Test if the function raises an error when there are no json files in the directory
        with self.assertRaises(ValueError):
            data_importer.SpotifyImporter().data_import(data_folder="tests/data/no_json")

    def test_col_df(self):
    # Test if the output contains the expected columns and the expected number of lines
        expected_col = ["ts",  "time_played","track", "album", "artist", "token_source", "skipped"]
        extracted_col = self.streaming_data.columns.values.tolist()
        self.assertTrue(all(variable in extracted_col for variable in expected_col))
        self.assertEqual(len(self.streaming_data), 2)

    def test_type_col(self):
        # Test if types match the expected one.
        self.assertTrue(pd.api.types.is_datetime64_any_dtype(self.streaming_data["ts"]))
        self.assertTrue(all(pd.api.types.is_string_dtype(self.streaming_data[col]) for col in ["track", "album", "artist", "token_source"]))
        self.assertTrue(pd.api.types.is_integer_dtype(self.streaming_data["time_played"]))

if __name__ == "__main__":
    unittest.main()
