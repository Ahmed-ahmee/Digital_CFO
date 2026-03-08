import pandas as pd
import logging

logger = logging.getLogger(__name__)

class DataProcessor:
    """
    Cleans, normalizes, and structures data before it goes to the Driver Engine.
    """
    def __init__(self):
        pass

    def clean_financial_data(self, df: pd.DataFrame, date_col: str = 'Date') -> pd.DataFrame:
        """
        Cleans the dataframe by handling missing values, converting date types, 
        and sorting.
        """
        logger.info("Cleaning financial data...")
        df_cleaned = df.copy()

        # Convert date column to datetime
        if date_col in df_cleaned.columns:
            df_cleaned[date_col] = pd.to_datetime(df_cleaned[date_col])
            df_cleaned = df_cleaned.sort_values(by=date_col).reset_index(drop=True)
            logger.info(f"Sorted data by {date_col}.")
        else:
            logger.warning(f"Date column '{date_col}' not found in data.")

        # Impute missing values
        missing_count = df_cleaned.isna().sum().sum()
        if missing_count > 0:
            logger.info(f"Found {missing_count} missing values. Filling with linear interpolation.")
            df_cleaned.interpolate(method='linear', limit_direction='both', inplace=True)
        
        # Ensure numeric columns are floats
        numeric_cols = df_cleaned.select_dtypes(include=['object']).columns
        for col in numeric_cols:
            if col != date_col:
                try:
                    df_cleaned[col] = pd.to_numeric(df_cleaned[col].str.replace(',', ''), errors='coerce')
                except Exception as e:
                    pass

        # Fill any remaining NaNs after coerce
        df_cleaned.fillna(0, inplace=True)
        return df_cleaned
