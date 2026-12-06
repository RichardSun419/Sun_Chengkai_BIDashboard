from pathlib import Path

import pandas as pd


def load_data(file_path):
    """Load and validate a CSV or Excel dataset."""

    if not file_path:
        raise ValueError("Please upload a file.")

    path = Path(file_path)

    if not path.is_file():
        raise ValueError("File not found.")

    extension = path.suffix.lower()

    if extension not in (".csv", ".xlsx", ".xls"):
        raise ValueError("Please upload a CSV or Excel file.")

    try:
        if extension == ".csv":
            try:
                df = pd.read_csv(path, encoding="utf-8")
            except UnicodeDecodeError:
                df = pd.read_csv(path, encoding="cp1252")
        else:
            df = pd.read_excel(path)

    except pd.errors.EmptyDataError:
        raise ValueError("The dataset is empty.")

    except Exception as e:
        raise ValueError(f"Unable to read the file: {e}")

    if df.empty:
        raise ValueError("The dataset is empty.")

    return convert_dates(df)

def convert_dates(df):
    """Detect and convert date columns to datetime type."""

    df = df.copy()

    for column in df.columns:
        if "date" in column.lower():
            if not pd.api.types.is_numeric_dtype(df[column]):
                converted = pd.to_datetime(
                    df[column],
                    format="mixed",
                    errors="coerce"
                )

                if converted.notna().sum() > 0:
                    df[column] = converted

    return df

def get_column_types(df):
    """Classify columns by their data types."""

    numerical = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical = df.select_dtypes(
        include=["object", "string", "category", "bool"]
    ).columns.tolist()

    datetime = df.select_dtypes(
        include=["datetime", "datetimetz"]
    ).columns.tolist()

    return {
        "numerical": numerical,
        "categorical": categorical,
        "datetime": datetime
    }

def get_dataset_info(df):
    """Return basic information about the dataset."""

    rows, columns = df.shape

    column_info = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).tolist()
    })

    return rows, columns, column_info

def get_data_preview(df, n=5, position="First"):
    """Return the first or last n rows of the dataset."""

    if position == "Last":
        return df.tail(n)

    return df.head(n)

def get_numerical_statistics(df):
    """Calculate summary statistics for numerical columns."""

    numerical_columns = get_column_types(df)["numerical"]

    if not numerical_columns:
        return pd.DataFrame()

    statistics = df[numerical_columns].describe().T

    statistics = statistics.rename(
        columns={"50%": "median"}
    )

    statistics.index.name = "Column"

    return statistics.reset_index().round(4)

def get_categorical_statistics(df):
    """Calculate summary statistics for categorical columns."""

    categorical_columns = get_column_types(df)["categorical"]

    if not categorical_columns:
        return pd.DataFrame()

    statistics = df[categorical_columns].describe().T

    statistics = statistics.rename(columns={
        "count": "Count",
        "unique": "Unique Values",
        "top": "Mode",
        "freq": "Frequency"
    })

    statistics.index.name = "Column"

    return statistics.reset_index()

def get_value_counts(df, column):
    """Calculate the frequency of each value in a column."""

    if column not in df.columns:
        raise ValueError("Invalid column name.")

    counts = df[column].value_counts()

    result = counts.reset_index()
    result.columns = ["Value", "Count"]

    return result

def get_missing_value_report(df):
    """Generate a missing value report for all columns."""

    missing_counts = df.isna().sum()

    report = pd.DataFrame({
        "Column": df.columns,
        "Non-Missing Count": len(df) - missing_counts.values,
        "Missing Count": missing_counts.values,
        "Missing Percentage": (
            missing_counts.values / len(df) * 100
        ).round(2)
    })

    return report.sort_values(
        by="Missing Count",
        ascending=False
    ).reset_index(drop=True)

def get_correlation_matrix(df):
    """Calculate the correlation matrix for numerical columns."""

    numerical_columns = get_column_types(df)["numerical"]

    if len(numerical_columns) < 2:
        return pd.DataFrame()

    correlation = df[numerical_columns].corr()

    return correlation.round(4)

def filter_numerical(df, column, min_value, max_value):
    """Filter rows based on a numerical range."""

    if column not in get_column_types(df)["numerical"]:
        raise ValueError("Invalid numerical column.")

    if min_value > max_value:
        raise ValueError("Minimum cannot exceed maximum.")

    filtered_df = df[
        (df[column] >= min_value) &
        (df[column] <= max_value)
    ]

    return filtered_df

def filter_categorical(df, column, selected_values):
    """Filter rows based on selected categorical values."""

    if column not in get_column_types(df)["categorical"]:
        raise ValueError("Invalid categorical column.")

    filtered_df = df[df[column].isin(selected_values)]

    return filtered_df

def filter_date(df, column, start_date, end_date):
    """Filter rows based on a date range."""

    if column not in get_column_types(df)["datetime"]:
        raise ValueError("Invalid date column.")

    start = pd.Timestamp(start_date).normalize()
    end = pd.Timestamp(end_date).normalize()

    if start > end:
        raise ValueError("Start date cannot exceed end date.")

    filtered_df = df[
        (df[column] >= start) &
        (df[column] < end + pd.Timedelta(days=1))
    ]

    return filtered_df

def apply_filters(
    df,
    numerical_filter=None,
    categorical_filter=None,
    date_filter=None
):
    """Apply multiple optional filters to a dataset."""

    filtered_df = df

    if numerical_filter is not None:
        filtered_df = filter_numerical(
            filtered_df, *numerical_filter
        )

    if categorical_filter is not None:
        filtered_df = filter_categorical(
            filtered_df, *categorical_filter
        )

    if date_filter is not None:
        filtered_df = filter_date(
            filtered_df, *date_filter
        )

    return filtered_df