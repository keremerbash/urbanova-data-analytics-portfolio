"""
URBANOVA — City Discovery & Ticketing Platform Analytics (Python + SQL)
Author: Sabri Kerem Erbaş
Description:
    Loads relational CSV datasets (users, venues, bookings) into an SQLite database,
    executes business intelligence SQL queries from urbanova_sql_analysis.sql,
    and exports publication-ready visualizations for executive decision-making.
"""

import os
import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

DATA_DIR = "data"
CHARTS_DIR = "charts"
SQL_FILE = "urbanova_sql_analysis.sql"
DB_PATH = os.path.join(DATA_DIR, "urbanova.db")

os.makedirs(CHARTS_DIR, exist_ok=True)


def build_sqlite_db():
    conn = sqlite3.connect(DB_PATH)
    for table in ["users", "venues", "bookings"]:
        df = pd.read_csv(os.path.join(DATA_DIR, f"{table}.csv"))
        df.to_sql(table, conn, if_exists="replace", index=False)
    return conn


def run_sql_queries(conn):
    with open(SQL_FILE, "r", encoding="utf-8") as f:
        raw_sql = f.read()
    q_blocks = [part.strip() for part in raw_sql.split(";") if "SELECT" in part]
    results = [pd.read_sql_query(q, conn) for q in q_blocks]
    return results


def generate_charts(df_monthly, df_360, df_seg, df_dist_md):
    sns.set_theme(style="whitegrid")
    NAVY, TEAL, CORAL, SLATE = "#1B2A4A", "#2A7B88", "#D95D39", "#64748B"

    # 1. Monthly Revenue & Bookings
    fig, ax1 = plt.subplots(figsize=(10, 5))
    x = np.arange(len(df_monthly))
    ax1.bar(x, df_monthly["commission_revenue_try"], color=NAVY, alpha=0.88, width=0.58, label="Commission Revenue (₺)")
    ax1.set_ylabel("Commission Revenue (TRY ₺)", color=NAVY, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(df_monthly["year_month"], rotation=35, ha="right")
    ax2 = ax1.twinx()
    ax2.plot(x, df_monthly["completed_bookings"], color=TEAL, marker="o", linewidth=2.5, label="Completed Bookings")
    ax2.set_ylabel("Completed Bookings", color=TEAL, fontweight="bold")
    ax2.grid(False)
    plt.title("URBANOVA — Monthly Commission Revenue & Booking Volume (2026)", fontweight="bold", color=NAVY)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "01_monthly_revenue_growth.png"), dpi=180)
    plt.close()

    # 2. District x Mood Heatmap
    pivot_hm = df_dist_md.pivot(index="district", columns="mood_tag", values="completed_bookings").fillna(0)
    plt.figure(figsize=(9.5, 5.2))
    sns.heatmap(pivot_hm, annot=True, fmt=".0f", cmap="YlGnBu", linewidths=0.6)
    plt.title("URBANOVA — Completed Bookings by İzmir District & User Mood", fontweight="bold", color=NAVY)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "02_mood_district_heatmap.png"), dpi=180)
    plt.close()

    # 3. 360 Preview Impact
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    axes[0].bar(df_360["preview_group"], df_360["cancellation_rate_pct"], color=[CORAL, TEAL], width=0.5)
    axes[0].set_title("Cancellation Rate (%)", fontweight="bold", color=NAVY)
    axes[1].bar(df_360["preview_group"], df_360["avg_user_rating"], color=[SLATE, NAVY], width=0.5)
    axes[1].set_title("Average User Rating (out of 5.0)", fontweight="bold", color=NAVY)
    axes[1].set_ylim(3.0, 5.0)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "03_360_preview_impact.png"), dpi=180)
    plt.close()

    # 4. Segment & Tier ARPU
    plt.figure(figsize=(9.5, 5))
    sns.barplot(data=df_seg, x="segment", y="commission_arpu_try", hue="tier", palette={"Premium": NAVY, "Free": TEAL})
    plt.title("URBANOVA — Annual Commission ARPU by User Segment & Tier", fontweight="bold", color=NAVY)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "04_segment_revenue_arpu.png"), dpi=180)
    plt.close()


if __name__ == "__main__":
    conn = build_sqlite_db()
    df_monthly, df_360, df_seg, df_dist_md, df_top10, df_cat = run_sql_queries(conn)
    print("Monthly KPIs:\n", df_monthly.tail(3))
    print("\n360 Preview Impact:\n", df_360)
    print("\nSegment & Tier ARPU:\n", df_seg)
    generate_charts(df_monthly, df_360, df_seg, df_dist_md)
    conn.close()
    print("Analysis complete. Charts saved in ./charts/")
