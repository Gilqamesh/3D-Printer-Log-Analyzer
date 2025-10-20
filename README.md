# 3D Printer Log Analyzer

An AI-assisted command-line tool for parsing, analyzing, and visualizing 3D printer log data.

This tool imports your printer’s CSV or ZIP log files, automatically generates interactive time-series plots, and uses AI to summarize possible mechanical and thermal anomalies such as unstable temperatures, irregular feedrates, or motion inconsistencies.

---

## Features

- **Fast:** Parses and visualizes ~1 MB log files in under 10 seconds
- **Interactive visualization:** Zoom, hover, and toggle data series in your browser  
- **AI diagnostics:** GPT-powered summaries highlight patterns and anomalies  
- **Flexible:** Works with any CSV file — no predefined schema required  
- **Cross-platform:** Runs on Windows, macOS, or Linux with Python 3.8+  
- **ZIP Support:** Process an entire archive of CSV logs automatically  

---

## Requirements

1. Install **Python 3.8 or newer**  
2. Install dependencies by running:

   ```bash
   pip install pandas numpy plotly python-dotenv openai
   ```

---

## Setup (AI Support)

AI analysis requires an OpenAI API key.

1. Create an account at [https://platform.openai.com](https://platform.openai.com)  
2. Visit **API Keys** → [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)  
3. Copy your key (if any) and create a file named `.env` in the same folder as the script:

   ```bash
   OPENAI_API_KEY="sk-your-key-here"
   OPENAI_MODEL="gpt-4o-mini"
   ```

   - `gpt-4o-mini` is inexpensive and fast  
   - You can use `gpt-4o` for higher accuracy if you have paid credits  

If no key is found, the tool will still run but skip the AI summary.

---

## Usage

### Option 1: Analyze a single CSV file

```bash
python analyze_and_plot.py printer_log.csv
```

You can optionally sort the dataset by a specific column before generating the plot:

```bash
python analyze_and_plot.py printer_log.csv Temperature
```

This sorts the dataset by the **Temperature** column before generating the report.

---

### Option 2: Analyze a ZIP archive of multiple CSVs

```bash
python analyze_and_plot.py logs.zip
```

or specify a column for sorting:

```bash
python analyze_and_plot.py logs.zip Feedrate
```

This extracts all `.csv` files from the ZIP, processes each, and generates separate interactive reports for every file in a newly created folder (e.g., `logs_extracted/`).

---

## Output

After running, the tool:

- Generates interactive HTML reports (`*.ai_report.html`)  
- Opens your default web browser automatically  
- Displays:
  - A zoomable, hoverable time-series chart  
  - An “AI Insights” section summarizing possible print anomalies  

---

## How It Works

1. **Parse CSV:** Reads any CSV file and automatically detects numeric columns  
2. **Analyze:** Computes basic statistics (min, max, mean, std) and correlations  
3. **AI Summary:** Sends summary statistics to ChatGPT for domain-specific insights, detecting:
   - Nozzle and bed temperature fluctuations  
   - Feedrate irregularities  
   - Cooling or fan-related issues  
   - Motion or alignment drift  
4. **Visualize:** Generates an interactive HTML dashboard with plots and AI insights  

---

## Performance Expectation

| Step | Typical Time |
|------|---------------|
| Unzip & load CSV | < 1 s |
| Parse & preprocess | < 0.5 s |
| Plot rendering | ~2 s |
| AI analysis | 2–5 s (depends on model and network) |

**Total expected time:** ~6–8 seconds per 1 MB dataset

---

## Example Data

Example CSV structure:

```csv
Timestamp,NozzleTemp,BedTemp,Feedrate,FanSpeed
2024-09-17 10:00:00,205,60,1200,100
2024-09-17 10:00:10,208,60,1180,95
2024-09-17 10:00:20,210,61,1150,90
```

---

## Design Notes

### Assumptions

- Input files are `.csv` logs from 3D printers  
- Columns represent attributes (temperature, speed, etc.)  
- Rows represent time samples or print stages  

### Requirements

- < 10 s total runtime for ≤ 1 MB logs  
- Accurate column/row parsing  
- Interactive visualization (zoom, hover, toggle)  
- AI-assisted summary of log anomalies  
- Minimal setup, platform-agnostic design  

### Research Sources

- Assistance from ChatGPT for Python script development 
- [Computer Vision in 3D Printing Defect Detection (Polito Thesis)](https://webthesis.biblio.polito.it/secure/25499/1/tesi.pdf)  
- Experiments with real CSV log files from consumer printers  

---

## Author

Developed as part of an engineering design project for 3D printer log analysis and AI-assisted diagnostics.

