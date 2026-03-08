import pandas as pd
import numpy as np
import logging
from sklearn.ensemble import RandomForestRegressor
from scipy.stats import pearsonr

logger = logging.getLogger(__name__)

class DriverIntelligenceEngine:
    """
    Finds correlations between operational metrics and financial outcomes.
    Ranks drivers by sensitivity/impact using Random Forest feature importances.
    """
    def __init__(self):
        pass

    def discover_correlations(self, df: pd.DataFrame, target_col: str, drop_cols: list = None) -> pd.DataFrame:
        """
        Discovers linear correlations between all features and the target column.
        """
        logger.info(f"Discovering linear correlations with {target_col}...")
        
        if target_col not in df.columns:
            logger.error(f"Target column '{target_col}' not found.")
            return pd.DataFrame()
            
        features = df.select_dtypes(include=[np.number]).columns.tolist()
        if drop_cols:
            features = [f for f in features if f not in drop_cols]
            
        if target_col in features:
            features.remove(target_col)

        correlations = []
        for feature in features:
            # Drop NaNs just in case for pearsonr
            temp_df = df[[feature, target_col]].dropna()
            if len(temp_df) > 1:
                corr, p_value = pearsonr(temp_df[feature], temp_df[target_col])
                correlations.append({
                    'Driver': feature,
                    'Correlation': corr,
                    'P_Value': p_value,
                    'Absolute_Correlation': abs(corr)
                })
                
        corr_df = pd.DataFrame(correlations).sort_values(by='Absolute_Correlation', ascending=False)
        return corr_df

    def rank_drivers_sensitivity(self, df: pd.DataFrame, target_col: str, drop_cols: list = None) -> pd.DataFrame:
        """
        Ranks drivers by their non-linear impact using a Random Forest Regressor.
        """
        logger.info(f"Ranking drivers by sensitivity for {target_col} using Random Forest...")
        
        if target_col not in df.columns:
            logger.error(f"Target column '{target_col}' not found.")
            return pd.DataFrame()

        # Prepare data
        features = df.select_dtypes(include=[np.number]).columns.tolist()
        if drop_cols:
             features = [f for f in features if f not in drop_cols]
             
        if target_col in features:
            features.remove(target_col)
            
        X = df[features].fillna(0)
        y = df[target_col].fillna(0)

        # Train model
        model = RandomForestRegressor(n_estimators=100, random_state=42)
        model.fit(X, y)

        # Extract importances
        importances = pd.DataFrame({
            'Driver': features,
            'Importance': model.feature_importances_
        }).sort_values(by='Importance', ascending=False)
        
        return importances

    def get_top_drivers(self, df: pd.DataFrame, target_col: str, top_n: int = 3, drop_cols: list = None) -> list:
        """
        Convenience function to get the top N drivers based on Random Forest importance.
        """
        ranked_drivers = self.rank_drivers_sensitivity(df, target_col, drop_cols=drop_cols)
        if ranked_drivers.empty:
            return []
        return ranked_drivers.head(top_n)['Driver'].tolist()
