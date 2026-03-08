import pandas as pd
import logging
import os

logger = logging.getLogger(__name__)

class ExcelReportGenerator:
    """
    Handles creating the CFO-ready Excel dashboards with pandas and xlsxwriter.
    """
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_dashboard(self, statement_df: pd.DataFrame, scenarios: dict, alerts: list, commentary: str, filename: str = "CFO_Dashboard.xlsx"):
        """
        Creates a multi-tab Excel workbook with Financial Statements, interactive charts, and formatting.
        """
        filepath = os.path.join(self.output_dir, filename)
        logger.info(f"Generating CFO Dashboard at {filepath}...")
        
        with pd.ExcelWriter(filepath, engine='xlsxwriter') as writer:
            workbook = writer.book
            
            # Formats
            title_format = workbook.add_format({'bold': True, 'size': 18, 'font_color': '#2C3E50'})
            header_format = workbook.add_format({
                'bold': True, 'text_wrap': True, 'valign': 'top', 'align': 'center',
                'fg_color': '#34495E', 'font_color': 'white', 'border': 1
            })
            forecast_header_format = workbook.add_format({
                'bold': True, 'text_wrap': True, 'valign': 'top', 'align': 'center',
                'fg_color': '#16A085', 'font_color': 'white', 'border': 1
            })
            metric_format = workbook.add_format({'bold': True, 'border': 1, 'bg_color': '#F2F4F4'})
            currency_format = workbook.add_format({'num_format': '$#,##0', 'border': 1})
            forecast_currency_format = workbook.add_format({'num_format': '$#,##0', 'border': 1, 'bg_color': '#E8F8F5'})
            high_risk_format = workbook.add_format({'bg_color': '#FADBD8', 'font_color': '#943126', 'border': 1})
            med_risk_format = workbook.add_format({'bg_color': '#FCF3CF', 'font_color': '#9A7D0A', 'border': 1})

            # Create Financial Statement View (Transpose: Metrics as Rows, Dates as Columns)
            statement_t = statement_df.copy()
            statement_t['Date_Str'] = statement_t['Date'].dt.strftime('%b %Y')
            
            # Pivot manually
            metrics = ['Revenue', 'COGS', 'Gross_Profit', 'Payroll', 'Marketing', 'Office_Admin', 'Total_Expenses', 'Operating_Profit']
            
            # 1. Executive Summary & Interactive Charts Tab
            dashboard_ws = workbook.add_worksheet('Dashboard')
            dashboard_ws.hide_gridlines(2)
            dashboard_ws.write('B2', 'Financial Forecasting Dashboard', title_format)
            
            # Note: We'll put the charts on the Dashboard sheet, reading from the Statement sheet.
            
            # 2. Dynamic Financial Statements Tab
            stmt_ws = workbook.add_worksheet('Financial_Statement')
            stmt_ws.hide_gridlines(2)
            stmt_ws.freeze_panes(1, 1) # Freeze header row and metric col
            
            # Write Headers
            stmt_ws.write(0, 0, 'Metric', header_format)
            for i, row in statement_t.iterrows():
                fmt = forecast_header_format if row['Period_Type'] == 'Forecast' else header_format
                label = f"{row['Date_Str']} (F)" if row['Period_Type'] == 'Forecast' else row['Date_Str']
                stmt_ws.write(0, i + 1, label, fmt)
            
            # Write Data Rows
            for row_idx, metric in enumerate(metrics):
                stmt_ws.write(row_idx + 1, 0, metric.replace('_', ' '), metric_format)
                for col_idx, (_, row) in enumerate(statement_t.iterrows()):
                    fmt = forecast_currency_format if row['Period_Type'] == 'Forecast' else currency_format
                    stmt_ws.write(row_idx + 1, col_idx + 1, row[metric], fmt)
            
            # Adjust column widths
            stmt_ws.set_column(0, 0, 20)
            stmt_ws.set_column(1, len(statement_t), 14)

            # Build Charts on Dashboard connecting to Financial Statement
            num_cols = len(statement_t)
            
            # Chart 1: Revenue & Profit Trend (Line)
            chart1 = workbook.add_chart({'type': 'line'})
            chart1.add_series({
                'name': 'Revenue',
                'categories': ['Financial_Statement', 0, 1, 0, num_cols],
                'values': ['Financial_Statement', 1, 1, 1, num_cols],
                'line': {'color': '#2980B9', 'width': 2.5}
            })
            chart1.add_series({
                'name': 'Operating Profit',
                'categories': ['Financial_Statement', 0, 1, 0, num_cols],
                'values': ['Financial_Statement', 8, 1, 8, num_cols],
                'line': {'color': '#27AE60', 'width': 2.5}
            })
            chart1.set_title({'name': 'Revenue & Operating Profit Trend (Actuals + Forecast)'})
            chart1.set_x_axis({'name': 'Month'})
            chart1.set_y_axis({'name': 'Amount ($)', 'num_format': '$#,##0'})
            chart1.set_legend({'position': 'bottom'})
            chart1.set_size({'width': 700, 'height': 350})
            dashboard_ws.insert_chart('B4', chart1)

            # Chart 2: Expenses Breakdown (Stacked Column)
            chart2 = workbook.add_chart({'type': 'column', 'subtype': 'stacked'})
            chart2.add_series({
                'name': 'COGS',
                'categories': ['Financial_Statement', 0, 1, 0, num_cols],
                'values': ['Financial_Statement', 2, 1, 2, num_cols],
                'fill': {'color': '#E74C3C'}
            })
            chart2.add_series({
                'name': 'Payroll',
                'categories': ['Financial_Statement', 0, 1, 0, num_cols],
                'values': ['Financial_Statement', 4, 1, 4, num_cols],
                'fill': {'color': '#F39C12'}
            })
            chart2.add_series({
                'name': 'Marketing',
                'categories': ['Financial_Statement', 0, 1, 0, num_cols],
                'values': ['Financial_Statement', 5, 1, 5, num_cols],
                'fill': {'color': '#8E44AD'}
            })
            chart2.set_title({'name': 'Expense Breakdown'})
            chart2.set_x_axis({'name': 'Month'})
            chart2.set_y_axis({'name': 'Amount ($)', 'num_format': '$#,##0'})
            chart2.set_size({'width': 700, 'height': 350})
            dashboard_ws.insert_chart('B23', chart2)
            
            # Insights and Alerts on Dashboard
            dashboard_ws.write('L4', 'AI Financial Analyst Commentary', workbook.add_format({'bold': True, 'size': 14, 'color': '#2C3E50'}))
            
            # We can split commentary into lines to write block
            comm_lines = commentary.split('\n')
            for i, line in enumerate(comm_lines):
                dashboard_ws.write(4 + i, 11, line)
                
            dashboard_ws.write('L15', 'Critical Alerts Log', workbook.add_format({'bold': True, 'size': 14, 'color': '#C0392B'}))
            alert_row = 17
            for alert in alerts[-10:]: # Latest 10
                fmt = high_risk_format if alert['Severity'] == 'High' else med_risk_format
                dashboard_ws.write(alert_row, 11, f"[{alert['Date']}] {alert['Metric']}: {alert['Severity']}", fmt)
                dashboard_ws.write(alert_row+1, 11, alert['Message'])
                alert_row += 3

            # 3. Scenarios Tab
            scenario_ws = workbook.add_worksheet('Scenario_Analysis')
            sc_row = 0
            for sc_name, sc_df in scenarios.items():
                scenario_ws.write(sc_row, 0, f"Scenario: {sc_name}", title_format)
                
                # Write a subset for scenario
                sc_subset = sc_df[['Date', 'Period_Type', 'Revenue', 'Operating_Profit']].tail(12).copy()
                sc_subset['Date'] = sc_subset['Date'].dt.strftime('%b %Y')
                
                # Header
                for col_idx, col_name in enumerate(sc_subset.columns):
                    scenario_ws.write(sc_row+1, col_idx, col_name, header_format)
                
                # Data
                for r_idx, row in sc_subset.iterrows():
                    scenario_ws.write_row(sc_row+2, 0, row.tolist())
                    sc_row += 1
                
                sc_row += 4
                
            scenario_ws.set_column('A:E', 18)
                
        logger.info(f"Dashboard successfully generated: {filepath}")
