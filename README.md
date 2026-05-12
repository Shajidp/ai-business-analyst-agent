# AI Business Analyst Agent

## Overview

AI Business Analyst Agent is a Streamlit-based analytics tool that allows users to upload a CSV or Excel business dataset and receive automated data profiling, data quality checks, exploratory data analysis, rule-based business insights, business recommendations, and a downloadable report.

This project is designed as a portfolio project for Business Analyst, Data Analyst, BI Analyst, and AI-assisted analytics roles.

---

## Business Problem

Business teams often work with raw datasets but may not always have immediate access to an analyst. This tool helps users quickly understand their data, identify data quality issues, discover business patterns, and receive practical recommendations.

The goal is to automate the first layer of business analysis in a clear, practical, and recruiter-friendly way.

---

## Planned Features

- Upload CSV and Excel files
- Preview uploaded business data
- Detect column types automatically
- Summarize dataset structure
- Check missing values and duplicates
- Perform automated exploratory data analysis
- Generate rule-based business insights
- Recommend business actions
- Create a downloadable business report

---

## Tech Stack

| Tool | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application framework |
| Pandas | Data analysis and manipulation |
| NumPy | Numerical calculations |
| Plotly | Interactive charts |
| OpenPyXL | Excel file handling and report generation |

---

## Project Structure

```text
ai-business-analyst-agent/
│
├── app/
│   └── streamlit_app.py          # Main Streamlit app entry point
│
├── src/
│   ├── data_loader.py            # File upload and loading logic
│   ├── data_profiler.py          # Data profiling logic
│   ├── data_quality.py           # Data quality checks
│   ├── eda_engine.py             # Automated EDA and visualizations
│   ├── insight_engine.py         # Rule-based business insight generation
│   ├── recommendation_engine.py  # Business action recommendations
│   └── report_generator.py       # Downloadable report creation
│
├── sample_data/
│   └── sample_sales_data.csv     # Sample dataset for testing
│
├── reports/                      # Generated reports folder
├── assets/                       # Optional assets such as screenshots
│
├── n8n_docs/
│   └── workflow_idea.md          # Placeholder for future n8n automation
│
├── README.md                     # Project documentation
├── prompt_engineering_log.md     # Prompt log for project development
├── requirements.txt              # Project dependencies
└── .gitignore                    # Git ignore rules
```

---

## Rule-Based Insight Generation

This project does not use paid APIs or external LLM keys.

Insights and recommendations are generated using rule-based business logic. This means the app analyzes patterns in the dataset and creates insights based on clear conditions, such as:

- high missing values
- duplicate records
- top-performing categories
- low-profit areas
- revenue concentration
- discount impact
- regional performance differences

---

## Project Status

In development.

Current stage:

- Project structure created
- Foundation files being prepared
- Core Streamlit app not yet built

---

## Future Extension: n8n Automation

After the core app is complete, this project may include an n8n workflow automation extension.

Possible workflow ideas:

- automated report delivery by email
- Google Drive file upload triggering analysis
- weekly business report automation
- Slack or email notification when reports are generated