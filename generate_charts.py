#!/usr/bin/env python3
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

RESULTS_DIR = "/home/rakshitha/project/results"
CHARTS_DIR = "/home/rakshitha/project/charts"

os.makedirs(CHARTS_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Prove pandas reads q1.csv correctly (first 3 rows)
# ---------------------------------------------------------------------------
df_q1 = pd.read_csv(os.path.join(RESULTS_DIR, "q1.csv"))
print("First 3 rows of q1.csv parsed by pandas:")
print(df_q1.head(3))
print()

# Full date range for gap handling: July 1 to August 31, 1995
full_dates = pd.date_range("1995-07-01", "1995-08-31", freq="D")

def prepare_daily_df(df, col_val):
    df_copy = df.copy()
    df_copy["req_date"] = pd.to_datetime(df_copy["req_date"])
    df_reindexed = df_copy.set_index("req_date").reindex(full_dates)
    return df_reindexed

# Style configurations
plt.rcParams.update({
    'font.size': 11,
    'axes.titlesize': 14,
    'axes.labelsize': 12,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'figure.titlesize': 15
})

# ===========================================================================
# Chart 1: c1_requests_per_day.png
# ===========================================================================
fig, ax = plt.subplots(figsize=(12, 6))
df1_reindexed = prepare_daily_df(df_q1, "request_count")

ax.plot(df1_reindexed.index, df1_reindexed["request_count"],
        color='#1f77b4', linewidth=2, marker='o', markersize=4, label='Daily Requests')

# Small note on chart for missing days
ax.annotate('No data on these days\n(Jul 29-31, Aug 2)',
            xy=(pd.to_datetime('1995-07-30'), 30000),
            xytext=(pd.to_datetime('1995-07-16'), 115000),
            arrowprops=dict(facecolor='#d62728', edgecolor='#d62728', arrowstyle='->', lw=1.5),
            fontsize=10, fontweight='semibold', color='#a51d24',
            bbox=dict(boxstyle='round,pad=0.4', fc='#fff3cd', ec='#ffc107', lw=1))

ax.set_title("NASA HTTP Server - Requests per Day (July - August 1995)")
ax.set_xlabel("Date")
ax.set_ylabel("Request Count")
ax.xaxis.set_major_locator(mdates.DayLocator(interval=5))
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"{int(x):,}"))
fig.autofmt_xdate(rotation=30)
ax.grid(True, linestyle='--', alpha=0.5)
ax.set_ylim(bottom=0)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "c1_requests_per_day.png"), dpi=150, bbox_inches='tight')
plt.close()

# ===========================================================================
# Chart 2: c2_requests_per_hour.png
# ===========================================================================
fig, ax = plt.subplots(figsize=(11, 5.5))
df_q2 = pd.read_csv(os.path.join(RESULTS_DIR, "q2.csv"))
bars = ax.bar(df_q2["req_hour"], df_q2["request_count"], color='#2ca02c', edgecolor='#1b611b', width=0.7)

ax.set_title("NASA HTTP Server - Requests per Hour of Day (0 - 23)")
ax.set_xlabel("Hour of Day (00:00 - 23:00)")
ax.set_ylabel("Request Count")
ax.set_xticks(range(24))
ax.set_xticklabels([f"{h:02d}:00" for h in range(24)], rotation=45, ha='right')
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"{int(x):,}"))
ax.grid(axis='y', linestyle='--', alpha=0.5)
ax.set_ylim(bottom=0)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "c2_requests_per_hour.png"), dpi=150, bbox_inches='tight')
plt.close()

# ===========================================================================
# Chart 3: c3_top_hosts.png
# ===========================================================================
fig, ax = plt.subplots(figsize=(10, 6))
df_q3 = pd.read_csv(os.path.join(RESULTS_DIR, "q3.csv"))
df_q3_sorted = df_q3.sort_values("request_count", ascending=True)

bars = ax.barh(df_q3_sorted["host"], df_q3_sorted["request_count"], color='#3b528b', edgecolor='#2c3e50', height=0.65)
ax.set_title("Top 10 Hosts by Request Count")
ax.set_xlabel("Total Requests")
ax.set_ylabel("Host")
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"{int(x):,}"))
ax.grid(axis='x', linestyle='--', alpha=0.5)

for bar in bars:
    width = bar.get_width()
    ax.text(width + 250, bar.get_y() + bar.get_height()/2, f"{int(width):,}",
            ha='left', va='center', fontsize=9.5)

ax.set_xlim(0, df_q3["request_count"].max() * 1.15)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "c3_top_hosts.png"), dpi=150, bbox_inches='tight')
plt.close()

# ===========================================================================
# Chart 4: c4_top_urls.png
# ===========================================================================
fig, ax = plt.subplots(figsize=(11, 6))
df_q4 = pd.read_csv(os.path.join(RESULTS_DIR, "q4.csv"))
df_q4_sorted = df_q4.sort_values("request_count", ascending=True)

bars = ax.barh(df_q4_sorted["url"], df_q4_sorted["request_count"], color='#d95f02', edgecolor='#993d00', height=0.65)
ax.set_title("Top 10 Requested URLs")
ax.set_xlabel("Total Requests")
ax.set_ylabel("URL")
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"{int(x):,}"))
ax.grid(axis='x', linestyle='--', alpha=0.5)

for bar in bars:
    width = bar.get_width()
    ax.text(width + 2000, bar.get_y() + bar.get_height()/2, f"{int(width):,}",
            ha='left', va='center', fontsize=9.5)

ax.set_xlim(0, df_q4["request_count"].max() * 1.15)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "c4_top_urls.png"), dpi=150, bbox_inches='tight')
plt.close()

