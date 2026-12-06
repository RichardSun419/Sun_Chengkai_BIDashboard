# Business Intelligence Dashboard

## Project Overview

This project is an interactive Business Intelligence dashboard designed for e-commerce and retail data analysis. It allows users to upload datasets, explore data, apply filters, generate visualizations, discover business insights, and export analysis results through a user-friendly Gradio interface.

The application is developed using Python, pandas, Gradio, and Matplotlib.

## Features

### Data Upload and Validation

- Upload CSV and Excel files.
- Display dataset dimensions, column names, and data types.
- Preview the first or last N rows.
- Handle common file validation errors.

### Summary Statistics

- Numerical and categorical statistics.
- Value counts for categorical columns.
- Missing value reports.
- Pearson correlation matrix.

### Interactive Filtering

- Numerical range filtering.
- Categorical multi-selection filtering.
- Date range filtering.
- Real-time row count updates and filtered data previews.

### Data Visualizations

- Time series line charts.
- Histograms.
- Bar charts.
- Scatter plots.
- User-selected columns and aggregation methods.
- Support for original and filtered datasets.

The visualization module uses the Strategy Design Pattern to organize different chart generation algorithms.

### Automated Insights

- Top and bottom performers.
- Trend analysis.
- Anomaly detection using the Interquartile Range (IQR) method.

### Export Functionality

- Export filtered datasets as CSV files.
- Export generated charts as PNG images.

## Project Structure

```text
Sun_Chengkai_BIDashboard/
├── app.py
├── data_processor.py
├── visualizations.py
├── insights.py
├── utils.py
├── requirements.txt
├── README.md
└── data/
    ├── superstore.csv
    └── online_retail.xlsx
```

- `app.py`: Main Gradio application and event handling.
- `data_processor.py`: Data loading, validation, statistics, and filtering.
- `visualizations.py`: Chart generation using the Strategy Design Pattern.
- `insights.py`: Automated business insight generation.
- `utils.py`: CSV and PNG export functions.
- `data/`: Sample datasets for testing and demonstration.

## Installation

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Running the Application

Run the following command from the project directory:

```bash
python app.py
```

Open the local URL displayed in the terminal to access the dashboard.

## Sample Datasets

Two sample datasets are provided for testing and demonstrating the dashboard:

- Superstore Dataset
- Online Retail Dataset

Both datasets contain retail transaction data suitable for business analysis.