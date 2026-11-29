"""KPI 1: Network Stability Index (NSI)."""
import numpy as np
import pandas as pd
from .kpi_utils import load_prepared_data

def calculate_network_stability_index(data=None, project_root=None):
    """Return (record-level dataframe, summary dataframe).

    Uses the same inverse-max latency/packet-loss quality components as main.ipynb:
    NSI = 100 * mean(1 - latency/max_latency, 1 - packet_loss/max_packet_loss).
    Higher is better; it is a dataset-relative index, not a standards-defined 6G KPI.
    """
    df = load_prepared_data(data, project_root)
    lat_max = df["Network_Latency_ms"].max()
    loss_max = df["Packet_Loss_%"].max()
    df["Latency_Stability_Score"] = (1 - df["Network_Latency_ms"] / lat_max).clip(0, 1) * 100 if lat_max else 100.0
    df["Packet_Loss_Stability_Score"] = (1 - df["Packet_Loss_%"] / loss_max).clip(0, 1) * 100 if loss_max else 100.0
    df["Network_Stability_Index"] = (df["Latency_Stability_Score"] + df["Packet_Loss_Stability_Score"]) / 2
    summary = pd.DataFrame([{
        "KPI": "Network Stability Index", "Network_Stability_Index": df["Network_Stability_Index"].mean(),
        "Latency_Component_Mean": df["Latency_Stability_Score"].mean(),
        "Packet_Loss_Component_Mean": df["Packet_Loss_Stability_Score"].mean(),
        "Records": len(df), "Interpretation": "Higher indicates better relative network stability"
    }])
    return df, summary
