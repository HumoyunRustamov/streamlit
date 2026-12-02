"""10 ta xilma-xil o‘zbekcha test grafiklarini avtomatik yaratuvchi modul."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image


def _setup_style() -> None:
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.9


def _save_fig(fig: plt.Figure, path: Path, dpi: int = 150) -> None:
    fig.tight_layout()
    fig.savefig(path, dpi=dpi, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def _gen_01_valyuta(out_dir: Path) -> None:
    oylar = ["Yan", "Fev", "Mar", "Apr", "May", "Iyun", "Iyul", "Avg", "Sen", "Okt", "Noy", "Dek"]
    kurs = [12380, 12450, 12520, 12610, 12640, 12590, 12620, 12680, 12740, 12810, 12865, 12920]
    fig, ax = plt.subplots(figsize=(9, 5), facecolor="white")
    ax.plot(oylar, kurs, marker="o", linewidth=2.5, color="#2563EB", markersize=7)
    for x, y in zip(oylar[::2], kurs[::2]):
        ax.annotate(f"{y}", (x, y), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5)
    ax.set_title("2025-yil USD/UZS Valyuta Kursi Oylik Dinamikasi", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Oylar", fontsize=10)
    ax.set_ylabel("Kurs (so‘m)", fontsize=10)
    ax.grid(True, linestyle="--", alpha=0.45)
    _save_fig(fig, out_dir / "01_valyuta_kursi_line.png")


def _gen_02_savdo(out_dir: Path) -> None:
    hududlar = ["Toshkent", "Samarqand", "Farg‘ona", "Buxoro", "Andijon", "Namangan"]
    savdo = [420, 285, 240, 195, 215, 180]
    colors = ["#1D4ED8", "#2563EB", "#3B82F6", "#60A5FA", "#38BDF8", "#0EA5E9"]
    fig, ax = plt.subplots(figsize=(9, 5), facecolor="white")
    bars = ax.bar(hududlar, savdo, color=colors, width=0.58)
    ax.bar_label(bars, fmt="%d mlrd", padding=4, fontsize=9)
    ax.set_title("Hududlar Kesimida Yillik Savdo Hajmi (mlrd so‘m)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Hududlar", fontsize=10)
    ax.set_ylabel("Savdo hajmi (mlrd so‘m)", fontsize=10)
    ax.set_ylim(0, 490)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    _save_fig(fig, out_dir / "02_savdo_hajmi_bar.png")


def _gen_03_harorat(out_dir: Path) -> None:
    oylar = ["Yan", "Fev", "Mar", "Apr", "May", "Iyun", "Iyul", "Avg", "Sen", "Okt", "Noy", "Dek"]
    toshkent = [2, 5, 11, 18, 24, 30, 33, 31, 25, 17, 10, 4]
    samarqand = [1, 4, 10, 16, 22, 28, 31, 29, 23, 15, 8, 3]
    fig, ax = plt.subplots(figsize=(9, 5), facecolor="white")
    ax.plot(oylar, toshkent, marker="o", linewidth=2.4, color="#EF4444", label="Toshkent (°C)")
    ax.plot(oylar, samarqand, marker="s", linewidth=2.4, color="#0284C7", label="Samarqand (°C)")
    ax.set_title("Toshkent va Samarqand Shaharlari Oylik O‘rtacha Harorati", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Oylar", fontsize=10)
    ax.set_ylabel("Harorat (°C)", fontsize=10)
    ax.legend(frameon=True)
    ax.grid(True, linestyle="--", alpha=0.45)
    _save_fig(fig, out_dir / "03_harorat_ozgarishi_multiline.png")


def _gen_04_energiya(out_dir: Path) -> None:
    soatlar = [f"{h:02d}:00" for h in range(0, 24, 2)]
    sarfi = [180, 150, 135, 160, 240, 320, 355, 340, 370, 430, 410, 260]
    x = np.arange(len(soatlar))
    fig, ax = plt.subplots(figsize=(9, 5), facecolor="white")
    ax.fill_between(x, sarfi, color="#10B981", alpha=0.28)
    ax.plot(x, sarfi, color="#059669", linewidth=2.5, marker="o")
    ax.set_xticks(x)
    ax.set_xticklabels(soatlar, rotation=25)
    ax.set_title("Sutkalik Elektr Energiyasi Iste'moli (MVt)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Kun vaqti (soat)", fontsize=10)
    ax.set_ylabel("Iste'mol (MVt)", fontsize=10)
    ax.grid(True, linestyle="--", alpha=0.4)
    _save_fig(fig, out_dir / "04_energiya_sarfi_area.png")


def _gen_05_talabalar(out_dir: Path) -> None:
    fanlar = ["Matematika", "Dasturlash", "Sun'iy Intellekt", "Fizika", "Ingliz tili"]
    guruh_a = [82, 89, 91, 76, 85]
    guruh_b = [78, 84, 86, 80, 88]
    x = np.arange(len(fanlar))
    width = 0.35
    fig, ax = plt.subplots(figsize=(9, 5), facecolor="white")
    b1 = ax.bar(x - width / 2, guruh_a, width, label="1-guruh", color="#6366F1")
    b2 = ax.bar(x + width / 2, guruh_b, width, label="2-guruh", color="#F59E0B")
    ax.bar_label(b1, padding=3, fontsize=8.5)
    ax.bar_label(b2, padding=3, fontsize=8.5)
    ax.set_xticks(x)
    ax.set_xticklabels(fanlar)
    ax.set_ylim(0, 105)
    ax.set_title("Fanlar Bo‘yicha Talabalarning O‘zlashtirish Ko‘rsatkichi (%)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Fanlar", fontsize=10)
    ax.set_ylabel("O‘rtacha ball (%)", fontsize=10)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    _save_fig(fig, out_dir / "05_talabalar_reytingi_grouped_bar.png")


def _gen_06_bozor(out_dir: Path) -> None:
    operatorlar = ["Ucell", "Beeline", "Uzmobile", "Mobiuz", "Boshqalar"]
    ulush = [31, 27, 23, 15, 4]
    colors = ["#7C3AED", "#F59E0B", "#2563EB", "#EF4444", "#94A3B8"]
    fig, ax = plt.subplots(figsize=(8, 5.5), facecolor="white")
    wedges, texts, autotexts = ax.pie(
        ulush,
        labels=operatorlar,
        autopct="%1.1f%%",
        startangle=140,
        colors=colors,
        pctdistance=0.78,
        wedgeprops={"width": 0.48, "edgecolor": "white", "linewidth": 2},
    )
    for autotext in autotexts:
        autotext.set_color("white")
        autotext.set_fontweight("bold")
    ax.set_title("Mobil Operatorlar Bozor Ulushi (%)", fontsize=13, fontweight="bold", pad=12)
    _save_fig(fig, out_dir / "06_bozor_ulushi_pie.png")


def _gen_07_server_anomaly(out_dir: Path) -> None:
    daqiqa = np.arange(0, 60, 3)
    cpu = [34, 36, 35, 38, 37, 40, 39, 41, 96, 92, 43, 39, 38, 36, 37, 35, 38, 40, 39, 37]
    fig, ax = plt.subplots(figsize=(9, 5), facecolor="white")
    ax.plot(daqiqa, cpu, color="#0F172A", linewidth=2.2, marker="o", markersize=5)
    ax.scatter([24, 27], [96, 92], color="#DC2626", s=110, zorder=5, label="Anomaliya (DDoS / Pik yuklama)")
    ax.annotate("Maksimum: 96% (24-daq)", xy=(24, 96), xytext=(30, 88), arrowprops={"arrowstyle": "->", "color": "#DC2626"}, fontsize=9.5, fontweight="bold", color="#DC2626")
    ax.set_ylim(0, 110)
    ax.set_title("Server CPU Yuklamasi va Keskin Anomaliya Nuqtasi (%)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Vaqt (daqiqa)", fontsize=10)
    ax.set_ylabel("CPU yuklamasi (%)", fontsize=10)
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.45)
    _save_fig(fig, out_dir / "07_server_yuklamasi_anomaly.png")


def _gen_08_past_kontrast(out_dir: Path) -> None:
    yillar = ["2019", "2020", "2021", "2022", "2023", "2024", "2025"]
    qiymat = [110, 125, 118, 145, 168, 190, 215]
    fig, ax = plt.subplots(figsize=(8.5, 4.8), facecolor="#E5E7EB")
    ax.set_facecolor("#E5E7EB")
    ax.plot(yillar, qiymat, color="#9CA3AF", linewidth=2.0, marker="o", markersize=6)
    for x, y in zip(yillar, qiymat):
        ax.text(x, y + 5, str(y), color="#9CA3AF", fontsize=8.5, ha="center")
    ax.set_title("Xira Eksport Hajmi Dinamikasi (mln $)", fontsize=12, color="#9CA3AF", pad=10)
    ax.set_xlabel("Yillar", color="#9CA3AF")
    ax.set_ylabel("Hajm (mln $)", color="#9CA3AF")
    ax.tick_params(colors="#9CA3AF")
    ax.grid(True, color="#D1D5DB", linestyle=":", alpha=0.7)
    _save_fig(fig, out_dir / "08_past_kontrast_grafik.png")


def _gen_09_shovqinli_sensor(out_dir: Path) -> None:
    rng = np.random.default_rng(seed=99)
    vaqt = np.arange(1, 25)
    namlik = [45, 46, 48, 50, 53, 56, 58, 57, 54, 51, 49, 47, 46, 45, 44, 46, 49, 52, 55, 58, 60, 59, 56, 53]
    fig, ax = plt.subplots(figsize=(9, 5), facecolor="white")
    ax.plot(vaqt, namlik, color="#0284C7", linewidth=2.3, marker="o")
    ax.set_title("IoT Datchik: Issiqxona Namligi Ko‘rsatkichlari (%)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Soat", fontsize=10)
    ax.set_ylabel("Nisbiy namlik (%)", fontsize=10)
    ax.grid(True, linestyle="--", alpha=0.45)

    temp_png = out_dir / "_tmp_sensor.png"
    _save_fig(fig, temp_png, dpi=120)

    img = np.array(Image.open(temp_png).convert("RGB"), dtype=np.float32)
    noise = rng.normal(0.0, 26.0, img.shape)
    noisy_img = np.clip(img + noise, 0, 255).astype(np.uint8)
    Image.fromarray(noisy_img).save(out_dir / "09_shovqinli_sensor_grafik.jpg", quality=75)
    temp_png.unlink(missing_ok=True)


def _gen_10_kichik_olcham(out_dir: Path) -> None:
    oylar = ["Yan", "Fev", "Mar", "Apr", "May", "Iyun"]
    tashrif = [12, 15, 19, 24, 22, 31]
    fig, ax = plt.subplots(figsize=(6, 4), facecolor="white")
    ax.bar(oylar, tashrif, color="#0D9488", width=0.55)
    ax.set_title("Saytga Oylik Tashriflar (ming)", fontsize=11, fontweight="bold")
    ax.set_xlabel("Oylar", fontsize=9)
    ax.set_ylabel("Tashriflar (ming)", fontsize=9)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    temp_png = out_dir / "_tmp_small.png"
    _save_fig(fig, temp_png, dpi=100)
    small_img = Image.open(temp_png).convert("RGB").resize((360, 240), Image.Resampling.BILINEAR)
    small_img.save(out_dir / "10_kichik_olchamli_grafik.png")
    temp_png.unlink(missing_ok=True)


def ensure_test_images(test_dir: Path) -> list[Path]:
    """test_images/ bo‘sh bo‘lsa, 10 ta o‘zbekcha test grafikni avtomatik yaratadi."""
    test_dir.mkdir(parents=True, exist_ok=True)
    existing = sorted(
        [p for p in test_dir.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg"}]
    )
    if len(existing) >= 10:
        return existing

    _setup_style()
    generators = [
        _gen_01_valyuta,
        _gen_02_savdo,
        _gen_03_harorat,
        _gen_04_energiya,
        _gen_05_talabalar,
        _gen_06_bozor,
        _gen_07_server_anomaly,
        _gen_08_past_kontrast,
        _gen_09_shovqinli_sensor,
        _gen_10_kichik_olcham,
    ]
    for gen_fn in generators:
        gen_fn(test_dir)

    return sorted(
        [p for p in test_dir.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg"}]
    )

