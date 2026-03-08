import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from main import run_engine

# --- Page Configuration ---
st.set_page_config(page_title="AI CFO Dashboard", layout="wide", page_icon="📈")

# --- Custom CSS ---
st.markdown("""
    <style>
    .main {background-color: #F8F9FA;}
    h1, h2, h3 {color: #2C3E50;}
    .reportview-container .main .block-container{padding-top: 2rem;}
    </style>
""", unsafe_allow_html=True)

# --- Data Loading ---
@st.cache_data(show_spinner="AI Engine running: Processing data, discovering drivers, and selecting AutoML algorithms...")
def load_data():
    statement_df, forecasts, scenario_results, all_alerts, commentary, original_df = run_engine()
    return statement_df, forecasts, scenario_results, all_alerts, commentary, original_df

st.title("🤖 AI CFO & Financial Forecasting Dashboard")

try:
    statement_df, forecasts, scenario_results, all_alerts, commentary, original_df = load_data()
except Exception as e:
    st.error(f"Error running pipeline: {e}")
    st.stop()

# --- Sidebar Controls ---
st.sidebar.header("Navigation & Scenarios")
view_mode = st.sidebar.radio("Select View:", ["Executive Summary", "Scenario Analysis", "Detailed Statement Data"])

scenario_type = st.sidebar.selectbox(
    "Active Scenario Overlay:",
    ["Base_Forecast"] + list(scenario_results.keys())
)

st.sidebar.markdown("---")
st.sidebar.info("The AI Engine uses Prophet and XGBoost to automatically forecast metrics based on operational drivers.")

# --- Helper logic for active dataframe ---
if scenario_type == "Base_Forecast":
    active_df = statement_df.copy()
else:
    active_df = scenario_results[scenario_type].copy()

# Ensure we have datetime for plotting
active_df['Date'] = pd.to_datetime(active_df['Date'])

# --- View 1: Executive Summary ---
if view_mode == "Executive Summary":
    st.header("Executive Summary")
    
    # KPIs
    st.subheader("Key Performance Indicators (Current vs Previous Month Actuals)")
    
    # Calculate KPIs from last two ACTUAL months
    actuals_only = statement_df[statement_df['Period_Type'] == 'Actual']
    if len(actuals_only) >= 2:
        curr_month = actuals_only.iloc[-1]
        prev_month = actuals_only.iloc[-2]
        
        col1, col2, col3, col4 = st.columns(4)
        
        def calc_delta(curr, prev):
            return f"{(curr - prev) / prev * 100:.1f}%" if prev != 0 else "0%"
            
        col1.metric("Revenue", f"${curr_month['Revenue']:,.0f}", calc_delta(curr_month['Revenue'], prev_month['Revenue']))
        col2.metric("Gross Profit", f"${curr_month['Gross_Profit']:,.0f}", calc_delta(curr_month['Gross_Profit'], prev_month['Gross_Profit']))
        col3.metric("Operating Profit", f"${curr_month['Operating_Profit']:,.0f}", calc_delta(curr_month['Operating_Profit'], prev_month['Operating_Profit']))
        
        margin_curr = curr_month['Operating_Profit'] / curr_month['Revenue'] * 100
        margin_prev = prev_month['Operating_Profit'] / prev_month['Revenue'] * 100
        col4.metric("Operating Margin", f"{margin_curr:.1f}%", f"{margin_curr - margin_prev:.1f}%")
        
    st.markdown("---")
    
    # Main Chart: Revenue & Profit
    st.subheader(f"Revenue & Operating Profit Trend ({scenario_type})")
    fig = go.Figure()
    
    # Revenue Actuals
    actuals_mask = active_df['Period_Type'] == 'Actual'
    forecast_mask = active_df['Period_Type'] == 'Forecast'
    
    fig.add_trace(go.Scatter(x=active_df[actuals_mask]['Date'], y=active_df[actuals_mask]['Revenue'], 
                             mode='lines', name='Revenue (Actual)', line=dict(color='#2980B9', width=3)))
    # Revenue Forecast
    # Splice the last actual to the first forecast for a continuous line
    splice_rev = active_df['Revenue'].copy()
    actual_indices = active_df.index[actuals_mask].tolist()
    if len(actual_indices) > 1:
        splice_rev.loc[actual_indices[:-1]] = None # keep only the last actual and the forecasts
    
    fig.add_trace(go.Scatter(x=active_df['Date'], y=splice_rev, 
                             mode='lines', name='Revenue (Forecast)', line=dict(color='#2980B9', width=3, dash='dot')))
                             
    # Operating Profit Actuals
    fig.add_trace(go.Scatter(x=active_df[actuals_mask]['Date'], y=active_df[actuals_mask]['Operating_Profit'], 
                             mode='lines', name='Op Profit (Actual)', line=dict(color='#27AE60', width=3)))
    # Operating Profit Forecast
    splice_prof = active_df['Operating_Profit'].copy()
    if len(actual_indices) > 1:
        splice_prof.loc[actual_indices[:-1]] = None
    fig.add_trace(go.Scatter(x=active_df['Date'], y=splice_prof, 
                             mode='lines', name='Op Profit (Forecast)', line=dict(color='#27AE60', width=3, dash='dot')))
                             
    fig.update_layout(hovermode="x unified", height=400, margin=dict(l=0, r=0, t=10, b=0), plot_bgcolor='white')
    st.plotly_chart(fig, use_container_width=True)
    
    # Expense Breakdown
    st.subheader("Expense Breakdown")
    fig2 = go.Figure()
    
    fig2.add_trace(go.Bar(x=active_df['Date'], y=active_df['COGS'], name='COGS', marker_color='#E74C3C'))
    fig2.add_trace(go.Bar(x=active_df['Date'], y=active_df['Payroll'], name='Payroll', marker_color='#F39C12'))
    fig2.add_trace(go.Bar(x=active_df['Date'], y=active_df['Marketing'], name='Marketing', marker_color='#8E44AD'))
    
    # Add a visual separator for forecast
    last_actual = active_df[actuals_mask]['Date'].max()
    fig2.add_vline(x=last_actual, line_width=2, line_dash="dash", line_color="gray")
    fig2.add_annotation(x=last_actual, y=1, yref="paper", text="Forecast Start", showarrow=False, xanchor="left", yanchor="bottom")
    
    fig2.update_layout(barmode='stack', hovermode="x unified", height=400, margin=dict(l=0, r=0, t=10, b=0), plot_bgcolor='white')
    st.plotly_chart(fig2, use_container_width=True)
    
    # AI Analyst Commentary and Alerts
    st.markdown("---")
    st.subheader("AI Financial Analyst Insights")
    
    c1, c2 = st.columns([2, 1])
    with c1:
        st.info("💡 **Commentary**:\n" + commentary)
        
    with c2:
        st.warning("⚠️ **Recent Risk Alerts**")
        for alert in reversed(all_alerts[-5:]): # show last 5
            icon = "🔴" if alert['Severity'] == 'High' else "🟡"
            st.markdown(f"**{icon} [{alert['Date']}] {alert['Metric']}**: {alert['Message']}")

