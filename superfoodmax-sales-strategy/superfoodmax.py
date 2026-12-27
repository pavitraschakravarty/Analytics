"""Reusable functions for the SuperFoodMax sales revenue analysis."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

CUSTOMER_TYPES = ["Loyalist", "Promiscuous", "First Time Buyer"]

# One fixed colour per customer type, so a colour means the same thing in every chart.
COLOURS = {
    "Loyalist": "#257de0",
    "Promiscuous": "#f47230",
    "First Time Buyer": "#00b894",
}
TOTAL_COLOUR = "#666666"


# ---------- Loading and cleaning ----------

def load_transactions(path):
    """Read the transactions CSV, with a clear message if it is missing."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. The dataset is not published with this project. "
            "See data/README.md for the file the notebook expects."
        )
    return pd.read_csv(path)


def clean_transactions(df, exclude_years=(2022,)):
    """Remove duplicate rows, parse dates, add date columns and drop incomplete years."""
    df = df.drop_duplicates().copy()
    df["transaction_date"] = pd.to_datetime(df["transaction_date"], format="%d/%m/%Y")
    df["year"] = df["transaction_date"].dt.year
    df["month_num"] = df["transaction_date"].dt.month
    df["year_month"] = df["transaction_date"].dt.to_period("M").dt.to_timestamp()
    df = df[~df["year"].isin(exclude_years)]
    return df.sort_values("transaction_date").reset_index(drop=True)


# ---------- Summaries ----------

def split_by_customer_type(df, customer_types=CUSTOMER_TYPES):
    """Return a dictionary holding one DataFrame per customer type."""
    return {ctype: df[df["loyalty"] == ctype] for ctype in customer_types}


def revenue_by_group(segments, group_col):
    """Revenue by group_col, with one column per customer type."""
    return pd.DataFrame(
        {ctype: seg.groupby(group_col)["price"].sum() for ctype, seg in segments.items()}
    ).fillna(0)


def yearly_growth(df):
    """Total revenue per year and the percentage change on the year before."""
    yearly = df.groupby("year")["price"].sum().to_frame("revenue")
    yearly["growth_pct"] = yearly["revenue"].pct_change() * 100
    return yearly


def loyalist_share_by_month(df):
    """Total revenue, Loyalist revenue and Loyalist share (%) for each month."""
    monthly = df.groupby("year_month")["price"].sum().to_frame("total")
    loyalists = df[df["loyalty"] == "Loyalist"]
    monthly["loyalist"] = loyalists.groupby("year_month")["price"].sum()
    monthly["loyalist_share_pct"] = monthly["loyalist"] / monthly["total"] * 100
    return monthly


def customer_summary(df, by):
    """Customers, baskets, revenue, and per-customer averages for each group."""
    summary = df.groupby(by).agg(
        customers=("customer_id", "nunique"),
        baskets=("basket_id", "nunique"),
        revenue=("price", "sum"),
    )
    summary["baskets_per_customer"] = summary["baskets"] / summary["customers"]
    summary["revenue_per_customer"] = summary["revenue"] / summary["customers"]
    return summary


# ---------- Charts ----------

def _tidy(ax, title, ylabel="Revenue ($)"):
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_xlabel("")
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)


def plot_yearly_by_customer_type(yearly_by_type):
    """Yearly revenue by customer type: dollars on the left, share on the right."""
    colours = [COLOURS[c] for c in yearly_by_type.columns]
    share = yearly_by_type.div(yearly_by_type.sum(axis=1), axis=0) * 100
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    panels = [
        (axes[0], yearly_by_type, "Revenue by customer type", "Revenue ($)", "${:,.0f}", 3000),
        (axes[1], share, "Share of revenue", "Share (%)", "{:.0f}%", 4),
    ]
    for ax, data, title, ylabel, fmt, smallest in panels:
        data.plot(kind="bar", stacked=True, ax=ax, color=colours, width=0.6,
                  edgecolor="white", linewidth=1.5, legend=False, rot=0)
        for container in ax.containers:
            # Slices too thin to hold a label are left blank (see the table for values).
            labels = [fmt.format(v) if v >= smallest else "" for v in container.datavalues]
            ax.bar_label(container, labels=labels, label_type="center", fontsize=9)
        _tidy(ax, title, ylabel)
    handles, names = axes[0].get_legend_handles_labels()
    fig.legend(handles, names, loc="lower center", ncol=3, frameon=False)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    return fig


