import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

def generate_mock_data(output_dir="data", months=48):
    """
    Generates synthetic financial and operational data for testing the forecasting engine.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate Date Range
    end_date = datetime.today().replace(day=1)
    start_date = end_date - pd.DateOffset(months=months)
    dates = pd.date_range(start=start_date, end=end_date, freq='MS')
    
    # 1. Operational Drivers (Leading indicators)
    np.random.seed(42)
    
    # Website traffic: Grown over time with seasonality
    trend_traffic = np.linspace(10000, 50000, len(dates))
    seasonality = np.sin(np.arange(len(dates)) * (2 * np.pi / 12)) * 5000
    noise = np.random.normal(0, 2000, len(dates))
    website_traffic = np.clip(trend_traffic + seasonality + noise, 0, None)
    
    # Conversion Rate: Mostly stable, slight improvement
    conversion_rate = np.clip(np.random.normal(0.02, 0.002, len(dates)) + np.linspace(0, 0.005, len(dates)), 0.01, 0.05)
    
    # Customers: Derived
    customers = website_traffic * conversion_rate
    
    # Churn Rate:
    churn_rate = np.clip(np.random.normal(0.05, 0.01, len(dates)), 0.01, 0.1)
    
    # Active Users
    active_users = [customers[0]]
    for i in range(1, len(dates)):
        active_users.append(active_users[i-1] * (1 - churn_rate[i]) + customers[i])
    active_users = np.array(active_users)

    # 2. Financial Metrics (Lagging indicators mostly)
    
    # Revenue (Based on Active Users + ARPU)
    arpu = np.random.normal(50, 5, len(dates)) + np.linspace(0, 10, len(dates)) # Average Revenue Per User
    revenue = active_users * arpu
    
    # Inject an anomaly in Revenue (e.g., month 30 a big drop)
    if len(revenue) > 30:
        revenue[30] *= 0.6
    
    # Cost of Goods Sold (COGS) (Variable cost based on users + cloud infrastructure)
    cogs_per_user = np.random.normal(10, 1, len(dates))
    cogs = active_users * cogs_per_user + np.random.normal(5000, 1000, len(dates))
    
    # Payroll (Semi-variable step function)
    headcount = np.floor(np.linspace(10, 50, len(dates)))
    avg_salary_monthly = np.random.normal(8000, 200, len(dates))
    payroll = headcount * avg_salary_monthly
    
    # Marketing (Fixed base + variable based on traffic targeting)
    marketing = 5000 + (website_traffic * np.random.normal(0.5, 0.1, len(dates)))
    
    # Office / Admin (Fixed mostly)
    office = np.ones(len(dates)) * 10000 + np.random.normal(0, 500, len(dates))
    
    # Inject anomaly in Marketing (huge spike)
    if len(marketing) > 20:
        marketing[20] *= 2.5
        
    df = pd.DataFrame({
        'Date': dates,
        'Website_Traffic': website_traffic,
        'Conversion_Rate': conversion_rate,
        'New_Customers': customers,
        'Churn_Rate': churn_rate,
        'Active_Users': active_users,
        'Revenue': revenue,
        'COGS': cogs,
        'Payroll': payroll,
        'Marketing': marketing,
        'Office_Admin': office
    })
    
    # Compute Operating Profit
    df['Total_Expenses'] = df['COGS'] + df['Payroll'] + df['Marketing'] + df['Office_Admin']
    df['Operating_Profit'] = df['Revenue'] - df['Total_Expenses']
    
    # Save the file
    filepath = os.path.join(output_dir, 'mock_financial_data.csv')
    df.to_csv(filepath, index=False)
    print(f"Mock data generated successfully at {filepath}")
    print(df.head())
    
    return df

if __name__ == "__main__":
    generate_mock_data(output_dir=os.path.join(os.path.dirname(__file__), '..', 'data'))
