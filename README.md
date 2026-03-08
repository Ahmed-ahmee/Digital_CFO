# AI Financial Forecasting Engine

An automated, AI-powered system designed to ingest financial and operational data, discover key drivers, and generate rolling forecasts, scenario analyses, and CFO-ready Excel dashboards.

## Overview
This system acts as a digital CFO assistant. It uses statistical and machine learning models (ARIMA, Prophet, XGBoost) to forecast financial metrics (revenue, expenses) based on automatically discovered operational drivers. The output is a highly formatted Excel file with dashboards, anomaly alerts, and natural language insights.

## Features
- **Data Ingestion**: Processes GL records, revenue metrics, and operational drivers.
- **Driver Discovery**: Uses AI to automatically correlate trailing operational metrics to financial outputs.
- **AutoML Forecast**: Automatically selects the best model per metric.
- **Scenario Engine**: Simulates base, aggressive, and cost-reduction cases.
- **Risk Alerts**: Highlights anomalies in revenue and costs.
- **Excel Automation**: Generates a professional multi-tab dashboard.

## Installation
```bash
pip install -r requirements.txt
```

## Running
```bash
# To test with mock data:
python data/mock_generator.py
python main.py
```
