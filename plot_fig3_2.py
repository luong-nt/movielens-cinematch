import os
import numpy as np
import matplotlib.pyplot as plt

OUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hinh_3_2_baseline_vs_als.png")

metrics = ["RMSE", "MAE"]
baseline_vals = [1.0517, 0.8408]
als_vals = [0.7857, 0.6074]

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial"]
plt.rcParams["axes.edgecolor"] = "#333333"
plt.rcParams["axes.linewidth"] = 0.8

x = np.arange(len(metrics))
width = 0.34

fig, ax = plt.subplots(figsize=(8.2, 4.8), dpi=300)
fig.patch.set_facecolor("white")
ax.set_facecolor("white")

bars_base = ax.bar(
    x - width / 2, baseline_vals, width,
    label="Baseline (Global Mean)", color="#94A3B8", edgecolor="#1F2937", linewidth=0.6
)
bars_als = ax.bar(
    x + width / 2, als_vals, width,
    label="ALS (rank=50, regParam=0.05)", color="#1B4370", edgecolor="#1F2937", linewidth=0.6
)

ax.set_ylabel("Giá trị sai số (Càng thấp càng tốt)", fontsize=10.5, color="#111827")
ax.set_title("So sánh sai số dự đoán giữa mô hình Baseline và ALS", fontsize=12, fontweight="bold", pad=14, color="#111827")
ax.set_xticks(x)
ax.set_xticklabels(metrics, fontsize=10.5, fontweight="bold", color="#111827")
ax.set_ylim(0, 1.25)
ax.grid(axis="y", linestyle="--", alpha=0.45, color="#CBD5E1")
ax.set_axisbelow(True)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.legend(frameon=True, facecolor="white", edgecolor="#D1D5DB", fontsize=9.8, loc="upper right")

for bar in bars_base:
    val = bar.get_height()
    ax.text(
        bar.get_x() + bar.get_width() / 2, val + 0.02,
        f"{val:.4f}", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#334155"
    )

improvements = ["-25,3%", "-27,8%"]
for bar, imp in zip(bars_als, improvements):
    val = bar.get_height()
    ax.text(
        bar.get_x() + bar.get_width() / 2, val + 0.02,
        f"{val:.4f}\n({imp})", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#1B4370"
    )

plt.tight_layout()
plt.savefig(OUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
print(f"Da luu bieu do tai: {OUT_PATH}")