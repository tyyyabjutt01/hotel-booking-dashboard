"""Har chart ka alag function. Har function aik Matplotlib figure wapas deta hai."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", palette="deep")
COLOR = "#4C72B0"


def _new():
    return plt.subplots(figsize=(7, 4.5))


def _finish(fig, ax, title, xlabel, ylabel):
    ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
    fig.tight_layout()
    return fig


def _top(df, col, n=8):
    """Sab se zyada aane wali categories."""
    return df[col].value_counts().head(n).index.tolist()


def pie_chart(df, col):
    counts = df[col].value_counts()
    if len(counts) > 5:  # chhoti categories ko "Other" mein jama karo
        counts = counts.head(5).copy()
        counts["Other"] = len(df[col].dropna()) - counts.sum()
    fig, ax = _new()
    wedges, _ = ax.pie(counts, startangle=90)
    labels = [f"{name} ({value / counts.sum():.1%})" for name, value in counts.items()]
    ax.legend(wedges, labels, loc="center left", bbox_to_anchor=(1, 0.5))
    return _finish(fig, ax, f"Share of {col}", "", "")


def histogram(df, col):
    fig, ax = _new()
    sns.histplot(df[col], bins=40, color=COLOR, ax=ax)
    return _finish(fig, ax, f"Distribution of {col}", col, "Bookings")


def line_chart(df, date_col):
    monthly = df.groupby(df[date_col].dt.to_period("M")).size()
    fig, ax = _new()
    ax.plot(monthly.index.to_timestamp(), monthly.values, marker="o", color=COLOR)
    fig.autofmt_xdate()
    return _finish(fig, ax, "Monthly bookings", "Month", "Bookings")


def area_chart(df, date_col):
    total = df.groupby(df[date_col].dt.to_period("M")).size().cumsum()
    fig, ax = _new()
    ax.fill_between(total.index.to_timestamp(), total.values, color=COLOR, alpha=0.5)
    fig.autofmt_xdate()
    return _finish(fig, ax, "Cumulative bookings", "Month", "Total bookings")


def bar_chart(df, cat_col, num_col):
    means = df[df[cat_col].isin(_top(df, cat_col))].groupby(cat_col)[num_col].mean()
    fig, ax = _new()
    bars = ax.bar(means.index.astype(str), means.values, color=COLOR)
    ax.bar_label(bars, fmt="%.2f")
    ax.tick_params(axis="x", rotation=30)
    return _finish(fig, ax, f"Average {num_col} by {cat_col}", cat_col, f"Average {num_col}")


def scatter_plot(df, x, y, hue):
    sample = df.sample(min(len(df), 3000), random_state=1)  # 3000 points, taake saaf dikhe
    fig, ax = _new()
    sns.scatterplot(data=sample, x=x, y=y, hue=hue, s=12, alpha=0.5, ax=ax)
    return _finish(fig, ax, f"{x} vs {y} (sample)", x, y)


def box_plot(df, cat_col, num_col):
    data = df[df[cat_col].isin(_top(df, cat_col))]
    fig, ax = _new()
    sns.boxplot(data=data, x=cat_col, y=num_col, color=COLOR, ax=ax)
    ax.tick_params(axis="x", rotation=30)
    return _finish(fig, ax, f"{num_col} by {cat_col}", cat_col, num_col)


def violin_plot(df, cat_col, num_col):
    data = df[df[cat_col].isin(_top(df, cat_col))]
    fig, ax = _new()
    sns.violinplot(data=data, x=cat_col, y=num_col, color=COLOR, cut=0, ax=ax)
    ax.tick_params(axis="x", rotation=30)
    return _finish(fig, ax, f"{num_col} density by {cat_col}", cat_col, num_col)


def count_plot(df, col):
    fig, ax = _new()
    sns.countplot(data=df, x=col, order=_top(df, col), color=COLOR, ax=ax)
    ax.tick_params(axis="x", rotation=30)
    return _finish(fig, ax, f"Bookings by {col}", col, "Count")


def heatmap(df, cols):
    fig, ax = plt.subplots(figsize=(10, 7))
    sns.heatmap(df[cols].corr(), annot=True, fmt=".2f", cmap="coolwarm",
                vmin=-1, vmax=1, annot_kws={"size": 8}, ax=ax)
    return _finish(fig, ax, "Correlation matrix", "Feature", "Feature")
