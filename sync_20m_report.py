import os
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

OUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "medallion_comparison.png")

layers = ["Bronze\n(Dữ liệu thô)", "Silver\n(Đã làm sạch)", "Gold\n(Đặc trưng ML)"]
colors = ["#7FA8D4", "#3B75AF", "#1B4370"]

ratings_vals = [20000263, 20000263, 19964833]
movies_vals = [27278, 27278, 15451]

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial"]
plt.rcParams["axes.edgecolor"] = "#333333"
plt.rcParams["axes.linewidth"] = 0.8

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.8), dpi=300)
fig.patch.set_facecolor("white")

# (a) Quy mo ban ghi danh gia
ax1.set_facecolor("white")
bars1 = ax1.bar(layers, ratings_vals, color=colors, width=0.52, edgecolor="#1F2937", linewidth=0.6)
ax1.set_title("(a) Quy mô bản ghi đánh giá (Ratings)", fontsize=11.5, fontweight="bold", pad=12, color="#111827")
ax1.set_ylabel("Số lượng bản ghi", fontsize=10, color="#111827")
ax1.set_ylim(0, max(ratings_vals) * 1.18)
ax1.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f"{x/1e6:.0f}M"))
ax1.grid(axis="y", linestyle="--", alpha=0.45, color="#CBD5E1")
ax1.set_axisbelow(True)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

for bar, val in zip(bars1, ratings_vals):
    pct = (val / ratings_vals[0]) * 100
    ax1.text(
        bar.get_x() + bar.get_width() / 2,
        val + max(ratings_vals) * 0.025,
        f"{val:,}\n({pct:.2f}%)",
        ha="center", va="bottom", fontsize=8.8, fontweight="bold", color="#111827"
    )

# (b) So luong bo phim
ax2.set_facecolor("white")
bars2 = ax2.bar(layers, movies_vals, color=colors, width=0.52, edgecolor="#1F2937", linewidth=0.6)
ax2.set_title("(b) Số lượng bộ phim (Movies)", fontsize=11.5, fontweight="bold", pad=12, color="#111827")
ax2.set_ylabel("Số lượng bộ phim", fontsize=10, color="#111827")
ax2.set_ylim(0, max(movies_vals) * 1.18)
ax2.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
ax2.grid(axis="y", linestyle="--", alpha=0.45, color="#CBD5E1")
ax2.set_axisbelow(True)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

for bar, val in zip(bars2, movies_vals):
    pct = (val / movies_vals[0]) * 100
    ax2.text(
        bar.get_x() + bar.get_width() / 2,
        val + max(movies_vals) * 0.025,
        f"{val:,}\n({pct:.2f}%)",
        ha="center", va="bottom", fontsize=8.8, fontweight="bold", color="#111827"
    )

plt.tight_layout(pad=2.0)
plt.savefig(OUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
print("Da xuat bieu do:", OUT_PATH)