elif view_mode == "Scenario Analysis":
    st.header("Scenario Impacts")
    st.markdown("Compare the alternative scenarios against the base forecast.")
    
    # Compare operating profit for all scenarios
    fig = go.Figure()
    
    # Base
    fig.add_trace(go.Scatter(x=statement_df['Date'], y=statement_df['Operating_Profit'], 
                             mode='lines', name='Base Forecast', line=dict(color='black', width=3)))
                             
    # Scenarios
    colors = {'Aggressive_Growth': '#27AE60', 'Cost_Reduction': '#F39C12', 'Macro_Downturn': '#C0392B'}
    for sc_name, sc_df in scenario_results.items():
        fig.add_trace(go.Scatter(x=sc_df['Date'], y=sc_df['Operating_Profit'], 
                                 mode='lines', name=sc_name, line=dict(color=colors.get(sc_name, 'blue'), dash='dot')))
                                 
    last_actual_dt = statement_df[statement_df['Period_Type'] == 'Actual']['Date'].max()
    fig.add_vline(x=last_actual_dt, line_width=2, line_dash="dash", line_color="gray")
    fig.add_annotation(x=last_actual_dt, y=1, yref="paper", text="Forecast Start", showarrow=False, xanchor="left", yanchor="bottom")
    
    fig.update_layout(title="Operating Profit Trajectories", hovermode="x unified", height=500, plot_bgcolor='white')
    st.plotly_chart(fig, use_container_width=True)

elif view_mode == "Detailed Statement Data":
    st.header(f"Financial Statement ({scenario_type})")
    st.markdown("Dynamic integration of actual historicals and AI-generated forecasts.")
    
    display_df = active_df.copy()
    display_df['Date'] = display_df['Date'].dt.strftime('%b %Y')
    
    # Format dollars
    cols_to_format = ['Revenue', 'COGS', 'Gross_Profit', 'Payroll', 'Marketing', 'Office_Admin', 'Total_Expenses', 'Operating_Profit']
    for col in cols_to_format:
        display_df[col] = display_df[col].apply(lambda x: f"${x:,.0f}")
        
    # Apply styling so that Forecast periods are visually differentiated
    def highlight_forecast(row):
        if row['Period_Type'] == 'Forecast':
            # Light green background for forecast rows to easily differentiate
            return ['background-color: rgba(39, 174, 96, 0.15)'] * len(row)
        return [''] * len(row)
        
    styled_df = display_df.style.apply(highlight_forecast, axis=1)
    
    st.dataframe(styled_df, use_container_width=True, height=600)
