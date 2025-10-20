import os, sys, json, zipfile
from pathlib import Path
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from dotenv import load_dotenv

load_dotenv()

# ---------------- AI helper ----------------
def ai_summarize(df: pd.DataFrame) -> str:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return "AI Insights: No OPENAI_API_KEY detected. Set it in a .env file to enable AI analysis."

    summary = {}
    try:
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        summary["stats"] = {}
        for c in numeric_cols:
            s = df[c].describe()
            summary["stats"][c] = {
                "min": float(s["min"]),
                "max": float(s["max"]),
                "mean": float(s["mean"]),
                "std": float(s["std"]),
            }

        if len(numeric_cols) >= 2:
            corr = df[numeric_cols].corr().round(2)
            summary["correlations"] = corr.to_dict()

        system_msg = (
            "You are a domain expert analyzing 3D printer log data. "
            "The following statistics come from sensors such as nozzle temperature, bed temperature, fan speed, "
            "and motion axes. "
            "Your goal is to interpret the data, detect mechanical or thermal anomalies, and summarize in 5–7 concise bullet points. "
            "If you see abnormal temperature fluctuations, unstable feedrate, or uncorrelated axis movement, describe what possible issues "
            "they could indicate (e.g., over-extrusion, heater PID instability, or motor slipping). "
            "Focus on practical 3D printer diagnostics and avoid restating raw numbers."
        )

        user_msg = json.dumps(summary, indent=2)

        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": user_msg},
            ],
            temperature=0.25,
            max_tokens=600,
        )
        return resp.choices[0].message.content.strip()

    except Exception as e:
        return f"AI Insights unavailable (error: {e})."


# ---------------- Utility ----------------
def load_csv_generic(path: Path, sort_column: str | None = None) -> pd.DataFrame:
    df = pd.read_csv(path)
    if sort_column and sort_column in df.columns:
        df = df.sort_values(by=sort_column, kind="mergesort", na_position="last", ignore_index=True)
    return df


def detect_anomalies(df: pd.DataFrame) -> dict:
    anomalies = {}
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        vals = df[col]
        if vals.std(ddof=0) == 0:
            continue
        z = (vals - vals.mean()) / vals.std(ddof=0)
        anomalies[col] = list(np.where(np.abs(z) > 3)[0])
    return anomalies


def extract_zip(zip_path: Path) -> Path:
    """Extracts the zip file to a new folder and returns the folder path."""
    out_dir = zip_path.with_name(zip_path.stem + "_extracted")
    out_dir.mkdir(exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(out_dir)
    return out_dir


# ---------------- Plotting ----------------
def make_plot(df: pd.DataFrame, anomalies: dict) -> str:
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if not numeric_cols:
        return "<p>No numeric columns to plot.</p>"

    fig = make_subplots(rows=len(numeric_cols), cols=1,
                        shared_xaxes=True, vertical_spacing=0.02,
                        subplot_titles=numeric_cols)

    x = df.index

    for i, col in enumerate(numeric_cols, start=1):
        fig.add_trace(go.Scatter(
            x=x, y=df[col], mode="lines", name=col,
            line=dict(width=1)
        ), row=i, col=1)
        if col in anomalies:
            idxs = anomalies[col]
            if len(idxs) > 0:
                fig.add_trace(go.Scatter(
                    x=x[idxs], y=df[col].iloc[idxs],
                    mode="markers", name=f"{col} anomaly",
                    marker=dict(color="red", size=6)
                ), row=i, col=1)

    fig.update_layout(height=300 * len(numeric_cols),
                      showlegend=True,
                      title="CSV Data Visualization (zoom/hover/toggle enabled)")
    return fig.to_html(full_html=False, include_plotlyjs="cdn")


# ---------------- HTML output ----------------
HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>AI-Enhanced CSV Report</title>
<style>
 body {{ font-family: system-ui, sans-serif; background: #fafafa; margin: 0; padding: 0; }}
 header {{ background: #111; color: #fff; padding: 16px 20px; }}
 main {{ padding: 20px; max-width: 1200px; margin: auto; }}
 h1 {{ font-size: 24px; margin-bottom: 0; }}
 h2 {{ font-size: 18px; }}
 .card {{ background: #fff; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); padding: 16px; margin-bottom: 20px; }}
 pre {{ background: #f0f0f0; padding: 10px; border-radius: 6px; overflow-x: auto; }}
</style>
</head>
<body>
<header><h1>AI-Enhanced CSV Analysis</h1></header>
<main>
<div class="card">
<h2>AI Insights</h2>
<pre>{ai_text}</pre>
</div>
<div class="card">
<h2>Interactive Plot</h2>
{plot_html}
</div>
</main>
</body>
</html>"""


# ---------------- Main ----------------
def process_csv(csv_path: Path, sort_col: str | None):
    print(f"Processing {csv_path.name} ...")
    df = load_csv_generic(csv_path, sort_col)
    print(f"  Loaded {len(df)} rows, {len(df.columns)} columns.")
    anomalies = detect_anomalies(df)
    ai_text = ai_summarize(df)
    plot_html = make_plot(df, anomalies)
    html = HTML_TEMPLATE.format(ai_text=ai_text, plot_html=plot_html)

    out_path = csv_path.with_suffix(".ai_report.html")
    out_path.write_text(html, encoding="utf-8")
    print(f"  Report generated: {out_path}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python analyze_and_plot.py <file.csv|file.zip> [sort_column]")
        sys.exit(1)

    input_path = Path(sys.argv[1])
    sort_col = sys.argv[2] if len(sys.argv) > 2 else None

    if not input_path.exists():
        print(f"Error: {input_path} not found.")
        sys.exit(1)

    if input_path.suffix.lower() == ".csv":
        process_csv(input_path, sort_col)

    elif input_path.suffix.lower() == ".zip":
        print(f"Extracting {input_path.name} ...")
        out_dir = extract_zip(input_path)
        print(f"Files extracted to {out_dir}")

        csv_files = list(out_dir.glob("*.csv"))
        if not csv_files:
            print("No CSV files found in the ZIP archive.")
            sys.exit(1)

        for csv_file in csv_files:
            process_csv(csv_file, sort_col)

        print(f"\nAll reports generated in: {out_dir}")

    else:
        print("Error: Input must be either a .csv or .zip file.")
        sys.exit(1)

    try:
        import webbrowser
        target = input_path.with_suffix(".ai_report.html") if input_path.suffix == ".csv" else next(Path(out_dir).glob("*.ai_report.html"), None)
        if target:
            webbrowser.open(target.as_uri())
    except Exception:
        pass


if __name__ == "__main__":
    main()

