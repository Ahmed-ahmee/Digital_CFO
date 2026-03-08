import logging
import os
import pandas as pd
from datetime import datetime
from data.ingestion import DataIngestion
from data.processing import DataProcessor
from drivers.intelligence import DriverIntelligenceEngine
from models.forecaster import ForecastEngine
from scenarios.simulator import ScenarioSimulator
from alerts.risk_engine import RiskEngine
from reporting.excel_generator import ExcelReportGenerator

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("DigitalCFO")

def run_engine():
    logger.info("Initializing AI Financial Forecasting Engine Pipeline...")
    
    # 1. Ingestion
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, 'data')
    ingestor = DataIngestion(data_dir)
    
    csv_file = 'mock_financial_data.csv'
    if not os.path.exists(os.path.join(data_dir, csv_file)):
        from data.mock_generator import generate_mock_data
        generate_mock_data(data_dir)
        
    raw_df = ingestor.load_csv(csv_file)
    
    # 2. Processing
    processor = DataProcessor()
    df = processor.clean_financial_data(raw_df, date_col='Date')
    
    # 3. Driver Discovery
    driver_engine = DriverIntelligenceEngine()
    
    target_to_forecast = ['Revenue', 'COGS', 'Payroll', 'Marketing']
    forecasts = {}
    
    forecaster = ForecastEngine()
    
    # 4. Forecast Engine (AI select best model)
    for target in target_to_forecast:
        # Avoid data leakage by dropping lagging/other financial metrics from driver search
        drop_cols = [c for c in df.columns if c in ['Total_Expenses', 'Operating_Profit', 'Revenue'] and c != target]
        
        # Rank drivers
        top_drivers = driver_engine.get_top_drivers(df, target_col=target, top_n=3, drop_cols=drop_cols)
        logger.info(f"Target: {target} | Top Discovered Drivers: {top_drivers}")
        
        # Forecast
        forecast_df, best_model = forecaster.select_best_model(df, target_col=target, driver_cols=top_drivers, date_col='Date', periods=12)
        forecasts[target] = (forecast_df, best_model)
        
    # Combine forecasts to base dataframe for scenarios
    # Consolidate Actuals and Forecasts into a unified Financial Statement timeline
    last_actual_date = df['Date'].max()
    future_dates = pd.date_range(start=last_actual_date + pd.DateOffset(months=1), periods=12, freq='MS')
    all_dates = list(df['Date']) + list(future_dates)
    
    # Initialize the statement dataframe
    statement_df = pd.DataFrame({'Date': all_dates})
    
    # Function to blend actuals and forecasts
    def blend_series(actual_series, forecast_df, target_name):
        actuals = actual_series.tolist()
        # Find future forecasts
        future_mask = forecast_df['Date'] > last_actual_date
        future_forecasts = forecast_df.loc[future_mask, f'{target_name}_Forecast'].tolist() if not forecast_df.empty else [0] * 12
        # If there are missing future periods, pad with zeros or last value (for safety)
        if len(future_forecasts) < 12:
            future_forecasts += [future_forecasts[-1] if future_forecasts else 0] * (12 - len(future_forecasts))
        return actuals + future_forecasts[:12]

    statement_df['Revenue'] = blend_series(df['Revenue'], forecasts['Revenue'][0], 'Revenue')
    statement_df['COGS'] = blend_series(df['COGS'], forecasts['COGS'][0], 'COGS')
    statement_df['Payroll'] = blend_series(df['Payroll'], forecasts['Payroll'][0], 'Payroll')
    statement_df['Marketing'] = blend_series(df['Marketing'], forecasts['Marketing'][0], 'Marketing')
    
    # Office Admin (assuming flat forward for simplicity)
    recent_office = df['Office_Admin'].iloc[-1]
    statement_df['Office_Admin'] = df['Office_Admin'].tolist() + [recent_office] * 12
    
    # Derived Metrics
    statement_df['Gross_Profit'] = statement_df['Revenue'] - statement_df['COGS']
    statement_df['Total_Expenses'] = statement_df['COGS'] + statement_df['Payroll'] + statement_df['Marketing'] + statement_df['Office_Admin']
    statement_df['Operating_Profit'] = statement_df['Revenue'] - statement_df['Total_Expenses']
    
    # Mark period type
    statement_df['Period_Type'] = ['Actual'] * len(df) + ['Forecast'] * 12

    # Scenarios can now run on the future periods of the statement_df
    simulator = ScenarioSimulator()
    scenario_results = simulator.run_scenarios(statement_df, date_col='Date')
    
    # 6. Risk Engine
    risk_engine = RiskEngine()
    all_alerts = []
    for target in target_to_forecast:
        alerts = risk_engine.detect_anomalies(df, target_col=target)
        all_alerts.extend(alerts)
        
    commentary = risk_engine.generate_commentary(basic_stats={}, anomalies=all_alerts)
    
    return statement_df, forecasts, scenario_results, all_alerts, commentary, df

def main():
    statement_df, forecasts, scenario_results, all_alerts, commentary, df = run_engine()
    
    # 7. Reporting
    base_dir = os.path.dirname(os.path.abspath(__file__))
    report_gen = ExcelReportGenerator(output_dir=os.path.join(base_dir, 'reporting'))
    report_gen.generate_dashboard(
        statement_df=statement_df,
        scenarios=scenario_results, 
        alerts=all_alerts, 
        commentary=commentary,
        filename=f"CFO_Dashboard_{datetime.today().strftime('%Y%m')}.xlsx"
    )
    
    logger.info("Pipeline Execution Completed Successfully.")

if __name__ == "__main__":
    main()