def plot_monthly_trend(monthly):
    """Total and Loyalist revenue by month, each with its average."""
    fig, ax = plt.subplots(figsize=(11, 5))
    for col, name, colour in [
        ("total", "Total", TOTAL_COLOUR),
        ("loyalist", "Loyalist", COLOURS["Loyalist"]),
    ]:
        mean = monthly[col].mean()
        ax.plot(monthly.index, monthly[col], marker="o", markersize=4, linewidth=2,
                color=colour, label=f"{name} revenue")
        ax.axhline(mean, linestyle="--", linewidth=1, color=colour,
                   label=f"{name} average (${mean:,.0f})")
    ax.set_ylim(0, monthly["total"].max() * 1.1)
    _tidy(ax, "Monthly revenue: total and Loyalist")
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.08), frameon=False)
    fig.tight_layout()
    return fig


def plot_loyalist_share(monthly):
    """Loyalist share of revenue by month, marking the highest and lowest months."""
    share = monthly["loyalist_share_pct"]
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(share.index, share, marker="o", markersize=4, linewidth=2,
            color=COLOURS["Loyalist"])
    for when, word, offset in [(share.idxmax(), "Highest", 12), (share.idxmin(), "Lowest", -20)]:
        ax.scatter(when, share[when], s=80, color=COLOURS["Loyalist"],
                   edgecolor="white", linewidth=1.5, zorder=5)
        ax.annotate(f"{word}: {share[when]:.1f}% ({when:%b %Y})", (when, share[when]),
                    xytext=(0, offset), textcoords="offset points", ha="center")
    ax.set_ylim(0, 80)
    _tidy(ax, "Loyalist share of monthly revenue", "Share (%)")
    fig.tight_layout()
    return fig


def plot_seasonality(df):
    """Average revenue for each calendar month across the years in df."""
    monthly = df.groupby(["year", "month_num"])["price"].sum().groupby("month_num").mean()
    names = pd.to_datetime(monthly.index.astype(str), format="%m").strftime("%b")
    fig, ax = plt.subplots(figsize=(11, 4.5))
    bars = ax.bar(names, monthly.values, color=TOTAL_COLOUR, width=0.7)
    ax.bar_label(bars, labels=[f"${v:,.0f}" for v in monthly.values],
                 label_type="center", color="white", fontsize=9)
    ax.axhline(monthly.mean(), linestyle="--", linewidth=1, color="#191919",
               label=f"Average month (${monthly.mean():,.0f})")
    _tidy(ax, "Average revenue by calendar month")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), frameon=False)
    fig.tight_layout()
    return fig


def plot_revenue_for_group_types(revenue_df, title, sort=False):
    """Horizontal bars of revenue by group, split by customer type."""
    if sort:
        revenue_df = revenue_df.loc[revenue_df.sum(axis=1).sort_values(ascending=False).index]
    fig, ax = plt.subplots(figsize=(10, 1.6 + 0.62 * len(revenue_df)))
    revenue_df.plot(kind="barh", ax=ax, width=0.8, edgecolor="white", linewidth=1,
                    color=[COLOURS[c] for c in revenue_df.columns])
    for container in ax.containers:
        ax.bar_label(container, labels=[f"${v:,.0f}" for v in container.datavalues],
                     padding=3, fontsize=8)
    ax.invert_yaxis()
    _tidy(ax, title, "")
    ax.set_xlabel("Revenue ($)")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color="#e6e6e6", linewidth=0.8)
    ax.margins(x=0.1)
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    return fig
