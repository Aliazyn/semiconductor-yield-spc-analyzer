import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def load_or_generate_data(csv_path=None, n_runs=500, n_sensors=590, seed=42):
    """
    Loads real semiconductor manufacturing data (e.g., UCI SECOM CSV)
    or generates realistic synthetic sensor data with simulated process drift.
    """
    if csv_path:
        print(f"Loading real dataset from {csv_path}...")
        df = pd.read_csv(csv_path)
        return df

    print(f"Generating synthetic semiconductor data: {n_runs} runs x {n_sensors} sensors...")
    rng = np.random.default_rng(seed)
    data = rng.normal(loc=0.0, scale=1.0, size=(n_runs, n_sensors))
    columns = [f"Sensor_{i:03d}" for i in range(1, n_sensors + 1)]
    df = pd.DataFrame(data, columns=columns)

    # Simulate realistic dead/constant sensors (common in real SECOM data)
    df["Sensor_010"] = 5.0
    df["Sensor_025"] = 0.0

    # Inject realistic missing values (NaN)
    df.iloc[10:20, 5] = np.nan

    # Inject early process drift (gradual upward shift) on Sensor_042
    drift = np.linspace(0, 4.2, 120)
    df.loc[380:, "Sensor_042"] += drift

    # Inject sudden out-of-control spikes on Sensor_108
    df.loc[[150, 275, 410], "Sensor_108"] = [4.5, -4.1, 4.8]

    return df


def clean_sensor_data(df):
    """Removes constant (zero-variance) sensors and imputes missing values with median."""
    # Drop columns where all values are identical
    non_constant_cols = df.loc[:, df.nunique(dropna=True) > 1].columns
    dropped_count = len(df.columns) - len(non_constant_cols)
    cleaned_df = df[non_constant_cols].copy()

    # Fill missing values with column median
    cleaned_df = cleaned_df.fillna(cleaned_df.median())
    print(f"Data cleaned: Removed {dropped_count} constant sensors. {cleaned_df.shape[1]} active sensors remaining.")
    return cleaned_df


def calculate_spc_metrics(series, usl=3.0, lsl=-3.0):
    """
    Calculates Statistical Process Control (SPC) metrics:
    Mean (X-bar), Std Dev, UCL, LCL (+/- 3 sigma), OOC points, and Cpk.
    """
    mean = series.mean()
    std = series.std()

    ucl = mean + 3 * std
    lcl = mean - 3 * std

    # Identify Out-Of-Control (OOC) points outside +/- 3 sigma
    ooc_mask = (series > ucl) | (series < lcl)
    ooc_count = int(ooc_mask.sum())

    # Calculate Process Capability Index (Cpk)
    if std > 0:
        cpu = (usl - mean) / (3 * std)
        cpl = (mean - lsl) / (3 * std)
        cpk = min(cpu, cpl)
    else:
        cpk = np.nan

    return {
        "mean": round(mean, 4),
        "std": round(std, 4),
        "ucl": round(ucl, 4),
        "lcl": round(lcl, 4),
        "ooc_count": ooc_count,
        "cpk": round(cpk, 4),
        "ooc_indices": series.index[ooc_mask].tolist(),
    }


def analyze_all_sensors(df):
    """Scans all active sensors and ranks them by risk (lowest Cpk & highest OOC count)."""
    results = []
    for col in df.columns:
        metrics = calculate_spc_metrics(df[col])
        results.append({
            "Sensor": col,
            "Mean": metrics["mean"],
            "Std_Dev": metrics["std"],
            "UCL (+3σ)": metrics["ucl"],
            "LCL (-3σ)": metrics["lcl"],
            "OOC_Count": metrics["ooc_count"],
            "Cpk": metrics["cpk"],
        })

    summary_df = pd.DataFrame(results).sort_values(by=["Cpk", "OOC_Count"], ascending=[True, False])
    return summary_df


def generate_spc_dashboard(df, sensor_name, output_html="spc_dashboard.html"):
    """Generates an interactive Plotly X-bar Control Chart and Capability Histogram."""
    series = df[sensor_name]
    metrics = calculate_spc_metrics(series)

    fig = make_subplots(
        rows=1, cols=2,
        column_widths=[0.72, 0.28],
        subplot_titles=(
            f"X-bar Control Chart — {sensor_name} (Cpk: {metrics['cpk']})",
            "Distribution vs. Spec Limits"
        )
    )

    # 1. X-bar trend line
    fig.add_trace(
        go.Scatter(
            x=series.index, y=series.values,
            mode="lines+markers",
            name="Measurement",
            marker=dict(size=4, color="#1f77b4"),
            line=dict(width=1.2)
        ),
        row=1, col=1
    )

    # Highlight Out-of-Control (OOC) points in red
    ooc_idx = metrics["ooc_indices"]
    if ooc_idx:
        fig.add_trace(
            go.Scatter(
                x=ooc_idx, y=series.loc[ooc_idx].values,
                mode="markers",
                name="Out of Control (OOC)",
                marker=dict(size=8, color="#d62728", symbol="x")
            ),
            row=1, col=1
        )

    # Control limits (UCL, Mean, LCL)
    for val, label, color, dash in [
        (metrics["ucl"], f"UCL ({metrics['ucl']})", "red", "dash"),
        (metrics["mean"], f"Mean ({metrics['mean']})", "green", "solid"),
        (metrics["lcl"], f"LCL ({metrics['lcl']})", "red", "dash"),
    ]:
        fig.add_hline(y=val, line_dash=dash, line_color=color, annotation_text=label, row=1, col=1)

    # 2. Distribution Histogram
    fig.add_trace(
        go.Histogram(y=series.values, name="Distribution", marker_color="#1f77b4", opacity=0.75),
        row=1, col=2
    )

    fig.update_layout(
        title=f"Semiconductor Yield & SPC Process Drift Analyzer — {sensor_name}",
        height=520,
        template="plotly_white",
        showlegend=True
    )

    fig.write_html(output_html)
    print(f"Interactive dashboard saved to: {output_html}")


if __name__ == "__main__":
    # 1. Load data (swap csv_path="secom.csv" to run on real UCI SECOM data)
    raw_df = load_or_generate_data()

    # 2. Clean dead/noisy sensors
    clean_df = clean_sensor_data(raw_df)

    # 3. Scan all 500+ sensors and identify top risk parameters
    summary = analyze_all_sensors(clean_df)
    print("\n--- TOP 5 HIGH-RISK SENSORS (Lowest Cpk / Most Drift) ---")
    print(summary.head(5).to_string(index=False))

    # 4. Generate interactive HTML dashboard for the worst-performing sensor
    top_risk_sensor = summary.iloc[0]["Sensor"]
    summary.to_csv("spc_summary_report.csv", index=False)
    print("\nFull summary report saved to: spc_summary_report.csv")

    generate_spc_dashboard(clean_df, top_risk_sensor, output_html="spc_dashboard.html")
