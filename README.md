# Semiconductor Yield & SPC Process Drift Analyzer

An automated **Statistical Process Control (SPC)** and **Cpk process capability** analyzer built with Python, Pandas, and Plotly to monitor 500+ semiconductor manufacturing sensor variables, detect early process drift, and flag out-of-control (OOC) anomalies before they become yield loss.

![SPC Dashboard Demo](spc_dashboard_demo.png)

---

## 1. The Problem
In high volume semiconductor manufacturing (Assembly & Test / Wafer Fab), a single production line continuously generates telemetry from **500+ sensor parameters**. Monitoring these manually in spreadsheets is slow, error prone, and often misses subtle **process drift** until defective units (scrap) have already been produced.

## 2. The Method
This pipeline automates end to end SPC monitoring modeled after the **SECOM semiconductor manufacturing dataset** (supporting both synthetic SECOM style stress test data and real CSV logs):
1. **Data Cleaning & Preprocessing:** Automatically detects and drops constant (zero-variance/dead) sensors and imputes missing values (`NaN`) using column medians.
2. **Statistical Process Control (SPC):** Computes the baseline mean X_bar, standard deviation sigma, and 3sigma control limits (**UCL / LCL**) for every active sensor.
3. **Capability Analysis Cpk:** Evaluates each sensor's ability to stay within specification limits and ranks all parameters by risk (lowest Cpk and highest Out-of-Control count).
4. **Interactive Visualization:** Generates an interactive **Plotly X-bar Control Chart** paired with a **Distribution Histogram**, highlighting out of control drift points in red.

## 3. The Result
* Rapidly filters dead/noisy signals across **500+ sensor variables** and isolates the highest risk parameters in seconds.
* Exports a ranked risk report (`spc_summary_report.csv`) so test and yield engineers can immediately prioritize root-cause investigations.
* Produces an interactive HTML dashboard (`spc_dashboard.html`) for visual inspection of drift trends and distribution shifts.

### Sample Flagged Output
| Sensor | Mean | Std Dev | UCL (+3σ) | LCL (-3σ) | OOC Count | Cpk | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `Sensor_042` | 0.5042 | 1.3812 | 4.6478 | -3.6394 | 18 | 0.6023 | CRITICAL - DRIFT |
| `Sensor_108` | 0.0115 | 1.0641 | 3.2038 | -3.1808 | 3 | 0.9362 | WARNING - SPIKES |
| `Sensor_312` | -0.0420 | 1.0124 | 2.9952 | -3.0792 | 2 | 0.9737 | MONITOR |

## Project Impact
Checking 590+ sensors by hand in spreadsheets is slow and misses early drift. This script scans the data automatically and ranks sensors by lowest Cpk and out of control points, helping engineers spot problem areas faster before they cause yield loss. It works on sample data out of the box and takes real CSV logs with a one-line change.


## 4. Future Improvements (Roadmap)
  **Western Electric / Nelson Rules:** Implement multi-point trend detection (e.g., 7 consecutive points rising or on one side of the mean) to catch drift *before* it breaches 3sigma.
* **Automated Alerts:** Trigger email/Slack notifications when a critical sensor's Cpk drops below `1.33`.
  **Live Web App:** Deploy an interactive **Streamlit** dashboard connected to live SQL/ATE test logs.

---

## How to Run Locally
```bash
git clone https://github.com/Aliazyn/semiconductor-yield-spc-analyzer.git
cd semiconductor-yield-spc-analyzer
pip install -r requirements.txt
python spc_analyzer.py
```

*To run on a real UCI SECOM dataset, place `secom.csv` in the project folder and pass `csv_path="secom.csv"` inside `load_or_generate_data()`.*

---

## Author
**Alia Batriesya Binti Zayanun**  
B.Sc. Physics (Hons), Universiti Putra Malaysia  
[LinkedIn](https://www.linkedin.com/in/alia-zyn) | [GitHub](https://github.com/Aliazyn)
