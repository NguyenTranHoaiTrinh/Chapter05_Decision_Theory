# Minh họa từ Hình 5.10a sang 5.10b: phân phối của x̄ dưới H0, H1 và đường lực kiểm định
# Dùng thanh trượt có sẵn của matplotlib, không cần ipywidgets.
# Cần: pip install numpy scipy matplotlib
#
# Cách chạy:
#   - Terminal / VS Code / Spyder:  python luc_kiem_dinh_tuong_tac.py  -> mở cửa sổ có thanh trượt
#   - Jupyter Notebook: thêm dòng  %matplotlib qt  ở ô đầu tiên rồi chạy code
#     (hoặc: pip install ipympl, rồi dùng  %matplotlib widget  để hiện ngay trong notebook)

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
from scipy.stats import norm

# ----- Tham số bài toán -----
theta0 = 100       # giá trị của H0
sigma = 15         # độ lệch chuẩn của từng quan sát
N_B, N_A = 25, 12  # cỡ mẫu của kiểm định B và A
alpha = 0.05       # mức ý nghĩa
z = norm.ppf(1 - alpha / 2)   # z_{α/2} ≈ 1.96 (kiểm định hai phía)

se_B = sigma / np.sqrt(N_B)
se_A = sigma / np.sqrt(N_A)
lo, hi = theta0 - z * se_B, theta0 + z * se_B   # hai ngưỡng x* (chỉ phụ thuộc H0 và α)


def power(theta, se):
    """Lực 1 - β(θ) của kiểm định hai phía: tổng hai đuôi dưới H1."""
    d = (theta - theta0) / se
    return norm.cdf(-z + d) + norm.cdf(-z - d)


x = np.linspace(84, 116, 800)
thetas = np.linspace(84, 116, 400)
ngoai = (x <= lo) | (x >= hi)   # miền bác bỏ
giua = ~ngoai                   # miền chấp nhận H0
theta_dau = 106

# ----- Khung hình: chừa chỗ phía dưới cho thanh trượt -----
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
plt.subplots_adjust(bottom=0.15, hspace=0.4)

# ===== Hình (a): phần cố định (H0, α, ngưỡng) =====
p0 = norm.pdf(x, theta0, se_B)
ax1.fill_between(x, p0, where=ngoai, color="#534AB7", alpha=0.45, label="α (dưới H₀, ngoài ngưỡng)")
ax1.plot(x, p0, color="#534AB7", lw=2, label="H₀")
for nguong in (lo, hi):
    ax1.axvline(nguong, color="#993C1D", lw=1.2)
(duong_H1,) = ax1.plot(x, norm.pdf(x, theta_dau, se_B), color="#0F6E56", lw=2, ls="--", label="H₁")
ax1.set_xlabel("x̄")
ax1.set_ylabel("mật độ (pdf)")
ax1.set_ylim(0, p0.max() * 1.15)

# Hai vùng tô của H1 sẽ được vẽ lại mỗi lần kéo
vung = {"luc": None, "beta": None}

# ===== Hình (b): đường lực, phần cố định =====
ax2.plot(thetas, power(thetas, se_B), color="#534AB7", lw=2, label=f"B: N = {N_B}")
ax2.plot(thetas, power(thetas, se_A), color="#D85A30", lw=2, label=f"A: N = {N_A}")
ax2.axhline(alpha, color="gray", lw=0.8, ls="--")
ax2.text(84.3, alpha + 0.02, "α")
ax2.set_ylim(0, 1.05)
ax2.set_xlabel("θ (giá trị thật của tham số)")
ax2.set_ylabel("lực 1 − β")
ax2.legend(loc="upper right")
duong_doc = ax2.axvline(theta_dau, color="gray", ls=":")
(cham_B,) = ax2.plot([], [], "o", color="#534AB7", ms=8)
(cham_A,) = ax2.plot([], [], "o", color="#D85A30", ms=8)

# ----- Thanh trượt -----
ax_slider = fig.add_axes([0.15, 0.04, 0.7, 0.03])
thanh_truot = Slider(ax_slider, "θ thật", 86, 114, valinit=theta_dau, valstep=0.5)


def cap_nhat(theta):
    p1 = norm.pdf(x, theta, se_B)
    duong_H1.set_ydata(p1)

    # Xóa vùng tô cũ, vẽ vùng tô mới
    for k in vung:
        if vung[k] is not None:
            vung[k].remove()
    vung["luc"] = ax1.fill_between(x, p1, where=ngoai, color="#1D9E75", alpha=0.35, label="lực (dưới H₁, ngoài ngưỡng)")
    vung["beta"] = ax1.fill_between(x, p1, where=giua, color="#D85A30", alpha=0.25, label="β (dưới H₁, giữa ngưỡng)")
    ax1.legend(loc="upper left", fontsize=8)

    pB, pA = power(theta, se_B), power(theta, se_A)
    duong_doc.set_xdata([theta, theta])
    cham_B.set_data([theta], [pB])
    cham_A.set_data([theta], [pA])

    ax1.set_title(f"(a) Phân phối của x̄ (kiểm định B), θ thật = {theta:.1f}")
    ax2.set_title(f"(b) Lực 1 − β theo θ   |   Lực B = {pB:.3f}, Lực A = {pA:.3f}")
    fig.canvas.draw_idle()


thanh_truot.on_changed(cap_nhat)
cap_nhat(theta_dau)
plt.show()
