#!/usr/bin/env python3
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import os

CHARTS_DIR = "/home/rakshitha/project/charts"
os.makedirs(CHARTS_DIR, exist_ok=True)

fig, ax = plt.subplots(figsize=(12, 3.2), dpi=150)
ax.set_xlim(0, 10)
ax.set_ylim(0, 3)
ax.axis('off')

# Box definitions: (x, y, width, height, title, subtitle, color)
boxes = [
    (0.4, 0.8, 1.4, 1.4, "NASA Logs", "Jul & Aug 1995\n(3.46M lines)", "#e1f5fe", "#0288d1"),
    (2.3, 0.8, 1.4, 1.4, "Apache Flume", "SpoolDir Source\nFile Channel\nHDFS Sink", "#fff9c4", "#fbc02d"),
    (4.2, 0.8, 1.4, 1.4, "Hadoop HDFS", "Hadoop 3.3.6\n3 Data Blocks\n(373 MB)", "#e8f5e9", "#388e3c"),
    (6.1, 0.8, 1.4, 1.4, "Apache Hive", "Hive 3.1.3\nRegexSerDe\nORC Table", "#f3e5f5", "#7b1fa2"),
    (8.0, 0.8, 1.5, 1.4, "Results & Visuals", "8 HQL Queries\nCSV Exports\nPNG Charts", "#fbe9e7", "#d84315")
]

for x, y, w, h, title, subtitle, bg_color, border_color in boxes:
    rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.15",
                                  facecolor=bg_color, edgecolor=border_color, linewidth=2)
    ax.add_patch(rect)
    ax.text(x + w/2, y + h*0.72, title, ha='center', va='center', fontsize=11, fontweight='bold', color='#1a1a1a')
    ax.text(x + w/2, y + h*0.35, subtitle, ha='center', va='center', fontsize=8.5, color='#333333', multialignment='center')

# Arrows between boxes
arrow_x = [
    (1.88, 2.22),
    (3.78, 4.12),
    (5.68, 6.02),
    (7.58, 7.92)
]

for x_start, x_end in arrow_x:
    ax.annotate('', xy=(x_end, 1.5), xytext=(x_start, 1.5),
                arrowprops=dict(facecolor='#424242', edgecolor='#424242', width=2.5, headwidth=9, headlength=8))

plt.title("System Architecture: Big Data Log Ingestion, Storage, Processing, and Analytics",
          fontsize=12, fontweight='bold', pad=12)
plt.tight_layout()
out_path = os.path.join(CHARTS_DIR, "system_architecture.png")
plt.savefig(out_path, dpi=150, bbox_inches='tight')
plt.close()
print(f"Generated {out_path}")

