<div align="center">

# Impact of 6G Network Performance on Manufacturing Efficiency in Smart Factories

### Data-driven network and manufacturing analytics for 6G-oriented smart factories

</div>

---
Web Link - https://6g-network-performance.streamlit.app

## Overview

Smart factories depend on communication between machines, sensors, controllers, and AI-driven applications. In 6G-oriented manufacturing environments, network conditions such as latency and packet loss are important indicators to investigate alongside production speed, process errors, product defects, and manufacturing efficiency.

This project provides a structured Python analysis workflow and an interactive Streamlit dashboard to explore the relationship between network performance and manufacturing outcomes. It includes network profiling, efficiency comparisons, latency diagnostics, packet-loss diagnostics, operation-mode analysis, and Key Performance Indicators (KPIs).

**Research note:** The project performs observational data analysis. Relationships found in the dataset should not automatically be interpreted as proof that network conditions cause changes in production efficiency or quality.

## Problem Statement

Manufacturing organizations may have difficulty identifying whether production slowdowns or quality changes occur alongside network degradation or other operational conditions. This project investigates:

- Whether efficiency distributions differ across network-quality levels.
- How production speed varies with network latency.
- Whether packet loss is associated with process errors or product defects.
- Whether network-performance patterns vary across operation modes.
- How network and manufacturing KPIs can support operational monitoring.

## Objectives

1. Profile network latency and packet-loss distributions.
2. Segment observations into Low, Medium, and High network-quality bands.
3. Compare `Efficiency_Status` across network-quality groups.
4. Examine production speed across latency ranges.
5. Analyze packet loss alongside error and defect rates.
6. Compare network-related patterns across operation modes.
7. Calculate interpretable network and manufacturing KPIs.
8. Present the analysis through an interactive Streamlit dashboard.

## Analytical Methodology

The notebooks are intended to run sequentially, with later analysis using the outputs of earlier processing stages.

```text
Manufacturing CSV
       |
       v
Data loading and preprocessing
       |
       v
01. Network Performance Profiling
       |
       v
02. Network vs Efficiency Analysis
       |
       v
03. Latency Impact Diagnostics
       |
       v
04. Packet Loss Impact Diagnostics
       |
       v
05. Operation Mode Interaction Analysis
       |
       v
Key Performance Indicators
       |
       v
Streamlit Dashboard
```

### 1. Network Performance Profiling

- Analyze latency and packet-loss distributions.
- Calculate descriptive statistics and percentile values.
- Identify relatively stable and unstable observations.
- Create Low, Medium, and High network-quality groups.
- Visualize network performance patterns.

### 2. Network vs Efficiency Analysis

- Compare `Efficiency_Status` across network-quality bands.
- Analyze production speed across efficiency categories.
- Visualize latency against production speed.
- Review grouped summaries and descriptive relationships.

### 3. Latency Impact Diagnostics

- Analyze production speed across latency ranges.
- Identify latency regions where observed output differs.
- Compare lower- and higher-latency observations.
- Examine latency patterns across operating conditions.

### 4. Packet Loss Impact Diagnostics

- Analyze packet loss against process error rate.
- Compare defect rates across packet-loss ranges.
- Identify dataset-relative packet-loss risk zones.
- Summarize production and quality measures by risk zone.

### 5. Operation Mode Interaction Analysis

- Compare network metrics across operation modes.
- Examine production and efficiency distributions by mode.
- Investigate whether network-related patterns differ between modes.
- Consider operational differences before interpreting group comparisons.

## Key Performance Indicators (KPIs)

The `key_performance/` directory is intended for KPI calculations and generated outputs.

| KPI | Description | Interpretation |
|---|---|---|
| **Network Stability Index** | Combined measure of latency and packet loss | Summarizes network stability using the project's implemented formula. |
| **Latency Sensitivity Score** | Efficiency change per latency unit | Describes how the selected efficiency measure varies with latency. |
| **Packet Loss Impact Ratio** | Production degradation associated with packet loss | Compares production outcomes across the selected packet-loss groups. |
| **Network-Efficiency Correlation** | Relationship between network performance and efficiency | Measures association; correlation does not establish causation. |

KPI formulas, units, and thresholds should be taken from the actual implementation in `key_performance/`. Dataset-derived quantiles or comparison bands are analytical reference points, not universal 6G engineering standards.

## Streamlit Dashboard

Run the dashboard using `app.py`. The dashboard modules are:

| Module | Features |
|---|---|
| **Network Performance Overview** | Latency and packet-loss trends, network-quality distribution, and stability scorecards. |
| **Network vs Efficiency Dashboard** | Efficiency distribution by network-quality band and latency-versus-production analysis. |
| **Quality & Error Impact Panel** | Error-rate and defect-rate comparisons under varying packet-loss conditions. |
| **6G Optimization Insights** | Empirical latency benchmarks, packet-loss risk zones, and candidate latency-ceiling exploration. |

### Interactive controls

- Machine ID filter.
- Operation-mode dropdown/filter.
- Network-quality filter.
- Efficiency-class selector.
- Time-window/date-range selector.
- CSV upload and filtered-data export.

## Dataset

The project uses a manufacturing telemetry CSV. Check the actual dataset and notebook preprocessing code for the definitive schema. The dashboard and analysis workflow use these core fields or equivalent mapped names:

