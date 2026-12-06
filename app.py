import gradio as gr
import pandas as pd
from data_processor import (
    load_data,
    get_dataset_info,
    get_data_preview,
    get_column_types,
    get_numerical_statistics,
    get_categorical_statistics,
    get_missing_value_report,
    get_correlation_matrix,
    get_value_counts,
    apply_filters
)
from visualizations import (
    LineChartStrategy,
    HistogramStrategy,
    BarChartStrategy,
    ScatterPlotStrategy
)
from insights import (
    get_top_bottom_performers,
    analyze_trend,
    detect_anomalies
)
from utils import export_csv, export_chart

CHART_STRATEGIES = {
    "Line Chart": LineChartStrategy(),
    "Histogram": HistogramStrategy(),
    "Bar Chart": BarChartStrategy(),
    "Scatter Plot": ScatterPlotStrategy()
}

TIME_FREQUENCIES = {
    "Daily": "D",
    "Monthly": "MS",
    "Yearly": "YS"
}

AGGREGATION_CHOICES = ["sum", "mean", "count", "median"]

DATA_SOURCE_CHOICES = ["Original Dataset", "Filtered Dataset"]

DEFAULT_PREVIEW_ROWS = 5
MAX_PREVIEW_ROWS = 100

DEFAULT_BINS = 30
MIN_BINS = 5
MAX_BINS = 100

def handle_upload(file_path, n, position):
    """Load a dataset and return its information and preview."""

    try:
        df = load_data(file_path)

        rows, columns, info = get_dataset_info(df)

        preview = get_data_preview(df, int(n), position)

        return (
            "Dataset loaded successfully!",
            rows,
            columns,
            info,
            preview,
            df
        )

    except ValueError as e:
        return (
            f"Error: {e}",
            0,
            0,
            pd.DataFrame(),
            pd.DataFrame(),
            None
        )


def update_preview(df, n, position):
    """Update the data preview using the stored dataset."""

    if df is None:
        return pd.DataFrame()

    return get_data_preview(df, int(n), position)


def handle_statistics(df):
    """Generate summary statistics for the stored dataset."""

    if df is None:
        return (
            "Error: Please upload a dataset first.",
            pd.DataFrame(),
            pd.DataFrame(),
            pd.DataFrame(),
            pd.DataFrame(),
            gr.Dropdown(choices=[], value=None),
            pd.DataFrame()
        )

    numerical = get_numerical_statistics(df)
    categorical = get_categorical_statistics(df)
    missing = get_missing_value_report(df)
    correlation = get_correlation_matrix(df)

    if not correlation.empty:
        correlation.index.name = "Column"
        correlation = correlation.reset_index()

    categorical_columns = get_column_types(df)["categorical"]

    return (
        "Statistics generated successfully!",
        numerical,
        categorical,
        missing,
        correlation,
        gr.Dropdown(
            choices=categorical_columns,
            value=None
        ),
        pd.DataFrame()
    )


def handle_value_counts(df, column):
    """Generate value counts for the selected categorical column."""

    if df is None or column not in df.columns:
        return pd.DataFrame(columns=["Value", "Count"])

    return get_value_counts(df, column)


def reset_statistics():
    """Clear statistics when a new dataset is loaded."""

    return (
        "",
        pd.DataFrame(),
        pd.DataFrame(),
        pd.DataFrame(),
        pd.DataFrame(),
        gr.Dropdown(choices=[], value=None),
        pd.DataFrame(columns=["Value", "Count"])
    )


def initialize_filter_columns(df):
    """Initialize filter column choices based on the dataset."""

    if df is None:
        return (
            gr.Dropdown(choices=[], value=None),
            gr.Dropdown(choices=[], value=None),
            gr.Dropdown(choices=[], value=None)
        )

    column_types = get_column_types(df)

    return (
        gr.Dropdown(
            choices=column_types["numerical"],
            value=None
        ),
        gr.Dropdown(
            choices=column_types["categorical"],
            value=None
        ),
        gr.Dropdown(
            choices=column_types["datetime"],
            value=None
        )
    )


