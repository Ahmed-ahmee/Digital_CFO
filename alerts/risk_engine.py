import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)

class RiskEngine:
    """
    Detects anomalies in historical data and forecasted trends.
    Generates natural language alerts mimicking a CFO's commentary.
    """
    def __init__(self):
        pass

    def detect_anomalies(self, df: pd.DataFrame, target_col: str, std_dev_threshold: float = 2.0) -> list:
        """
        Flags historical points that are outside normal std_dev ranges.
        """
        mean = df[target_col].mean()
        std = df[target_col].std()
        
        anomalies = df[np.abs(df[target_col] - mean) > (std_dev_threshold * std)]
        alerts = []
        for index, row in anomalies.iterrows():
            severity = "High" if np.abs(row[target_col] - mean) > (3 * std) else "Medium"
            alerts.append({
                "Date": row['Date'].strftime('%Y-%m'),
                "Metric": target_col,
                "Value": f"${row[target_col]:,.2f}",
                "Severity": severity,
                "Message": f"Anomaly detected in {target_col} for {row['Date'].strftime('%Y-%m')}. Value (${row[target_col]:,.2f}) deviated significantly from the historical average of ${mean:,.2f}."
            })
            
        return alerts

    def generate_commentary(self, basic_stats: dict, anomalies: list) -> str:
        """
        Generates natural language commentary summary.
        """
        commentary = "Executive Summary:\n"
        commentary += "Based on AI model analysis, the financial trajectory shows key areas for review.\n\n"
        
        if anomalies:
            commentary += "Risk Alerts:\n"
            for a in anomalies[-3:]: # Top 3 recent
                commentary += f"- [{a['Severity']}] {a['Message']}\n"
        else:
            commentary += "Risk Alerts: None detected recently.\n"
            
        return commentary
