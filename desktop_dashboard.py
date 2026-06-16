import os
import sys
from pathlib import Path

import pandas as pd
import matplotlib

HEADLESS = os.environ.get("DISPLAY", "") == ""
if HEADLESS:
    matplotlib.use("Agg")

from matplotlib.figure import Figure
if not HEADLESS:
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from tkinter import Button, Frame, Label, LEFT, RIGHT, TOP, X, Y, BOTH, Tk, Scrollbar, Text

DATA_FILES = ["netflix.csv", "netflix_content.csv"]


def find_data_file():
    for filename in DATA_FILES:
        path = Path(filename)
        if path.exists():
            return path
    raise FileNotFoundError(
        f"Could not find any data file. Checked: {', '.join(DATA_FILES)}"
    )


def load_netflix_data(data_path=None):
    path = Path(data_path) if data_path else find_data_file()
    df = pd.read_csv(path)
    df.rename(
        columns={
            "type": "Content Type",
            "title": "Title",
            "date_added": "Release Date",
            "country": "Country",
            "listed_in": "Genres",
        },
        inplace=True,
    )
    df["Release Date"] = pd.to_datetime(df["Release Date"], errors="coerce")
    df["Release Month"] = df["Release Date"].dt.month
    df["Release Year"] = df["Release Date"].dt.year
    df["Language Indicator"] = (
        df["Country"]
        .fillna("Unknown")
        .apply(lambda x: str(x).split(",")[0].strip())
    )
    df["Duration Minutes"] = (
        df.get("duration", pd.Series(dtype="string"))
        .astype(str)
        .str.extract(r"(\d+)")
        .astype(float)
    )
    return df


def summary_stats(df):
    total = len(df)
    content_counts = df["Content Type"].value_counts(dropna=False)
    movies = int(content_counts.get("Movie", 0))
    tv_shows = int(content_counts.get("TV Show", 0))
    years = df["Release Year"].dropna().astype(int).value_counts().nlargest(5)
    countries = df["Language Indicator"].value_counts().nlargest(5)

    return {
        "Total Titles": total,
        "Movies": movies,
        "TV Shows": tv_shows,
        "Top Release Years": years,
        "Top Countries": countries,
    }


def create_figure(title, x, y, kind="bar", xlabel=None, ylabel=None, df=None):
    fig = Figure(figsize=(6, 4), dpi=100)
    ax = fig.add_subplot(111)
    if kind == "bar":
        ax.bar(x, y, color="#1f77b4")
    elif kind == "line":
        ax.plot(x, y, marker="o", color="#1f77b4")
    elif kind == "hist":
        if df is None:
            raise ValueError("`df` must be provided for histogram plots")
        ax.hist(df["Duration Minutes"].dropna(), bins=20, color="#1f77b4")
        ax.set_xlabel(xlabel or "Duration Minutes")
        ax.set_ylabel(ylabel or "Count")
        ax.set_title(title)
        fig.tight_layout()
        return fig
    ax.set_title(title)
    ax.set_xlabel(xlabel or "")
    ax.set_ylabel(ylabel or "")
    fig.tight_layout()
    return fig


