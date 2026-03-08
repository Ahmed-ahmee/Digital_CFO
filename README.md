# 🤖 AI Digital CFO & Financial Forecasting Engine

An end-to-end, production-ready AI financial forecasting system and scenario simulator built with Python and Streamlit.

This system acts as a **Digital CFO Assistant**, completely automating the FP&A (Financial Planning & Analysis) pipeline: from ingesting raw accounting data and discovering operational drivers using Machine Learning, to selecting optimum forecasting models and serving interactive dashboards.

## ✨ Key Features

1. **AutoML Forecasting Engine**
   - Automatically ranks and discovers non-linear financial drivers using **Random Forest Feature Importance**.
   - Evaluates and selects the best forecasting model (**XGBoost** with covariates vs. **Prophet** time-series) based on trailing historical Mean Absolute Error (MAE).
2. **Dynamic Scenario Simulation**
   - Built-in simulation engine testing structural financial shocks: *Aggressive Growth*, *Cost Reduction*, and *Macro Downturn*.
   - Dynamically recalculates derived accounting metrics (Gross Profit, Operating Profit) under stress curves.
3. **AI Financial Analyst & Risk Alerts**
   - Statistical anomaly detector scanning for margin compressions, sudden expense spikes, and trailing standard deviation breaches.
   - Summarizes anomalies into actionable natural language "Executive Commentary".
4. **Interactive Streamlit Web Dashboard**
   - A `plotly`-powered responsive web app for executives to seamlessly toggle scenario overlays and visualize exact financial run-rates.
5. **CFO-Ready Excel Automation**
   - Programmatically renders dynamic native `.xlsx` workbooks with `xlsxwriter` injected line/bar charts and conditional formatting spanning actuals and rolling forecasts.

## 🛠️ Technology Stack

- **Core & Data:** Python 3, Pandas, NumPy
- **Machine Learning & AI:** Prophet, XGBoost, Scikit-Learn
- **Web App / UI:** Streamlit, Plotly
- **Reporting:** XlsxWriter, OpenPyXL

## 🚀 Quickstart: Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Ahmed-ahmee/Digital_CFO.git
   cd Digital_CFO
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Launch the Dashboard:**
   ```bash
   streamlit run app.py
   ```
4. **(Optional) Run the headless Excel generator:**
   ```bash
   python main.py
   ```
   *(This will dump the CFO Dashboard straight into the `/reporting/` folder).*

## 🌐 Live Demo Deployment (Streamlit Community Cloud)- link: https://digitalcfo.streamlit.app/

This app is natively compatible with native **Streamlit Community Cloud** 1-click deployments:
1. Connect your GitHub account to [share.streamlit.io](https://share.streamlit.io/)
2. Click **New App** and select this repository.
3. Set the Main file path to `app.py`.
4. Click **Deploy!** The `requirements.txt` strictly handles all pip dependencies (including `xgboost` and `prophet`).

---
*Built to showcase the intersection of modern Machine Learning, Data Engineering, and Corporate Finance (FP&A).*