| Column | Meaning |
|---|---|
| `Machine_ID` | Machine identifier |
| `Operation_Mode` | Machine operation mode |
| `Network_Latency_ms` | Network latency in milliseconds |
| `Packet_Loss_%` | Packet-loss percentage |
| `Production_Speed_units_per_hr` | Production speed |
| `Efficiency_Status` | Manufacturing efficiency category |
| `Error_Rate_%` | Process error rate, when available |
| `Quality_Control_Defect_Rate_%` | Quality-control defect rate, when available |
| `Date` / `Timestamp` | Date and time information, when available |

Additional sensor and operational fields may be present.

**Data handling:** Validate column names, data types, missing values, duplicate rows, units, and timestamp quality before analysis. Preserve the source CSV and save processed files in the designated output directory. Document whether the dataset is simulated or collected from a physical factory; do not imply real-world 6G deployment measurements unless verified by its provenance.

## Repository Structure

This is the working structure established for the project. Keep the README synchronized if filenames or directories change.

```text
6G-Network_Performance_on_Manufacturing_Efficiency_Smart_Factories_analysis/
│
├── app.py
├── requirements.txt
├── README.md
│
├── processing/
│   ├── main.ipynb
│   ├── 01_Network_Performance_Profiling.ipynb
│   ├── 02_Network_vs_Efficiency_Analysis.ipynb
│   ├── 03_Latency_Impact_Diagnostics.ipynb
│   ├── 04_Packet_Loss_Impact_Diagnostics.ipynb
│   ├── 05_Operation_Mode_Interaction_Analysis.ipynb
│   └── outputs/
│
├── key_performance/
│   └── outputs/
│
└── [manufacturing dataset CSV]
```

- `processing/main.ipynb` — initial data loading and preprocessing workflow.
- `01_...` through `05_...` — sequential analytical notebooks.
- `key_performance/` — KPI calculation code and outputs.
- `app.py` — Streamlit dashboard entry point.
- `requirements.txt` — Python dependencies.

## Technology Stack

- **Python** — core programming language.
- **Pandas** — data loading, cleaning, grouping, and analysis.
- **NumPy** — numerical operations.
- **Matplotlib / Seaborn** — notebook visualizations, where used.
- **Plotly** — interactive charts.
- **Streamlit** — interactive web dashboard.
- **Jupyter Notebook** — reproducible analysis.

## Installation and Execution

### 1. Clone the repository

```bash
git clone https://github.com/official-DN/6G-Network_Performance_on_Manufacturing_Efficiency_Smart_Factories_analysis.git
cd 6G-Network_Performance_on_Manufacturing_Efficiency_Smart_Factories_analysis
```

### 2. Create a virtual environment

**Windows PowerShell**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

If the repository does not yet contain a requirements file, install the core packages:

```bash
pip install pandas numpy matplotlib seaborn plotly streamlit jupyter
```

### 4. Run the notebooks

```bash
jupyter notebook
```

Run the notebooks in order:

1. `processing/main.ipynb`
2. `processing/01_Network_Performance_Profiling.ipynb`
3. `processing/02_Network_vs_Efficiency_Analysis.ipynb`
4. `processing/03_Latency_Impact_Diagnostics.ipynb`
5. `processing/04_Packet_Loss_Impact_Diagnostics.ipynb`
6. `processing/05_Operation_Mode_Interaction_Analysis.ipynb`
7. Execute the KPI code under `key_performance/`.

Run cells from top to bottom and verify that each stage generates the outputs required by the next stage.

### 5. Launch the dashboard

From the repository root:

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal (usually `http://localhost:8501`).

## Result Interpretation

Use the analysis to investigate:

- Do higher-latency observations coincide with lower production speed?
- Does the efficiency-class distribution differ across network-quality bands?
- Are higher packet-loss observations associated with higher error or defect rates?
- Do these relationships differ by operation mode?
- Which observations lie beyond selected empirical latency or packet-loss benchmarks?

Interpret results in context. Machine condition, workload, product type, production scheduling, environmental conditions, and maintenance state may also affect manufacturing outcomes.

## Limitations

1. **Observational analysis:** Statistical association alone cannot establish causality.
2. **Dataset-specific thresholds:** Quantile-based bands describe the analyzed data and are not universal 6G limits.
3. **Data provenance:** The source, collection method, and simulated/real status should be verified and documented.
4. **Potential confounding:** Machine condition, workload, operation mode, and environmental variables may influence outcomes.
5. **Time resolution:** Real-time conclusions depend on timestamp accuracy and sampling frequency.
6. **Generalization:** Results from one dataset should not be generalized to all factories without external validation.

## Future Scope

- Integrate validated live industrial telemetry.
- Evaluate application-specific QoS and network-slicing requirements.
- Add time-series forecasting for network and production indicators.
- Use controlled experiments to estimate network effects while accounting for confounders.
- Add explainable alerts and machine-level diagnostics.
- Validate KPI formulas and operating thresholds with manufacturing and network engineering teams.

## Contributing

1. Fork the repository.
2. Create a branch: `git checkout -b feature/your-feature`.
3. Make and test your changes.
4. Commit with a descriptive message.
5. Push the branch and open a Pull Request.

## License

Check the repository for a `LICENSE` file before reusing or redistributing this work. No license is asserted by this README. If the repository has no license, obtain permission from the project owner before reuse.

## Author

**Maintainer:** [official-DN](https://github.com/official-DN)

For questions, bug reports, or suggestions, please open an issue in the GitHub repository.

---

<div align="center">

**Analyzing network reliability and manufacturing performance in 6G-oriented smart factories.**

</div>