class DesktopDashboard:
    def __init__(self, df):
        self.df = df
        self.stats = summary_stats(df)
        self.window = Tk()
        self.window.title("Netflix Data Desktop Dashboard")
        self.window.geometry("1000x700")
        self._build_interface()

    def _build_interface(self):
        header = Label(
            self.window,
            text="Netflix Dataset Desktop Dashboard",
            font=("Arial", 18, "bold"),
            pady=10,
        )
        header.pack(side=TOP, fill=X)

        summary_frame = Frame(self.window, padx=10, pady=10)
        summary_frame.pack(side=TOP, fill=X)

        text = Text(summary_frame, height=8, width=110, wrap="word")
        text.insert("1.0", self._summary_text())
        text.configure(state="disabled")
        scrollbar = Scrollbar(summary_frame, command=text.yview)
        text.configure(yscrollcommand=scrollbar.set)
        text.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)

        buttons_frame = Frame(self.window, padx=10, pady=10)
        buttons_frame.pack(side=TOP, fill=X)

        Button(
            buttons_frame,
            text="Content Type Chart",
            command=self.show_content_type_chart,
            width=20,
        ).pack(side=LEFT, padx=4, pady=4)
        Button(
            buttons_frame,
            text="Top Countries",
            command=self.show_country_chart,
            width=20,
        ).pack(side=LEFT, padx=4, pady=4)
        Button(
            buttons_frame,
            text="Release Year Chart",
            command=self.show_year_chart,
            width=20,
        ).pack(side=LEFT, padx=4, pady=4)
        Button(
            buttons_frame,
            text="Duration Histogram",
            command=self.show_duration_histogram,
            width=20,
        ).pack(side=LEFT, padx=4, pady=4)

        self.chart_frame = Frame(self.window, padx=10, pady=10)
        self.chart_frame.pack(side=TOP, fill=BOTH, expand=True)

        self.show_content_type_chart()

    def _summary_text(self):
        years = self.stats["Top Release Years"]
        countries = self.stats["Top Countries"]
        lines = [
            f"Total titles: {self.stats['Total Titles']}",
            f"Movies: {self.stats['Movies']}",
            f"TV Shows: {self.stats['TV Shows']}",
            "\nTop release years:",
        ]
        for year, count in years.items():
            lines.append(f"  {year}: {count}")
        lines.append("\nTop countries:")
        for country, count in countries.items():
            lines.append(f"  {country}: {count}")
        return "\n".join(lines)

    def _clear_chart(self):
        for widget in self.chart_frame.winfo_children():
            widget.destroy()

    def _draw_chart(self, fig):
        self._clear_chart()
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(side=TOP, fill=BOTH, expand=True)

    def show_content_type_chart(self):
        counts = self.df["Content Type"].value_counts()
        fig = create_figure(
            "Titles by Content Type",
            counts.index.tolist(),
            counts.values.tolist(),
            kind="bar",
            xlabel="Content Type",
            ylabel="Number of Titles",
        )
        self._draw_chart(fig)

    def show_country_chart(self):
        counts = self.df["Language Indicator"].value_counts().nlargest(10)
        fig = create_figure(
            "Top Countries / Regions",
            counts.index.tolist(),
            counts.values.tolist(),
            kind="bar",
            xlabel="Country / Region",
            ylabel="Number of Titles",
        )
        self._draw_chart(fig)

    def show_year_chart(self):
        counts = self.df["Release Year"].dropna().astype(int).value_counts().sort_index()
        fig = create_figure(
            "Titles by Release Year",
            counts.index.tolist(),
            counts.values.tolist(),
            kind="line",
            xlabel="Release Year",
            ylabel="Number of Titles",
        )
        self._draw_chart(fig)

    def show_duration_histogram(self):
        fig = create_figure(
            "Duration Distribution",
            None,
            None,
            kind="hist",
            xlabel="Duration Minutes",
            ylabel="Count",
            df=self.df,
        )
        self._draw_chart(fig)


def main():
    if "--check" in sys.argv:
        data_file = None
        if len(sys.argv) > 2:
            data_file = sys.argv[2]
        df = load_netflix_data(data_file)
        print("Loaded dataset with", len(df), "rows")
        return

    df = load_netflix_data()
    if HEADLESS:
        print("No DISPLAY available. Running in headless export mode.")
        save_headless_plots(df)
        print("Saved plots to dashboard_output/")
        return

    app = DesktopDashboard(df)
    app.run()


def save_headless_plots(df):
    output_dir = Path("dashboard_output")
    output_dir.mkdir(exist_ok=True)

    counts = df["Content Type"].value_counts()
    fig = create_figure(
        "Titles by Content Type",
        counts.index.tolist(),
        counts.values.tolist(),
        kind="bar",
        xlabel="Content Type",
        ylabel="Number of Titles",
    )
    fig.savefig(output_dir / "titles_by_content_type.png")

    counts = df["Language Indicator"].value_counts().nlargest(10)
    fig = create_figure(
        "Top Countries / Regions",
        counts.index.tolist(),
        counts.values.tolist(),
        kind="bar",
        xlabel="Country / Region",
        ylabel="Number of Titles",
    )
    fig.savefig(output_dir / "top_countries.png")

    counts = df["Release Year"].dropna().astype(int).value_counts().sort_index()
    fig = create_figure(
        "Titles by Release Year",
        counts.index.tolist(),
        counts.values.tolist(),
        kind="line",
        xlabel="Release Year",
        ylabel="Number of Titles",
    )
    fig.savefig(output_dir / "titles_by_release_year.png")

    fig = create_figure(
        "Duration Distribution",
        None,
        None,
        kind="hist",
        xlabel="Duration Minutes",
        ylabel="Count",
        df=df,
    )
    fig.savefig(output_dir / "duration_distribution.png")


if __name__ == "__main__":
    main()