def initialize_numerical_range(df, column):
    """Initialize the minimum and maximum values."""

    if df is None or column not in df.columns:
        return None, None

    return df[column].min(), df[column].max()


def initialize_categorical_values(df, column):
    """Initialize the available categorical values."""

    if df is None or column not in df.columns:
        return gr.Dropdown(choices=[], value=[])

    values = df[column].dropna().unique().tolist()

    return gr.Dropdown(
        choices=values,
        value=[]
    )


def initialize_date_range(df, column):
    """Initialize the start and end dates."""

    if df is None or column not in df.columns:
        return None, None

    start = df[column].min()
    end = df[column].max()

    return str(start.date()), str(end.date())


def handle_filters(
    df,
    numerical_enabled,
    numerical_column,
    min_value,
    max_value,
    categorical_enabled,
    categorical_column,
    categorical_values,
    date_enabled,
    date_column,
    start_date,
    end_date
):
    """Apply selected filters and return filtering results."""

    if df is None:
        return (
            "Error: Please upload a dataset first.",
            0, 0, 0,
            pd.DataFrame(),
            None
        )

    numerical_filter = None
    categorical_filter = None
    date_filter = None

    if numerical_enabled and numerical_column:
        numerical_filter = (
            numerical_column, min_value, max_value
        )

    if categorical_enabled and categorical_column:
        categorical_filter = (
            categorical_column, categorical_values
        )

    if date_enabled and date_column and start_date and end_date:
        date_filter = (
            date_column, start_date, end_date
        )

    try:
        result = apply_filters(
            df,
            numerical_filter,
            categorical_filter,
            date_filter
        )

        original_count = len(df)
        filtered_count = len(result)
        percentage = round(
            filtered_count / original_count * 100, 2
        )

        return (
            "Filters applied successfully!",
            original_count,
            filtered_count,
            percentage,
            get_data_preview(result),
            result
        )

    except (ValueError, TypeError) as e:
        return (
            f"Error: {e}",
            len(df), None, None,
            pd.DataFrame(),
            None
        )


def reset_filters():
    """Reset all filter controls to their default values."""

    return (
        False, None, None, None,
        False, None, [],
        False, None, None, None
    )


def initialize_filter_results(df):
    """Initialize filtering results with no active filters."""

    return handle_filters(
        df,
        False, None, None, None,
        False, None, [],
        False, None, None, None
    )


def update_chart_configuration(chart_type):
    """Update visible controls based on the selected chart type."""

    return (
        gr.Dropdown(
            visible=chart_type != "Histogram"
        ),
        gr.Dropdown(
            visible=chart_type in ["Line Chart", "Bar Chart"]
        ),
        gr.Dropdown(
            visible=chart_type == "Line Chart"
        ),
        gr.Slider(
            visible=chart_type == "Histogram"
        )
    )


def initialize_chart_columns(df, chart_type):
    """Initialize column choices for the selected chart type."""

    if df is None:
        return (
            gr.Dropdown(choices=[], value=None),
            gr.Dropdown(choices=[], value=None)
        )

    column_types = get_column_types(df)

    numerical = column_types["numerical"]
    categorical = column_types["categorical"]
    datetime = column_types["datetime"]

    if chart_type == "Line Chart":
        x_choices = datetime
        y_choices = numerical

    elif chart_type == "Histogram":
        x_choices = numerical
        y_choices = []

    elif chart_type == "Bar Chart":
        x_choices = categorical
        y_choices = numerical

    else:
        x_choices = numerical
        y_choices = numerical

    return (
        gr.Dropdown(choices=x_choices, value=None),
        gr.Dropdown(choices=y_choices, value=None)
    )


def handle_visualization(
    df,
    filtered_df,
    data_source,
    chart_type,
    x_column,
    y_column,
    aggregation,
    frequency,
    bins
):
    """Generate a chart using the selected visualization strategy."""

    if data_source == "Filtered Dataset":
        data = filtered_df
    else:
        data = df

    if data is None or data.empty:
        return "Error: No data available.", None, None

    if not x_column:
        return "Error: Please select an X-axis column.", None, None

    if chart_type != "Histogram" and not y_column:
        return "Error: Please select a Y-axis column.", None, None

    try:
        strategy = CHART_STRATEGIES[chart_type]

        fig = strategy.create_chart(
            data,
            x_column=x_column,
            y_column=y_column,
            column=x_column,
            aggregation=aggregation,
            frequency=TIME_FREQUENCIES[frequency],
            bins=int(bins)
        )

        return "Chart generated successfully!", fig, fig

    except (ValueError, TypeError, KeyError) as e:
        return f"Error: {e}", None, None


