"""KPI 4: Network-Efficiency Correlation and estimated latency change point."""
import numpy as np
import pandas as pd
from .kpi_utils import load_prepared_data, safe_corr

def estimate_latency_breakpoint(df, min_side_fraction=0.10):
    """Find a one-breakpoint piecewise-linear fit of production speed vs latency.

    Searches candidate latency values and selects the breakpoint minimizing SSE
    for y = b0 + b1*x + b2*max(0, x-breakpoint). Requires enough records on both sides.
    The result is an exploratory association threshold, not a guaranteed causal limit.
    """
    x = df["Network_Latency_ms"].to_numpy(float)
    y = df["Production_Speed_units_per_hr"].to_numpy(float)
    n = len(x)
    if n < 20 or np.unique(x).size < 5:
        return np.nan, np.nan, np.nan
    lo, hi = np.quantile(x, [min_side_fraction, 1-min_side_fraction])
    candidates = np.unique(np.quantile(x, np.linspace(min_side_fraction, 1-min_side_fraction, 60)))
    best = (np.inf, np.nan, np.nan, np.nan)
    for bp in candidates:
        design = np.column_stack([np.ones(n), x, np.maximum(0, x-bp)])
        coef, *_ = np.linalg.lstsq(design, y, rcond=None)
        pred = design @ coef
        sse = float(np.sum((y-pred)**2))
        if sse < best[0]: best = (sse, float(bp), float(coef[1]), float(coef[1]+coef[2]))
    return best[1], best[2], best[3]

def calculate_network_efficiency_correlation(data=None, project_root=None):
    """Return correlations and estimated latency point where speed trend changes."""
    df = load_prepared_data(data, project_root)
    outcomes = ["Production_Speed_units_per_hr", "Quality_Control_Defect_Rate_%", "Error_Rate_%"]
    rows = []
    for network_col in ["Network_Latency_ms", "Packet_Loss_%", "Network_Quality_Index"]:
        for outcome in outcomes:
            rho, p = safe_corr(df[network_col], df[outcome])
            rows.append({"Network_Metric": network_col, "Manufacturing_Outcome": outcome,
                         "Spearman_Correlation": rho, "P_Value": p, "Records": len(df)})
    correlations = pd.DataFrame(rows)
    bp, before_slope, after_slope = estimate_latency_breakpoint(df)
    summary = pd.DataFrame([{
        "KPI": "Network-Efficiency Correlation", "Latency_Spearman_vs_Speed":
            correlations.loc[(correlations.Network_Metric=="Network_Latency_ms") &
                             (correlations.Manufacturing_Outcome=="Production_Speed_units_per_hr"), "Spearman_Correlation"].iloc[0],
        "Estimated_Latency_Breakpoint_ms": bp,
        "Speed_Slope_Before_Breakpoint": before_slope,
        "Speed_Slope_After_Breakpoint": after_slope,
        "Interpretation": "Estimated point where fitted production-speed/latency slope changes; validate operationally"
    }])
    return correlations, summary
