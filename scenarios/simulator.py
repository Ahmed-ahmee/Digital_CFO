import pandas as pd
import logging

logger = logging.getLogger(__name__)

class ScenarioSimulator:
    """
    Applies shocks and multipliers to baseline forecasts (revenue, expenses) 
    to create alternative business scenarios.
    """
    def __init__(self):
        # Scenarios defined by their percentage adjustments to baseline forecasts
        self.scenarios = {
            "Aggressive_Growth": {
                "Revenue_Multiplier": 1.20,  # +20%
                "COGS_Multiplier": 1.10,     # +10% 
                "Marketing_Multiplier": 1.30, # +30%
                "Payroll_Multiplier": 1.15   # +15%
            },
            "Cost_Reduction": {
                "Revenue_Multiplier": 0.95,  # -5%
                "COGS_Multiplier": 0.90,     # -10%
                "Marketing_Multiplier": 0.70, # -30%
                "Payroll_Multiplier": 0.85   # -15%
            },
            "Macro_Downturn": {
                "Revenue_Multiplier": 0.70,  # -30%
                "COGS_Multiplier": 0.95,     # -5%
                "Marketing_Multiplier": 0.80, # -20%
                "Payroll_Multiplier": 1.00   # flat
            }
        }
        
    def run_scenarios(self, baseline_forecast: pd.DataFrame, date_col: str) -> dict:
        """
        Takes the base forecast DataFrame and generates alternative DataFrames for each scenario.
        """
        logger.info("Generating scenario simulations...")
        
        scenario_results = {}
        for sc_name, multipliers in self.scenarios.items():
            sc_df = baseline_forecast.copy()
            
            # Mask to only apply multipliers to forecast periods (preserve actuals)
            if 'Period_Type' in sc_df.columns:
                mask = sc_df['Period_Type'] == 'Forecast'
            else:
                mask = pd.Series([True] * len(sc_df), index=sc_df.index)
            
            # Apply multipliers where the forecast columns exist
            for col in sc_df.columns:
                if col != date_col and col != 'Period_Type':
                    if 'Revenue' in col:
                        sc_df.loc[mask, col] = sc_df.loc[mask, col] * multipliers["Revenue_Multiplier"]
                    elif 'COGS' in col:
                        sc_df.loc[mask, col] = sc_df.loc[mask, col] * multipliers["COGS_Multiplier"]
                    elif 'Marketing' in col:
                        sc_df.loc[mask, col] = sc_df.loc[mask, col] * multipliers["Marketing_Multiplier"]
                    elif 'Payroll' in col:
                        sc_df.loc[mask, col] = sc_df.loc[mask, col] * multipliers["Payroll_Multiplier"]
            
            # Recompute derived metrics for the forecasted periods
            rev_col = [c for c in sc_df.columns if 'Revenue' in c]
            exp_cols = [c for c in sc_df.columns if any(x in c for x in ['COGS', 'Marketing', 'Payroll', 'Office'])]
            
            if rev_col and exp_cols:
                # Update Gross Profit
                cogs_col = [c for c in sc_df.columns if 'COGS' in c]
                if 'Gross_Profit' in sc_df.columns and cogs_col:
                    sc_df.loc[mask, 'Gross_Profit'] = sc_df.loc[mask, rev_col[0]] - sc_df.loc[mask, cogs_col[0]]
                    
                # Update Total Expenses
                if 'Total_Expenses' in sc_df.columns:
                    sc_df.loc[mask, 'Total_Expenses'] = sc_df.loc[mask, exp_cols].sum(axis=1)
                    
                # Update Operating Profit
                if 'Operating_Profit' in sc_df.columns:
                    sc_df.loc[mask, 'Operating_Profit'] = sc_df.loc[mask, rev_col[0]] - sc_df.loc[mask, exp_cols].sum(axis=1)
                else:
                    sc_df['Operating_Profit_Forecast'] = sc_df[rev_col[0]] - sc_df[exp_cols].sum(axis=1)
                
            scenario_results[sc_name] = sc_df
            logger.info(f"Generated {sc_name} scenario.")
            
        return scenario_results