def update_insight_configuration(insight_type):
    """Update visible controls based on the selected insight type."""

    return (
        gr.Dropdown(
            visible=insight_type == "Top & Bottom Performers"
        ),
        gr.Dropdown(
            visible=insight_type == "Trend Analysis"
        ),
        gr.Dropdown(
            visible=insight_type != "Anomaly Detection"
        ),
        gr.Dropdown(
            visible=insight_type == "Trend Analysis"
        )
    )


def initialize_insight_columns(df):
    """Initialize column choices for insight analysis."""

    if df is None:
        return (
            gr.Dropdown(choices=[], value=None),
            gr.Dropdown(choices=[], value=None),
            gr.Dropdown(choices=[], value=None)
        )

    column_types = get_column_types(df)

    return (
        gr.Dropdown(
            choices=column_types["categorical"],
            value=None
        ),
        gr.Dropdown(
            choices=column_types["datetime"],
            value=None
        ),
        gr.Dropdown(
            choices=column_types["numerical"],
            value=None
        )
    )


def handle_insights(
    df,
    filtered_df,
    data_source,
    insight_type,
    categorical_column,
    date_column,
    numerical_column,
    aggregation,
    frequency
):
    """Generate insights based on the selected analysis type."""

    if data_source == "Filtered Dataset":
        data = filtered_df
    else:
        data = df

    if data is None or data.empty:
        return "Error: No data available.", pd.DataFrame()

    if not numerical_column:
        return "Error: Please select a numerical column.", pd.DataFrame()

    try:
        if insight_type == "Top & Bottom Performers":
            if not categorical_column:
                raise ValueError("Please select a categorical column.")

            return get_top_bottom_performers(
                data,
                categorical_column,
                numerical_column,
                aggregation
            )

        elif insight_type == "Trend Analysis":
            if not date_column:
                raise ValueError("Please select a date column.")

            return analyze_trend(
                data,
                date_column,
                numerical_column,
                aggregation,
                TIME_FREQUENCIES[frequency]
            )

        else:
            return detect_anomalies(
                data,
                numerical_column
            )

    except (ValueError, TypeError, KeyError) as e:
        return f"Error: {e}", pd.DataFrame()


def handle_csv_export(df):
    """Export filtered data and return the downloadable file."""

    try:
        file_path = export_csv(df)

        return "CSV exported successfully!", file_path

    except (ValueError, OSError) as e:
        return f"Error: {e}", None


def handle_chart_export(fig):
    """Export the generated chart as a downloadable PNG file."""

    try:
        file_path = export_chart(fig)

        return "Chart exported successfully!", file_path

    except (ValueError, OSError) as e:
        return f"Error: {e}", None


