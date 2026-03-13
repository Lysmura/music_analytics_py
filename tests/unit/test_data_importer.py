import unittest
from app import data_importer
import pandas as pd


class Test_spotify_importer(unittest.TestCase):
    """
        Test if the spotify_importer class correctly imports the data and outputs a pandas dataframe with the expected format. 
        The test will check if the output is a pandas dataframe, if it contains the expected columns, and if it raises an error when the file meeting the requirements.
    """
    def setUp(self):
        # Load test data
        self.streaming_data = data_importer.spotify_importer().data_import(data_folder="tests/data/")

    def test_error_format(self):
        # Test if the function doesn't import files with wrong format
        with self.assertRaises(ValueError):
            data_importer.spotify_importer().data_import(data_folder="tests/data/wrong_json")

    def test_error_when_no_json_files(self):
    # Test if the function raises an error when there are no json files in the directory
        with self.assertRaises(ValueError):
            data_importer.spotify_importer().data_import(data_folder="tests/data/no_json")

    def test_col_df(self):
        # Test if the output contains the expected columns and the expected number of lines
        expected_col = ["ts",  "time_played","track", "album", "artist", "token_source", "skipped"]
        extracted_col = self.streaming_data.columns.values.tolist()
        self.assertTrue(all(variable in extracted_col for variable in expected_col))
        self.assertEqual(len(self.streaming_data), 2)

    def test_type_col(self):
        # Test if types match the expected one.
        self.assertTrue(pd.api.types.is_datetime64_any_dtype(self.streaming_data["ts"]))
        

if __name__ == "__main__":
    unittest.main()
