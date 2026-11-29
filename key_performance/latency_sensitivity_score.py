"""KPI 2: Latency Sensitivity Score (LSS)."""
import numpy as np
import pandas as pd
from .kpi_utils import load_prepared_data, safe_corr

def calculate_latency_sensitivity_score(data=None, project_root=None):
    """Estimate production-speed change per 1 ms latency using an OLS slope.

    LSS is also reported as percent of mean production speed per 1 ms. Negative
    values indicate that higher latency is associated with lower production speed.
    Production speed is used because no continuous efficiency percentage exists.
    """
    df = load_prepared_data(data, project_root)
    x = df["Network_Latency_ms"].to_numpy(float)
    y = df["Production_Speed_units_per_hr"].to_numpy(float)
    slope, intercept = np.polyfit(x, y, 1) if len(np.unique(x)) > 1 else (np.nan, np.nan)
    mean_speed = float(np.mean(y))
    pct = (slope / mean_speed * 100) if mean_speed else np.nan
    rho, p = safe_corr(df["Network_Latency_ms"], df["Production_Speed_units_per_hr"])
    summary = pd.DataFrame([{
        "KPI": "Latency Sensitivity Score", "Speed_Change_units_per_hr_per_ms": slope,
        "Speed_Change_pct_of_mean_per_ms": pct, "OLS_Intercept": intercept,
        "Spearman_Correlation": rho, "Spearman_P_Value": p, "Mean_Production_Speed": mean_speed,
        "Records": len(df), "Interpretation": "Negative score means speed tends to fall as latency rises"
    }])
    return summary
