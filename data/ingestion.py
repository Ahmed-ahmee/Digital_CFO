import pandas as pd
import logging
import os

logger = logging.getLogger(__name__)

class DataIngestion:
    """
    Handles reading raw data (e.g., CSV, Excel) and basic validation.
    """
    def __init__(self, data_path: str):
        self.data_path = data_path

    def load_csv(self, filename: str) -> pd.DataFrame:
        """Loads a CSV file into a pandas DataFrame."""
        file_path = os.path.join(self.data_path, filename)
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            raise FileNotFoundError(f"File not found: {file_path}")
        
        logger.info(f"Loading data from {file_path}")
        df = pd.read_csv(file_path)
        return df

    def load_excel(self, filename: str, sheet_name=0) -> pd.DataFrame:
        """Loads an Excel file into a pandas DataFrame."""
        file_path = os.path.join(self.data_path, filename)
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            raise FileNotFoundError(f"File not found: {file_path}")
        
        logger.info(f"Loading data from {file_path}, sheet: {sheet_name}")
        df = pd.read_excel(file_path, sheet_name=sheet_name)
        return df