# ===========================================================================
# Chart 5: c5_status_codes.png
# ===========================================================================
fig, ax = plt.subplots(figsize=(10, 5.5))
df_q5 = pd.read_csv(os.path.join(RESULTS_DIR, "q5.csv"))
df_q5_sorted = df_q5.sort_values("request_count", ascending=True)
y_labels = [f"HTTP {code}" for code in df_q5_sorted["status"]]

bars = ax.barh(y_labels, df_q5_sorted["request_count"], color='#7570b3', edgecolor='#4d4778', height=0.6)
ax.set_title("HTTP Status Code Distribution")
ax.set_xlabel("Total Requests")
ax.set_ylabel("Status Code")
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"{int(x):,}"))
ax.grid(axis='x', linestyle='--', alpha=0.5)

for idx, bar in enumerate(bars):
    width = bar.get_width()
    pct = df_q5_sorted.iloc[idx]["percent_of_total"]
    ax.text(width + 35000, bar.get_y() + bar.get_height()/2, f"{pct:.2f}% ({int(width):,})",
            ha='left', va='center', fontsize=9.5, fontweight='medium')

ax.set_xlim(0, df_q5["request_count"].max() * 1.25)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "c5_status_codes.png"), dpi=150, bbox_inches='tight')
plt.close()

# ===========================================================================
# Chart 6: c6_top_404_urls.png
# ===========================================================================
fig, ax = plt.subplots(figsize=(11, 6))
df_q6 = pd.read_csv(os.path.join(RESULTS_DIR, "q6.csv"))
df_q6_sorted = df_q6.sort_values("count_404", ascending=True)

bars = ax.barh(df_q6_sorted["url"], df_q6_sorted["count_404"], color='#e7298a', edgecolor='#9e1b5e', height=0.65)
ax.set_title("Top 10 URLs Returning 404 Not Found")
ax.set_xlabel("404 Error Count")
ax.set_ylabel("URL")
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"{int(x):,}"))
ax.grid(axis='x', linestyle='--', alpha=0.5)

for bar in bars:
    width = bar.get_width()
    ax.text(width + 25, bar.get_y() + bar.get_height()/2, f"{int(width):,}",
            ha='left', va='center', fontsize=9.5)

ax.set_xlim(0, df_q6["count_404"].max() * 1.15)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "c6_top_404_urls.png"), dpi=150, bbox_inches='tight')
plt.close()

# ===========================================================================
# Chart 7: c7_bytes_per_day.png
# ===========================================================================
fig, ax = plt.subplots(figsize=(12, 6))
df_q7 = pd.read_csv(os.path.join(RESULTS_DIR, "q7.csv"))
df7_reindexed = prepare_daily_df(df_q7, "total_bytes")
df7_reindexed["total_gb"] = df7_reindexed["total_bytes"] / (1024**3)

ax.plot(df7_reindexed.index, df7_reindexed["total_gb"],
        color='#e6ab02', linewidth=2, marker='o', markersize=4, label='Daily GB Transferred')

ax.annotate('No data on these days\n(Jul 29-31, Aug 2)',
            xy=(pd.to_datetime('1995-07-30'), 0.5),
            xytext=(pd.to_datetime('1995-07-16'), 2.2),
            arrowprops=dict(facecolor='#d62728', edgecolor='#d62728', arrowstyle='->', lw=1.5),
            fontsize=10, fontweight='semibold', color='#a51d24',
            bbox=dict(boxstyle='round,pad=0.4', fc='#fff3cd', ec='#ffc107', lw=1))

ax.set_title("NASA HTTP Server - Bytes Transferred per Day (GB)")
ax.set_xlabel("Date")
ax.set_ylabel("Data Transferred (GB)")
ax.xaxis.set_major_locator(mdates.DayLocator(interval=5))
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))
fig.autofmt_xdate(rotation=30)
ax.grid(True, linestyle='--', alpha=0.5)
ax.set_ylim(bottom=0)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "c7_bytes_per_day.png"), dpi=150, bbox_inches='tight')
plt.close()

# ===========================================================================
# Chart 8: c8_error_rate_per_day.png
# ===========================================================================
fig, ax = plt.subplots(figsize=(12, 6))
df_q8 = pd.read_csv(os.path.join(RESULTS_DIR, "q8.csv"))
df8_reindexed = prepare_daily_df(df_q8, "error_rate_percent")

ax.plot(df8_reindexed.index, df8_reindexed["error_rate_percent"],
        color='#e41a1c', linewidth=2, marker='o', markersize=4, label='Daily Error Rate (%)')

ax.annotate('No data on these days\n(Jul 29-31, Aug 2)',
            xy=(pd.to_datetime('1995-07-30'), 0.4),
            xytext=(pd.to_datetime('1995-07-16'), 1.15),
            arrowprops=dict(facecolor='#d62728', edgecolor='#d62728', arrowstyle='->', lw=1.5),
            fontsize=10, fontweight='semibold', color='#a51d24',
            bbox=dict(boxstyle='round,pad=0.4', fc='#fff3cd', ec='#ffc107', lw=1))

ax.set_title("NASA HTTP Server - Error Rate per Day (4xx and 5xx %)")
ax.set_xlabel("Date")
ax.set_ylabel("Error Rate (%)")
ax.xaxis.set_major_locator(mdates.DayLocator(interval=5))
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"{x:.2f}%"))
fig.autofmt_xdate(rotation=30)
ax.grid(True, linestyle='--', alpha=0.5)
ax.set_ylim(bottom=0)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "c8_error_rate_per_day.png"), dpi=150, bbox_inches='tight')
plt.close()

print("All charts generated successfully!")

