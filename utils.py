from pathlib import Path
from tempfile import mkdtemp

CSV_FILENAME = "filtered_data.csv"
PNG_FILENAME = "chart.png"
PNG_DPI = 150


def export_csv(df):
    """Export a DataFrame to a CSV file."""

    if df is None or df.empty:
        raise ValueError("No data available for export.")

    file_path = Path(mkdtemp()) / CSV_FILENAME

    df.to_csv(
        file_path,
        index=False,
        encoding="utf-8-sig"
    )

    return str(file_path)


def export_chart(fig):
    """Export a Matplotlib figure to a PNG file."""

    if fig is None:
        raise ValueError("No chart available for export.")

    file_path = Path(mkdtemp()) / PNG_FILENAME

    fig.savefig(
        file_path,
        dpi=PNG_DPI,
        bbox_inches="tight"
    )

    return str(file_path)