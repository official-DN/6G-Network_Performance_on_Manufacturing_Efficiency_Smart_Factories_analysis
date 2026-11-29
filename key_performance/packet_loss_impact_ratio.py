"""KPI 3: Packet Loss Impact Ratio (PLIR)."""
import pandas as pd
from .kpi_utils import load_prepared_data

def calculate_packet_loss_impact_ratio(data=None, project_root=None):
    """Compare mean production speed in highest vs lowest packet-loss quartile.

    PLIR (%) = (low-loss baseline speed - high-loss speed) / low-loss baseline speed * 100.
    Positive values indicate observed production-speed degradation at high packet loss.
    This is a descriptive contrast, not a causal estimate.
    """
    df = load_prepared_data(data, project_root)
    df["Packet_Loss_Quartile"] = pd.qcut(df["Packet_Loss_%"].rank(method="first"), 4,
                                        labels=["Q1_Low", "Q2", "Q3", "Q4_High"])
    grouped = df.groupby("Packet_Loss_Quartile", observed=False).agg(
        Records=("Machine_ID", "size"), Mean_Packet_Loss_pct=("Packet_Loss_%", "mean"),
        Mean_Production_Speed=("Production_Speed_units_per_hr", "mean"),
        Mean_Defect_Rate_pct=("Quality_Control_Defect_Rate_%", "mean"),
        Mean_Error_Rate_pct=("Error_Rate_%", "mean")).reset_index()
    low = grouped.loc[grouped["Packet_Loss_Quartile"] == "Q1_Low", "Mean_Production_Speed"].iloc[0]
    high = grouped.loc[grouped["Packet_Loss_Quartile"] == "Q4_High", "Mean_Production_Speed"].iloc[0]
    ratio = ((low - high) / low * 100) if low else float("nan")
    summary = pd.DataFrame([{
        "KPI": "Packet Loss Impact Ratio", "Low_Loss_Baseline_Speed": low,
        "High_Loss_Speed": high, "Packet_Loss_Impact_Ratio_pct": ratio,
        "Low_Loss_Mean_pct": grouped.iloc[0]["Mean_Packet_Loss_pct"],
        "High_Loss_Mean_pct": grouped.iloc[-1]["Mean_Packet_Loss_pct"],
        "Interpretation": "Positive means lower production speed in the highest-loss quartile"
    }])
    return grouped, summary
