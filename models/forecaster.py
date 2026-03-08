import pandas as pd
import numpy as np
from prophet import Prophet
import xgboost as xgb
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split
import logging
from typing import Dict, Any, Tuple

logger = logging.getLogger(__name__)

class ForecastEngine:
    """
    Trains models (Prophet for time series, XGBoost with driver covariates)
    and selects the best one based on historical MAE.
    Generates rolling forecasts.
    """
    def __init__(self):
        pass

    def run_prophet(self, df: pd.DataFrame, target_col: str, date_col: str, periods: int) -> pd.DataFrame:
        """Runs Facebook Prophet (univariate time series)."""
        prophet_df = df[[date_col, target_col]].rename(columns={date_col: 'ds', target_col: 'y'})
        model = Prophet(yearly_seasonality=True, weekly_seasonality=False, daily_seasonality=False)
        model.fit(prophet_df)
        
        future = model.make_future_dataframe(periods=periods, freq='MS')
        forecast = model.predict(future)
        return forecast[['ds', 'yhat']].rename(columns={'ds': date_col, 'yhat': f'{target_col}_Prophet_Forecast'})

    def run_xgboost(self, df: pd.DataFrame, target_col: str, driver_cols: list, date_col: str, periods: int) -> pd.DataFrame:
        """Runs XGBoost using historical drivers as features."""
        if not driver_cols:
            logger.warning("No drivers provided for XGBoost. Falling back to simple trend.")
            return self._fallback_forecast(df, target_col, date_col, periods, "XGBoost")

        X = df[driver_cols].fillna(0)
        y = df[target_col].fillna(0)

        model = xgb.XGBRegressor(objective='reg:squarederror', n_estimators=100, max_depth=3)
        model.fit(X, y)
        
        # Naive driver forecasting for the future periods: copy the latest driver values or average
        # In a real scenario, you'd forecast the drivers first (vector autoregression, etc.)
        last_drivers = X.iloc[-1:].values
        
        # Simple simulation: assume drivers grow slightly by historical trend or stay flat. Let's keep them flat for now.
        future_drivers = np.repeat(last_drivers, periods, axis=0)
        future_preds = model.predict(future_drivers)
        
        # Create dates
        last_date = df[date_col].max()
        future_dates = pd.date_range(start=last_date + pd.DateOffset(months=1), periods=periods, freq='MS')
        
        future_df = pd.DataFrame({
            date_col: future_dates,
            f'{target_col}_XGBoost_Forecast': future_preds
        })
        
        # Combine historical with future to match prophet output structure
        hist_df = df[[date_col]].copy()
        hist_df[f'{target_col}_XGBoost_Forecast'] = model.predict(X)
        
        return pd.concat([hist_df, future_df], ignore_index=True)
        
    def _fallback_forecast(self, df: pd.DataFrame, target_col: str, date_col: str, periods: int, name: str) -> pd.DataFrame:
        """Naive average or trend forecast."""
        recent_avg = df[target_col].tail(6).mean()
        
        last_date = df[date_col].max()
        future_dates = pd.date_range(start=last_date + pd.DateOffset(months=1), periods=periods, freq='MS')
        
        future_df = pd.DataFrame({
            date_col: future_dates,
            f'{target_col}_{name}_Forecast': np.repeat(recent_avg, periods)
        })
        
        hist_df = df[[date_col]].copy()
        hist_df[f'{target_col}_{name}_Forecast'] = df[target_col].values
        
        return pd.concat([hist_df, future_df], ignore_index=True)

    def select_best_model(self, df: pd.DataFrame, target_col: str, driver_cols: list, date_col: str, periods: int = 12) -> Tuple[pd.DataFrame, str]:
        """
        Runs both Prophet and XGBoost, evaluates them on an in-sample validation set (last 6 months),
        and returns the best forecast for the future periods.
        """
        logger.info(f"Selecting best model for {target_col}...")
        
        if len(df) < 12:
            logger.error("Not enough data to run forecasting.")
            return pd.DataFrame(), "None"
            
        train_df = df.iloc[:-6]
        val_df = df.iloc[-6:]
        
        # Evaluate Prophet
        prophet_val = self.run_prophet(train_df, target_col, date_col, periods=6)
        prophet_merged = pd.merge(val_df[[date_col, target_col]], prophet_val, on=date_col, how='inner')
        prophet_mae = mean_absolute_error(prophet_merged[target_col], prophet_merged[f'{target_col}_Prophet_Forecast'])
        
        # Evaluate XGBoost
        xgb_val = self.run_xgboost(train_df, target_col, driver_cols, date_col, periods=6)
        xgb_merged = pd.merge(val_df[[date_col, target_col]], xgb_val, on=date_col, how='inner')
        xgb_mae = mean_absolute_error(xgb_merged[target_col], xgb_merged[f'{target_col}_XGBoost_Forecast'])
        
        logger.info(f"MAE Validation for {target_col} | Prophet: {prophet_mae:.2f} | XGBoost: {xgb_mae:.2f}")
        
        # Retrain best model on ALL data and project forward
        if prophet_mae < xgb_mae:
            logger.info(f"Selected Prophet for {target_col}")
            forecast = self.run_prophet(df, target_col, date_col, periods)
            best_model = "Prophet"
            forecast.rename(columns={f'{target_col}_Prophet_Forecast': f'{target_col}_Forecast'}, inplace=True)
        else:
            logger.info(f"Selected XGBoost for {target_col}")
            forecast = self.run_xgboost(df, target_col, driver_cols, date_col, periods)
            best_model = "XGBoost"
            forecast.rename(columns={f'{target_col}_XGBoost_Forecast': f'{target_col}_Forecast'}, inplace=True)
            
        return forecast, best_model
