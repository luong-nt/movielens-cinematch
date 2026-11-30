import matplotlib.pyplot as plt
import numpy as np

plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial']

# ==============================================================================
# HÌNH 1 (Cho Mục 3.2.1): So sánh quy mô bản ghi và số phim qua Bronze - Silver - Gold
# ==============================================================================
layers = ['Bronze\n(Dữ liệu thô)', 'Silver\n(Đã làm sạch)', 'Gold\n(Lọc ngưỡng)']
ratings = [20_000_263, 20_000_263, 19_964_833]
ratings_pct = ['100.00%', '100.00%', '99.82%']

movies = [27_278, 27_278, 15_451]
movies_pct = ['100.00%', '100.00%', '56.64%']

colors = ['#779ECB', '#3B719F', '#183A63']

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), dpi=130)
plt.subplots_adjust(wspace=0.35)

# Biểu đồ (a): Quy mô bản ghi đánh giá
bars1 = ax1.bar(layers, [r / 1e6 for r in ratings], color=colors, width=0.48, edgecolor='#1f2937', linewidth=0.6)
ax1.set_title('(a) Quy mô bản ghi đánh giá (Ratings)', fontsize=11, fontweight='bold', pad=12)
ax1.set_ylabel('Số lượng bản ghi', fontsize=9.5)
ax1.set_ylim(0, 24.5)
ax1.set_yticks([0, 5, 10, 15, 20])
ax1.set_yticklabels(['0M', '5M', '10M', '15M', '20M'])
ax1.grid(axis='y', linestyle='--', alpha=0.5)
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)

for bar, val, pct in zip(bars1, ratings, ratings_pct):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.45,
             f'{val:,}\n({pct})', ha='center', va='bottom', fontsize=8.5, fontweight='bold', color='#111827')

# Biểu đồ (b): Số lượng bộ phim
bars2 = ax2.bar(layers, movies, color=colors, width=0.48, edgecolor='#1f2937', linewidth=0.6)
ax2.set_title('(b) Số lượng bộ phim (Movies)', fontsize=11, fontweight='bold', pad=12)
ax2.set_ylabel('Số lượng bộ phim', fontsize=9.5)
ax2.set_ylim(0, 33000)
ax2.set_yticks([0, 5000, 10000, 15000, 20000, 25000, 30000])
ax2.set_yticklabels(['0', '5,000', '10,000', '15,000', '20,000', '25,000', '30,000'])
ax2.grid(axis='y', linestyle='--', alpha=0.5)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)

for bar, val, pct in zip(bars2, movies, movies_pct):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 600,
             f'{val:,}\n({pct})', ha='center', va='bottom', fontsize=8.5, fontweight='bold', color='#111827')

plt.savefig('hinh_medallion_gold_15_10.png', dpi=300, bbox_inches='tight')
plt.show()

# ==============================================================================
# HÌNH 2 (Cho Mục 3.3.2): So sánh sai số Baseline vs ALS (rank=20)
# ==============================================================================
metrics = ['RMSE', 'MAE']
baseline_vals = [1.0517, 0.8408]
als_vals = [0.7857, 0.6074]
improvements = ['-25,3%', '-27,8%']

x = np.arange(len(metrics))
width = 0.30

fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=130)
rects1 = ax.bar(x - width/2, baseline_vals, width, label='Baseline (Global Mean)', color='#8FA3B8', edgecolor='#1f2937', linewidth=0.6)
rects2 = ax.bar(x + width/2, als_vals, width, label='ALS (rank=20, regParam=0.05)', color='#183A63', edgecolor='#1f2937', linewidth=0.6)

ax.set_title('So sánh sai số dự đoán giữa mô hình Baseline và ALS', fontsize=11, fontweight='bold', pad=12)
ax.set_ylabel('Giá trị sai số (Càng thấp càng tốt)', fontsize=9.5)
ax.set_xticks(x)
ax.set_xticklabels(metrics, fontsize=10, fontweight='bold')
ax.set_ylim(0, 1.25)
ax.grid(axis='y', linestyle='--', alpha=0.5)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.legend(frameon=True, facecolor='white', edgecolor='#d1d5db', fontsize=9)

for rect in rects1:
    h = rect.get_height()
    ax.text(rect.get_x() + rect.get_width()/2, h + 0.025, f'{h:.4f}',
            ha='center', va='bottom', fontsize=9, fontweight='bold', color='#1f2937')

for rect, imp in zip(rects2, improvements):
    h = rect.get_height()
    ax.text(rect.get_x() + rect.get_width()/2, h + 0.025, f'{h:.4f}\n({imp})',
            ha='center', va='bottom', fontsize=9, fontweight='bold', color='#183A63')

plt.savefig('hinh_so_sanh_als_rank20.png', dpi=300, bbox_inches='tight')
plt.show()