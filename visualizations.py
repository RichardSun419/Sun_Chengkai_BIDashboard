from abc import ABC, abstractmethod
import matplotlib.pyplot as plt
import pandas as pd


FIGURE_SIZE = (10, 6)
DEFAULT_AGGREGATION = "sum"
DEFAULT_FREQUENCY = "MS"
DEFAULT_BINS = 30
GRID_ALPHA = 0.3
SCATTER_ALPHA = 0.5
LABEL_ROTATION = 45

class VisualizationStrategy(ABC):
    """Abstract strategy for creating visualizations."""

    @abstractmethod
    def create_chart(self, df, **kwargs):
        """Create and return a Matplotlib figure."""
        pass


class LineChartStrategy(VisualizationStrategy):
    """Create a time series line chart."""

    def create_chart(self, df, **kwargs):
        """Plot aggregated numerical values over time."""

        x_column = kwargs["x_column"]
        y_column = kwargs["y_column"]

        aggregation = kwargs.get(
            "aggregation", DEFAULT_AGGREGATION
        )

        frequency = kwargs.get(
            "frequency", DEFAULT_FREQUENCY
        )

        data = df.groupby(
            pd.Grouper(key=x_column, freq=frequency)
        )[y_column].agg(aggregation)

        fig, ax = plt.subplots(figsize=FIGURE_SIZE)

        ax.plot(
            data.index, 
            data.values, 
            marker="o",
            label=f"{aggregation.title()} of {y_column}"
        )
        ax.legend()

        ax.set_title(f"{aggregation.title()} of {y_column} Over Time")
        ax.set_xlabel(x_column)
        ax.set_ylabel(f"{aggregation.title()} of {y_column}")

        ax.grid(True, alpha=GRID_ALPHA)

        fig.autofmt_xdate()
        fig.tight_layout()

        return fig


class HistogramStrategy(VisualizationStrategy):
    """Create a histogram for numerical data."""

    def create_chart(self, df, **kwargs):
        """Plot the distribution of a numerical column."""

        column = kwargs["column"]
        bins = kwargs.get("bins", DEFAULT_BINS)

        data = df[column].dropna()

        fig, ax = plt.subplots(figsize=FIGURE_SIZE)

        ax.hist(
            data, 
            bins=bins, 
            edgecolor="black",
            label=column
        )
        ax.legend()

        ax.set_title(f"Distribution of {column}")
        ax.set_xlabel(column)
        ax.set_ylabel("Frequency")

        fig.tight_layout()

        return fig


class BarChartStrategy(VisualizationStrategy):
    """Create a bar chart for categorical comparison."""

    def create_chart(self, df, **kwargs):
        """Plot aggregated numerical values by category."""

        x_column = kwargs["x_column"]
        y_column = kwargs["y_column"]

        aggregation = kwargs.get(
            "aggregation", DEFAULT_AGGREGATION
        )

        data = df.groupby(x_column)[y_column].agg(
            aggregation
        )

        data = data.sort_values(ascending=False)

        fig, ax = plt.subplots(figsize=FIGURE_SIZE)

        ax.bar(
            data.index.astype(str), 
            data.values,
            label=f"{aggregation.title()} of {y_column}"
        )
        ax.legend()

        ax.set_title(
            f"{aggregation.title()} of {y_column} by {x_column}"
        )
        ax.set_xlabel(x_column)
        ax.set_ylabel(f"{aggregation.title()} of {y_column}")

        ax.tick_params(axis="x", labelrotation=LABEL_ROTATION)

        fig.tight_layout()

        return fig


class ScatterPlotStrategy(VisualizationStrategy):
    """Create a scatter plot for two numerical columns."""

    def create_chart(self, df, **kwargs):
        """Plot the relationship between numerical variables."""

        x_column = kwargs["x_column"]
        y_column = kwargs["y_column"]

        data = df[[x_column, y_column]].dropna()

        fig, ax = plt.subplots(figsize=FIGURE_SIZE)

        ax.scatter(
            data.iloc[:, 0],
            data.iloc[:, 1],
            alpha=SCATTER_ALPHA,
            label=f"{x_column} vs. {y_column}"
        )
        ax.legend()

        ax.set_title(f"{x_column} vs. {y_column}")
        ax.set_xlabel(x_column)
        ax.set_ylabel(y_column)

        ax.grid(True, alpha=GRID_ALPHA)

        fig.tight_layout()

        return fig