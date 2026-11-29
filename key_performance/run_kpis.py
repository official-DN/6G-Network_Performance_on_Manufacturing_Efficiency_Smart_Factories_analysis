"""Run all four manufacturing/network KPIs and export tables and charts.

Run from the project root with:
    python -m key_performance.run_kpis
or in a notebook:
    from key_performance.run_kpis import run_all_kpis
    results = run_all_kpis()
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from .kpi_utils import load_prepared_data
from .network_stability_index import calculate_network_stability_index
from .latency_sensitivity_score import calculate_latency_sensitivity_score
from .packet_loss_impact_ratio import calculate_packet_loss_impact_ratio
from .network_efficiency_correlation import calculate_network_efficiency_correlation

def run_all_kpis(data=None, project_root=None, output_dir=None):
    root = Path(project_root) if project_root else Path(__file__).resolve().parent.parent
    out = Path(output_dir) if output_dir else Path(__file__).resolve().parent / "outputs"
    out.mkdir(parents=True, exist_ok=True)
    prepared = load_prepared_data(data=data, project_root=root)

    nsi_records, nsi_summary = calculate_network_stability_index(prepared)
    lss_summary = calculate_latency_sensitivity_score(prepared)
    plir_groups, plir_summary = calculate_packet_loss_impact_ratio(prepared)
    correlations, nec_summary = calculate_network_efficiency_correlation(prepared)

    nsi_records.to_csv(out / "network_stability_index_records.csv", index=False)
    nsi_summary.to_csv(out / "network_stability_index_summary.csv", index=False)
    lss_summary.to_csv(out / "latency_sensitivity_score.csv", index=False)
    plir_groups.to_csv(out / "packet_loss_impact_quartiles.csv", index=False)
    plir_summary.to_csv(out / "packet_loss_impact_ratio.csv", index=False)
    correlations.to_csv(out / "network_efficiency_correlations.csv", index=False)
    nec_summary.to_csv(out / "network_efficiency_correlation_summary.csv", index=False)

    all_kpis = pd.concat([
        nsi_summary[["KPI", "Network_Stability_Index"]].rename(columns={"Network_Stability_Index":"Value"}),
        lss_summary[["KPI", "Speed_Change_pct_of_mean_per_ms"]].rename(columns={"Speed_Change_pct_of_mean_per_ms":"Value"}),
        plir_summary[["KPI", "Packet_Loss_Impact_Ratio_pct"]].rename(columns={"Packet_Loss_Impact_Ratio_pct":"Value"}),
        nec_summary[["KPI", "Estimated_Latency_Breakpoint_ms"]].rename(columns={"Estimated_Latency_Breakpoint_ms":"Value"})
    ], ignore_index=True)
    all_kpis.to_csv(out / "all_kpi_summary.csv", index=False)

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes[0,0].hist(nsi_records["Network_Stability_Index"], bins=35)
    axes[0,0].set(title="Network Stability Index distribution", xlabel="NSI (0-100)", ylabel="Records")
    axes[0,1].scatter(prepared["Network_Latency_ms"], prepared["Production_Speed_units_per_hr"], alpha=.18, s=10)
    axes[0,1].set(title="Latency vs production speed", xlabel="Latency (ms)", ylabel="Units/hour")
    axes[1,0].plot(plir_groups["Packet_Loss_Quartile"].astype(str), plir_groups["Mean_Production_Speed"], marker="o")
    axes[1,0].set(title="Production speed by packet-loss quartile", xlabel="Packet-loss quartile", ylabel="Mean units/hour")
    corr_speed = correlations[correlations["Manufacturing_Outcome"]=="Production_Speed_units_per_hr"]
    axes[1,1].bar(corr_speed["Network_Metric"], corr_speed["Spearman_Correlation"])
    axes[1,1].axhline(0, color="black", linewidth=.8)
    axes[1,1].set(title="Network metric vs production-speed correlation", ylabel="Spearman correlation")
    axes[1,1].tick_params(axis="x", rotation=15)
    plt.tight_layout()
    fig.savefig(out / "kpi_dashboard.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    print("KPI calculations completed.")
    print(f"Records analyzed: {len(prepared):,}")
    print(f"Outputs saved to: {out}")
    print("\nKPI summary:")
    print(all_kpis.to_string(index=False))
    return {"network_stability_records": nsi_records, "network_stability_summary": nsi_summary,
            "latency_sensitivity": lss_summary, "packet_loss_quartiles": plir_groups,
            "packet_loss_impact": plir_summary, "network_efficiency_correlations": correlations,
            "network_efficiency_summary": nec_summary, "all_kpis": all_kpis}

if __name__ == "__main__":
    run_all_kpis()