def create_dashboard():
    """Create the Business Intelligence Dashboard."""

    with gr.Blocks() as demo:
        dataset_state = gr.State(value=None)
        filtered_state = gr.State(value=None)
        chart_state = gr.State(value=None)
        gr.Markdown("# Business Intelligence Dashboard")
        gr.Markdown("Explore and analyze e-commerce and retail data.")

        with gr.Tab("Data Upload"):
            gr.Markdown("## Upload and Preview Data")

            file_input = gr.File(
                label="Upload CSV or Excel File",
                file_types=[".csv", ".xlsx", ".xls"],
                type="filepath"
            )

            load_button = gr.Button(
                "Load Dataset",
                variant="primary"
            )

            upload_status = gr.Markdown()

            with gr.Row():
                row_count = gr.Number(
                    label="Total Rows",
                    interactive=False
                )

                column_count = gr.Number(
                    label="Total Columns",
                    interactive=False
                )

            gr.Markdown("### Column Information")

            column_info = gr.Dataframe(
                headers=["Column", "Data Type"],
                interactive=False
            )

            gr.Markdown("### Data Preview")

            with gr.Row():
                preview_rows = gr.Slider(
                    minimum=1,
                    maximum=100,
                    value=5,
                    step=1,
                    label="Number of Rows"
                )

                preview_position = gr.Radio(
                    choices=["First", "Last"],
                    value="First",
                    label="Preview Position"
                )

            data_preview = gr.Dataframe(
                label="Dataset Preview",
                interactive=False
            )

            load_button.click(
                fn=handle_upload,
                inputs=[
                    file_input,
                    preview_rows,
                    preview_position
                ],
                outputs=[
                    upload_status,
                    row_count,
                    column_count,
                    column_info,
                    data_preview,
                    dataset_state
                ]
            )

            preview_rows.change(
                fn=update_preview,
                inputs=[
                    dataset_state,
                    preview_rows,
                    preview_position
                ],
                outputs=data_preview
            )

            preview_position.change(
                fn=update_preview,
                inputs=[
                    dataset_state,
                    preview_rows,
                    preview_position
                ],
                outputs=data_preview
            )

        with gr.Tab("Statistics"):
            gr.Markdown("## Summary Statistics")

            statistics_button = gr.Button(
                "Generate Statistics",
                variant="primary"
            )

            statistics_status = gr.Markdown()

            gr.Markdown("### Numerical Statistics")

            numerical_table = gr.Dataframe(
                label="Numerical Summary",
                interactive=False
            )

            gr.Markdown("### Categorical Statistics")

            categorical_table = gr.Dataframe(
                label="Categorical Summary",
                interactive=False
            )

            gr.Markdown("### Value Counts")

            categorical_column = gr.Dropdown(
                choices=[],
                label="Select Categorical Column",
                interactive=True
            )

            value_counts_table = gr.Dataframe(
                headers=["Value", "Count"],
                interactive=False
            )

            gr.Markdown("### Missing Value Report")

            missing_table = gr.Dataframe(
                label="Missing Values",
                interactive=False
            )

            gr.Markdown("### Correlation Matrix")

            correlation_table = gr.Dataframe(
                label="Pearson Correlation",
                interactive=False
            )
            statistics_button.click(
                fn=handle_statistics,
                inputs=[dataset_state],
                outputs=[
                    statistics_status,
                    numerical_table,
                    categorical_table,
                    missing_table,
                    correlation_table,
                    categorical_column,
                    value_counts_table
                ]
            )
            categorical_column.change(
                fn=handle_value_counts,
                inputs=[
                    dataset_state,
                    categorical_column
                ],
                outputs=value_counts_table
            )

        with gr.Tab("Filter & Explore"):
            gr.Markdown("## Interactive Data Filtering")

            gr.Markdown("### Numerical Filter")

            numerical_enabled = gr.Checkbox(
                label="Enable Numerical Filter",
                value=False
            )

            numerical_filter_column = gr.Dropdown(
                choices=[],
                label="Numerical Column",
                interactive=True
            )

            with gr.Row():
                min_value = gr.Number(
                    label="Minimum Value"
                )

                max_value = gr.Number(
                    label="Maximum Value"
                )

            gr.Markdown("### Categorical Filter")

            categorical_enabled = gr.Checkbox(
                label="Enable Categorical Filter",
                value=False
            )

            categorical_filter_column = gr.Dropdown(
                choices=[],
                label="Categorical Column",
                interactive=True
            )

            categorical_values = gr.Dropdown(
                choices=[],
                multiselect=True,
                label="Select Values",
                interactive=True
            )

            gr.Markdown("### Date Filter")

            date_enabled = gr.Checkbox(
                label="Enable Date Filter",
                value=False
            )

            date_filter_column = gr.Dropdown(
                choices=[],
                label="Date Column",
                interactive=True
            )

            with gr.Row():
                start_date = gr.DateTime(
                    label="Start Date",
                    include_time=False,
                    type="string"
                )

                end_date = gr.DateTime(
                    label="End Date",
                    include_time=False,
                    type="string"
                )

            reset_filters_button = gr.Button("Reset Filters")

            filter_status = gr.Markdown()

            gr.Markdown("### Filtering Results")

            with gr.Row():
                original_rows = gr.Number(
                    label="Original Rows",
                    interactive=False
                )

                filtered_rows = gr.Number(
                    label="Filtered Rows",
                    interactive=False
                )

                remaining_percentage = gr.Number(
                    label="Remaining Percentage (%)",
                    interactive=False
                )

            filtered_preview = gr.Dataframe(
                label="Filtered Data Preview",
                interactive=False
            )
            gr.Markdown("### Export Filtered Data")

            export_csv_button = gr.Button(
                "Export Filtered Data (CSV)"
            )

            csv_export_status = gr.Markdown()

            csv_download = gr.File(
                label="Download CSV",
                interactive=False
            )

        with gr.Tab("Visualizations"):
            gr.Markdown("## Data Visualizations")

            chart_data_source = gr.Radio(
                choices=DATA_SOURCE_CHOICES,
                value="Original Dataset",
                label="Data Source",
                interactive=True
            )

            chart_type = gr.Dropdown(
                choices=[
                    "Line Chart",
                    "Histogram",
                    "Bar Chart",
                    "Scatter Plot"
                ],
                value="Line Chart",
                label="Chart Type",
                interactive=True
            )

            gr.Markdown("### Chart Configuration")

            chart_x_column = gr.Dropdown(
                choices=[],
                label="X-axis Column",
                interactive=True
            )

            chart_y_column = gr.Dropdown(
                choices=[],
                label="Y-axis Column",
                interactive=True
            )

            chart_aggregation = gr.Dropdown(
                choices=AGGREGATION_CHOICES,
                value="sum",
                label="Aggregation",
                interactive=True
            )

            chart_frequency = gr.Dropdown(
                choices=list(TIME_FREQUENCIES),
                value="Monthly",
                label="Time Frequency",
                interactive=True
            )

            chart_bins = gr.Slider(
                minimum=MIN_BINS,
                maximum=MAX_BINS,
                value=DEFAULT_BINS,
                step=1,
                label="Number of Bins",
                visible=False,
                interactive=True
            )

            generate_chart_button = gr.Button(
                "Generate Chart",
                variant="primary"
            )

            chart_status = gr.Markdown()

            chart_output = gr.Plot(
                label="Generated Chart"
            )
            gr.Markdown("### Export Chart")

            export_chart_button = gr.Button(
                "Export Chart (PNG)"
            )

            chart_export_status = gr.Markdown()

            chart_download = gr.File(
                label="Download PNG",
                interactive=False
            )

        with gr.Tab("Insights"):
            gr.Markdown("## Automated Business Insights")

            insight_data_source = gr.Radio(
                choices=DATA_SOURCE_CHOICES,
                value="Original Dataset",
                label="Data Source",
                interactive=True
            )

            insight_type = gr.Dropdown(
                choices=[
                    "Top & Bottom Performers",
                    "Trend Analysis",
                    "Anomaly Detection"
                ],
                value="Top & Bottom Performers",
                label="Insight Type",
                interactive=True
            )

            gr.Markdown("### Insight Configuration")

            insight_categorical_column = gr.Dropdown(
                choices=[],
                label="Categorical Column",
                interactive=True
            )

            insight_date_column = gr.Dropdown(
                choices=[],
                label="Date Column",
                visible=False,
                interactive=True
            )

            insight_numerical_column = gr.Dropdown(
                choices=[],
                label="Numerical Column",
                interactive=True
            )

            insight_aggregation = gr.Dropdown(
                choices=AGGREGATION_CHOICES,
                value="sum",
                label="Aggregation",
                interactive=True
            )

            insight_frequency = gr.Dropdown(
                choices=list(TIME_FREQUENCIES),
                value="Monthly",
                label="Time Frequency",
                visible=False,
                interactive=True
            )

            generate_insights_button = gr.Button(
                "Generate Insights",
                variant="primary"
            )

            gr.Markdown("### Generated Insights")

            insight_summary = gr.Markdown()

            insight_table = gr.Dataframe(
                label="Analysis Results",
                interactive=False
            )

        dataset_state.change(
            fn=reset_statistics,
            inputs=None,
            outputs=[
                statistics_status,
                numerical_table,
                categorical_table,
                missing_table,
                correlation_table,
                categorical_column,
                value_counts_table
            ]
        )
        
        dataset_state.change(
            fn=initialize_filter_columns,
            inputs=[dataset_state],
            outputs=[
                numerical_filter_column,
                categorical_filter_column,
                date_filter_column
            ]
        )

        numerical_filter_column.change(
            fn=initialize_numerical_range,
            inputs=[dataset_state, numerical_filter_column],
            outputs=[min_value, max_value]
        )

        categorical_filter_column.change(
            fn=initialize_categorical_values,
            inputs=[dataset_state, categorical_filter_column],
            outputs=[categorical_values]
        )

        date_filter_column.change(
            fn=initialize_date_range,
            inputs=[dataset_state, date_filter_column],
            outputs=[start_date, end_date]
        )

        filter_inputs = [
            dataset_state,
            numerical_enabled,
            numerical_filter_column,
            min_value,
            max_value,
            categorical_enabled,
            categorical_filter_column,
            categorical_values,
            date_enabled,
            date_filter_column,
            start_date,
            end_date
        ]

        filter_outputs = [
            filter_status,
            original_rows,
            filtered_rows,
            remaining_percentage,
            filtered_preview,
            filtered_state
        ]

        for component in filter_inputs[1:]:
            component.change(
                fn=handle_filters,
                inputs=filter_inputs,
                outputs=filter_outputs
            )

        reset_filters_button.click(
            fn=reset_filters,
            inputs=None,
            outputs=filter_inputs[1:]
        )

        dataset_state.change(
            fn=reset_filters,
            inputs=None,
            outputs=filter_inputs[1:]
        )

        dataset_state.change(
            fn=initialize_filter_results,
            inputs=[dataset_state],
            outputs=filter_outputs
        )

        chart_type.change(
            fn=update_chart_configuration,
            inputs=[chart_type],
            outputs=[
                chart_y_column,
                chart_aggregation,
                chart_frequency,
                chart_bins
            ]
        )

        chart_type.change(
            fn=initialize_chart_columns,
            inputs=[dataset_state, chart_type],
            outputs=[
                chart_x_column,
                chart_y_column
            ]
        )

        dataset_state.change(
            fn=initialize_chart_columns,
            inputs=[dataset_state, chart_type],
            outputs=[
                chart_x_column,
                chart_y_column
            ]
        )

        generate_chart_button.click(
            fn=handle_visualization,
            inputs=[
                dataset_state,
                filtered_state,
                chart_data_source,
                chart_type,
                chart_x_column,
                chart_y_column,
                chart_aggregation,
                chart_frequency,
                chart_bins
            ],
            outputs=[
                chart_status,
                chart_output,
                chart_state
            ]
        )

        insight_type.change(
            fn=update_insight_configuration,
            inputs=[insight_type],
            outputs=[
                insight_categorical_column,
                insight_date_column,
                insight_aggregation,
                insight_frequency
            ]
        )

        dataset_state.change(
            fn=initialize_insight_columns,
            inputs=[dataset_state],
            outputs=[
                insight_categorical_column,
                insight_date_column,
                insight_numerical_column
            ]
        )

        generate_insights_button.click(
            fn=handle_insights,
            inputs=[
                dataset_state,
                filtered_state,
                insight_data_source,
                insight_type,
                insight_categorical_column,
                insight_date_column,
                insight_numerical_column,
                insight_aggregation,
                insight_frequency
            ],
            outputs=[
                insight_summary,
                insight_table
            ]
        )

        export_csv_button.click(
            fn=handle_csv_export,
            inputs=[filtered_state],
            outputs=[
                csv_export_status,
                csv_download
            ]
        )

        export_chart_button.click(
            fn=handle_chart_export,
            inputs=[chart_state],
            outputs=[
                chart_export_status,
                chart_download
            ]
        )

    return demo

if __name__ == "__main__":
    demo = create_dashboard()
    demo.launch()