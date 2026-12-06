import pandas as pd

DEFAULT_AGGREGATION = "sum"
DEFAULT_FREQUENCY = "MS"
IQR_MULTIPLIER = 1.5
LOWER_QUANTILE = 0.25
UPPER_QUANTILE = 0.75

def get_top_bottom_performers(
    df,
    categorical_column,
    numerical_column,
    aggregation=DEFAULT_AGGREGATION
):
    """Identify the highest and lowest performing categories."""

    data = df.groupby(
        categorical_column
    )[numerical_column].agg(aggregation)

    data = data.dropna().sort_values(ascending=False)

    if data.empty:
        raise ValueError("No data available for analysis.")

    top_category = data.index[0]
    top_value = data.iloc[0]

    bottom_category = data.index[-1]
    bottom_value = data.iloc[-1]

    summary = (
        f"Top Performer: {top_category} "
        f"({aggregation} of {numerical_column}: "
        f"{top_value:,.2f})\n\n"
        f"Bottom Performer: {bottom_category} "
        f"({aggregation} of {numerical_column}: "
        f"{bottom_value:,.2f})"
    )

    table = data.reset_index()

    return summary, table

def analyze_trend(
    df,
    date_column,
    numerical_column,
    aggregation=DEFAULT_AGGREGATION,
    frequency=DEFAULT_FREQUENCY
):
    """Analyze the overall change of a numerical value over time."""

    data = df.groupby(
        pd.Grouper(key=date_column, freq=frequency)
    )[numerical_column].agg(aggregation)

    data = data.dropna().sort_index()

    if len(data) < 2:
        raise ValueError("At least two time periods are required.")

    first_value = data.iloc[0]
    last_value = data.iloc[-1]

    change = last_value - first_value

    if first_value != 0:
        percentage = change / abs(first_value) * 100
        percentage_text = f"{percentage:+.2f}%"
    else:
        percentage_text = "N/A"

    if change > 0:
        trend = "Increasing"
    elif change < 0:
        trend = "Decreasing"
    else:
        trend = "Stable"

    summary = (
        f"First Period Value: {first_value:,.2f}\n\n"
        f"Last Period Value: {last_value:,.2f}\n\n"
        f"Overall Change: {percentage_text}\n\n"
        f"Trend Direction: {trend}"
    )

    table = data.reset_index()

    return summary, table

def detect_anomalies(df, numerical_column):
    """Detect numerical outliers using the IQR method."""

    data = df[numerical_column].dropna()

    if data.empty:
        raise ValueError("No data available for analysis.")

    q1 = data.quantile(LOWER_QUANTILE)
    q3 = data.quantile(UPPER_QUANTILE)

    iqr = q3 - q1

    lower_bound = q1 - IQR_MULTIPLIER * iqr
    upper_bound = q3 + IQR_MULTIPLIER * iqr

    anomalies = df[
        (df[numerical_column] < lower_bound) |
        (df[numerical_column] > upper_bound)
    ]

    anomaly_count = len(anomalies)
    percentage = anomaly_count / len(data) * 100

    summary = (
        f"Analyzed Column: {numerical_column}\n\n"
        f"Lower Bound: {lower_bound:,.2f}\n\n"
        f"Upper Bound: {upper_bound:,.2f}\n\n"
        f"Total Anomalies: {anomaly_count:,}\n\n"
        f"Anomaly Percentage: {percentage:.2f}%"
    )

    return summary, anomalies