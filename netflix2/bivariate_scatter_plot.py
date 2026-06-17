import argparse

import pandas as pd
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(description="Create a bivariate scatter plot from a CSV.")
    parser.add_argument("--csv", default="./.venv/netflix.csv", help="Path to CSV file")
    parser.add_argument("--x", required=True, help="Column name for X axis")
    parser.add_argument("--y", required=True, help="Column name for Y axis")
    parser.add_argument("--sample", type=int, default=5000, help="Max rows to plot (speed). Use 0 for all rows")
    parser.add_argument("--title", default=None, help="Plot title")
    parser.add_argument("--out", default="bivariate_scatter.png", help="Output PNG file")

    args = parser.parse_args()

    df = pd.read_csv(args.csv)

    if args.x not in df.columns:
        raise SystemExit(f"X column '{args.x}' not found. Available columns: {list(df.columns)}")
    if args.y not in df.columns:
        raise SystemExit(f"Y column '{args.y}' not found. Available columns: {list(df.columns)}")

    d = df[[args.x, args.y]].copy()

    def to_numeric_like(series: pd.Series) -> pd.Series:
        """Convert strings like '90 min' to 90; convert numeric strings directly; else NaN."""
        s = series.astype(str)
        # Extract first number (handles '90 min', '2 Seasons', etc.)
        extracted = s.str.extract(r"([0-9]+(?:\.[0-9]+)?)", expand=False)
        return pd.to_numeric(extracted, errors="coerce")

    d[args.x] = to_numeric_like(d[args.x])
    d[args.y] = to_numeric_like(d[args.y])
    d = d.dropna()


    if args.sample and args.sample > 0 and len(d) > args.sample:
        d = d.sample(args.sample, random_state=42)

    plt.figure(figsize=(8, 6))
    plt.scatter(d[args.x], d[args.y], s=8, alpha=0.6, edgecolors="none")
    plt.xlabel(args.x)
    plt.ylabel(args.y)
    plt.title(args.title or f"Scatter: {args.x} vs {args.y}")
    plt.grid(True, alpha=0.2)
    plt.tight_layout()
    plt.savefig(args.out, dpi=200)
    print(f"Saved: {args.out} (points={len(d)})")


if __name__ == "__main__":
    main()

