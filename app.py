import base64
import io
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from flask import Flask, render_template, abort

app = Flask(__name__)

CSV_PATH = os.path.join(os.path.dirname(__file__), "sales_data.csv")


def load_data():
    if not os.path.exists(CSV_PATH):
        return None

    df = pd.read_csv(CSV_PATH, parse_dates=["date"])
    df = df.dropna(subset=["revenue", "category", "region", "date"])
    df = df[df["revenue"] > 0]
    df["month"] = df["date"].dt.strftime("%b")
    df["month_num"] = df["date"].dt.month

    return df


def fig_to_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=110)
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def make_revenue_by_category_chart(df):
    data = df.groupby("category")["revenue"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(data.index, data.values, color="#4C72B0")
    ax.set_title("Total Revenue by Category")
    ax.set_ylabel("Revenue (Rs)")
    ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    return fig_to_base64(fig)


def make_monthly_trend_chart(df):
    monthly = df.groupby(["month_num", "month"])["revenue"].sum().reset_index()
    monthly = monthly.sort_values("month_num")
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(monthly["month"], monthly["revenue"], marker="o", color="#55A868")
    ax.set_title("Monthly Revenue Trend")
    ax.set_ylabel("Revenue (Rs)")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    return fig_to_base64(fig)


def make_region_pie_chart(df):
    data = df.groupby("region")["revenue"].sum()
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.pie(data.values, labels=data.index, autopct="%1.1f%%", startangle=90,
           colors=["#4C72B0", "#DD8452", "#55A868", "#C44E52"])
    ax.set_title("Revenue Share by Region")
    fig.tight_layout()
    return fig_to_base64(fig)


def make_category_region_heatmap(df):
    pivot = df.pivot_table(values="revenue", index="category",
                            columns="region", aggfunc="sum", fill_value=0)
    fig, ax = plt.subplots(figsize=(6, 4))
    im = ax.imshow(pivot.values, cmap="YlOrRd", aspect="auto")
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels(pivot.columns)
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index)
    ax.set_title("Revenue Heatmap: Category vs Region")
    fig.colorbar(im, ax=ax, label="Revenue (Rs)")
    fig.tight_layout()
    return fig_to_base64(fig)


@app.route("/")
def dashboard():
    df = load_data()
    if df is None:
        abort(500, description="sales_data.csv not found. Run generate_data.py first.")

    total_revenue = round(df["revenue"].sum(), 2)
    total_orders = len(df)
    avg_order_value = round(df["revenue"].mean(), 2)
    top_category = df.groupby("category")["revenue"].sum().idxmax()
    top_region = df.groupby("region")["revenue"].sum().idxmax()

    charts = {
        "category_chart": make_revenue_by_category_chart(df),
        "trend_chart": make_monthly_trend_chart(df),
        "region_chart": make_region_pie_chart(df),
        "heatmap_chart": make_category_region_heatmap(df),
    }

    return render_template(
        "dashboard.html",
        total_revenue=f"{total_revenue:,.2f}",
        total_orders=total_orders,
        avg_order_value=f"{avg_order_value:,.2f}",
        top_category=top_category,
        top_region=top_region,
        **charts,
    )


if __name__ == "__main__":
    app.run(debug=True)