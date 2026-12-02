"""Grafiklarni Intellektual Tahlil Qilish Tizimi — Dark Obsidian Glass Streamlit ilovasi."""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv

from styles import (
    inject_custom_css,
    render_analysis_output,
    render_glass_container,
    render_hero,
    render_kpi_grid,
    render_section_header,
    render_status_badge,
)
from utils.chart_generator import ensure_test_images
from utils.gemini_analyzer import PROMPT_MODES, analyze_chart_with_gemini
from utils.image_processor import (
    DEGRADATION_MODES,
    PREPROCESSING_MODES,
    apply_synthetic_degradation,
    get_image_stats,
    load_image_rgb,
    process_image,
)

BASE_DIR = Path(__file__).resolve().parent
TEST_IMAGES_DIR = BASE_DIR / "test_images"
OUTPUTS_DIR = BASE_DIR / "outputs"

load_dotenv(BASE_DIR / ".env")
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
SAMPLE_PATHS = ensure_test_images(TEST_IMAGES_DIR)

st.set_page_config(
    page_title="Grafiklarni Intellektual Tahlil Qilish Tizimi",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_custom_css()

DEFAULT_BASELINE_HISTORY: list[dict] = [
    {
        "№": 1,
        "Rasm nomi": "01_valyuta_kursi_line.png",
        "O‘lchami": "1332x734 px",
        "OpenCV usuli": "Asl holat (Original RGB)",
        "Prompt turi": "Mukammal tuzilmali tahlil (Tavsiya etiladi)",
        "Vaqt (soniya)": 2.41,
        "Qisqa xulosa": "[Boshlang‘ich namuna] USD/UZS kursi yil davomida 12380 dan 12920 so‘mgacha barqaror o‘sish trendini ko‘rsatdi.",
    },
    {
        "№": 2,
        "Rasm nomi": "08_past_kontrast_grafik.png",
        "O‘lchami": "1258x703 px",
        "OpenCV usuli": "Kontrastni oshirish (CLAHE - xira yozuvlar uchun)",
        "Prompt turi": "Mukammal tuzilmali tahlil (Tavsiya etiladi)",
        "Vaqt (soniya)": 2.68,
        "Qisqa xulosa": "[Boshlang‘ich namuna] CLAHE qo‘llanilgandan so‘ng 2019–2025 eksport qiymatlari (110 dan 215 mln $) aniq ajraldi.",
    },
    {
        "№": 3,
        "Rasm nomi": "09_shovqinli_sensor_grafik.jpg",
        "O‘lchami": "1065x588 px",
        "OpenCV usuli": "Shovqinni tozalash (Gaussian / Non-Local Means Denoising)",
        "Prompt turi": "Mukammal tuzilmali tahlil (Tavsiya etiladi)",
        "Vaqt (soniya)": 3.15,
        "Qisqa xulosa": "[Boshlang‘ich namuna] Non-Local Means filtri IoT namlik grafigidagi shovqinni bartaraf etib 44%–60% diapazonini tikladi.",
    },
    {
        "№": 4,
        "Rasm nomi": "10_kichik_olchamli_grafik.png",
        "O‘lchami": "540x360 px",
        "OpenCV usuli": "O‘lchamni o‘zgartirish (Resize - 1.5x / 0.5x)",
        "Prompt turi": "Qisqa umumiy tavsif (Oddiy prompt)",
        "Vaqt (soniya)": 1.84,
        "Qisqa xulosa": "[Boshlang‘ich namuna] 1.5x interpolyatsiya bilan saytga tashriflar yanvar (12 ming) dan iyungacha (31 ming) o‘sgani aniqlandi.",
    },
]

if "test_history" not in st.session_state:
    st.session_state["test_history"] = [row.copy() for row in DEFAULT_BASELINE_HISTORY]
if "custom_query" not in st.session_state:
    st.session_state["custom_query"] = "Umumiy tendensiya va asosiy ko‘rsatkichlarni tahlil qil."
if "last_analysis" not in st.session_state:
    st.session_state["last_analysis"] = None


def _resolve_api_key(manual_override: str) -> tuple[str, str]:
    """API kalitini .env, st.secrets yoki foydalanuvchi kiritmasidan oladi."""
    if manual_override and manual_override.strip():
        return manual_override.strip(), "Yon panel (qo‘lda kiritilgan)"
    env_key = os.getenv("GEMINI_API_KEY", "").strip()
    if env_key and env_key != "your_gemini_api_key_here":
        return env_key, ".env muhit fayli"
    try:
        secret_key = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
        if secret_key:
            return secret_key, "st.secrets"
    except Exception:
        pass
    return "", "Sozlanmagan"


def _df_to_markdown(df: pd.DataFrame) -> str:
    """DataFrame jadvalini tashqi kutubxonasiz Markdown formatiga o‘giradi."""
    headers = [str(c) for c in df.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for row in df.itertuples(index=False, name=None):
        cells = [str(v).replace("|", "\\|").replace("\n", " ") for v in row]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def _log_experiment(
    image_name: str,
    width: int,
    height: int,
    opencv_mode: str,
    prompt_mode: str,
    total_sec: float,
    text: str,
) -> None:
    """Har bir muvaffaqiyatli tahlilni sessiya jurnaliga yozadi."""
    clean_line = " ".join(line.strip("#* -") for line in text.splitlines() if line.strip())
    summary = (clean_line[:115] + "...") if len(clean_line) > 115 else clean_line
    st.session_state["test_history"].append(
        {
            "№": len(st.session_state["test_history"]) + 1,
            "Rasm nomi": image_name,
            "O‘lchami": f"{width}x{height} px",
            "OpenCV usuli": opencv_mode,
            "Prompt turi": prompt_mode,
            "Vaqt (soniya)": round(total_sec, 3),
            "Qisqa xulosa": summary,
        }
    )


def _save_report_files(payload: dict) -> str:
    """Hisobotni outputs/ papkasiga JSON va Markdown ko‘rinishida saqlaydi."""
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    stem = Path(payload["image_name"]).stem
    md_path = OUTPUTS_DIR / f"{stamp}_{stem}_tahlil.md"
    json_path = OUTPUTS_DIR / f"{stamp}_{stem}_tahlil.json"

    md_content = (
        f"# Grafik Tahlili Hisoboti\n\n"
        f"- **Rasm:** {payload['image_name']}\n"
        f"- **Model:** {payload['model']}\n"
        f"- **OpenCV usuli:** {payload['opencv_mode']}\n"
        f"- **Prompt strategiyasi:** {payload['prompt_mode']}\n"
        f"- **Tasvir o‘lchami:** {payload['width']} x {payload['height']} px\n"
        f"- **OpenCV vaqti:** {payload['opencv_ms']} ms\n"
        f"- **Gemini API vaqti:** {payload['gemini_sec']} s\n\n"
        f"---\n\n{payload['analysis_text']}\n"
    )
    md_path.write_text(md_content, encoding="utf-8")
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return md_path.name


def _build_plotly_latency_chart(labels: list[str], values: list[float], title: str) -> go.Figure:
    """Shaffof fonli zamonaviy Plotly spline-area grafiki yaratadi."""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=labels,
            y=values,
            mode="lines+markers",
            line={"shape": "spline", "width": 3, "color": "#6366F1"},
            marker={"size": 9, "color": "#38BDF8", "line": {"width": 2, "color": "#0F172A"}},
            fill="tozeroy",
            fillcolor="rgba(99, 102, 241, 0.16)",
            hovertemplate="<b>%{x}</b><br>Vaqt: %{y:.3f} s<extra></extra>",
        )
    )
    fig.update_layout(
        title={"text": title, "font": {"size": 15, "color": "#F8FAFC", "family": "Plus Jakarta Sans"}},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin={"l": 16, "r": 16, "t": 46, "b": 20},
        height=300,
        xaxis={
            "showgrid": False,
            "color": "#94A3B8",
            "tickfont": {"family": "JetBrains Mono", "size": 11},
        },
        yaxis={
            "title": "Soniya (s)",
            "gridcolor": "rgba(148, 163, 184, 0.12)",
            "zerolinecolor": "rgba(148, 163, 184, 0.16)",
            "color": "#94A3B8",
            "tickfont": {"family": "JetBrains Mono", "size": 11},
        },
        hoverlabel={
            "bgcolor": "rgba(15, 23, 42, 0.94)",
            "bordercolor": "#6366F1",
            "font": {"color": "#F8FAFC", "family": "Plus Jakarta Sans"},
        },
    )
    return fig


# --- YON PANEL (SIDEBAR) ---
with st.sidebar:
    st.markdown("### ⚙️ Boshqaruv Paneli")
    st.caption("Model, OpenCV quvuri va prompt strategiyasi sozlamalari")

    with st.expander("1. API va Model Sozlamalari", expanded=True):
        manual_api_key = st.text_input(
            "Gemini API kaliti (ixtiyoriy override)",
            type="password",
            placeholder="AIza...",
            help=".env faylida kalit bo‘lmasa, shu yerga kiriting.",
        )
        api_key, key_source = _resolve_api_key(manual_api_key)
        if api_key:
            st.success(f"API kaliti faol ({key_source})")
        else:
            st.warning("API kaliti kiritilmagan")

        selected_model = st.selectbox(
            "Gemini modeli",
            options=["gemini-2.5-flash", "gemini-2.5-pro"],
            index=0,
            help="Tezkor tahlil uchun gemini-2.5-flash, chuqur tahlil uchun gemini-2.5-pro.",
        )

    with st.expander("2. OpenCV Tasvirga Ishlov Berish", expanded=True):
        opencv_mode = st.selectbox(
            "Ishlov berish rejimi",
            options=PREPROCESSING_MODES,
            index=0,
        )
        scale_factor = st.slider(
            "Masshtab koeffitsienti (Resize)",
            min_value=0.5,
            max_value=2.0,
            value=1.5,
            step=0.1,
        )
        clahe_clip = st.slider(
            "CLAHE kontrast chegarasi (Clip Limit)",
            min_value=1.0,
            max_value=5.0,
            value=2.5,
            step=0.5,
        )
        denoise_strength = st.slider(
            "Shovqinni tozalash kuchi (Denoise)",
            min_value=3,
            max_value=25,
            value=10,
            step=1,
        )

    with st.expander("3. Prompt Strategiyasi", expanded=True):
        prompt_mode = st.radio(
            "Tahlil uslubi",
            options=PROMPT_MODES,
            index=0,
        )


# --- HERO BANNER ---
badges = "".join(
    [
        render_status_badge(
            "API Ulangan" if api_key else "API Kaliti Kutilmoqda",
            variant="ok" if api_key else "warn",
            live=True,
        ),
        render_status_badge(f"Model: {selected_model}", variant="indigo"),
        render_status_badge(f"OpenCV: {opencv_mode.split('(')[0].strip()}", variant="indigo"),
        render_status_badge(f"Test to‘plami: {len(SAMPLE_PATHS)} grafik", variant="indigo"),
    ]
)

render_hero(
    title="Grafiklarni Intellektual Tahlil Qilish Tizimi",
    subtitle="Multimodal LLM (Google Gemini) va OpenCV kompyuter ko‘rish texnologiyalari asosidagi tahliliy platforma",
    badges_html=badges,
)


# --- 3 TA ASOSIY BO'LIM (TABS) ---
tab1, tab2, tab3 = st.tabs(
    [
        "🔍 Asosiy Tahlil",
        "🧪 Tajriba-Sinov Laboratoriyasi",
        "📋 Sinov Natijalari Jurnali",
    ]
)


# ==============================================================================
# TAB 1: ASOSIY TAHLIL
# ==============================================================================
with tab1:
    in_col1, in_col2 = st.columns([1.08, 1.0], gap="large")
    with in_col1:
        with st.container(border=True):
            uploaded_file = st.file_uploader(
                "Grafik tasvirini yuklang (JPG, JPEG, PNG)",
                type=["jpg", "jpeg", "png"],
            )
    with in_col2:
        with st.container(border=True):
            sample_names = [p.name for p in SAMPLE_PATHS]
            selected_sample_name = st.selectbox(
                "Yoki tayyor test grafiklardan birini tanlang (10 ta namuna)",
                options=sample_names,
                index=0,
            )
            st.caption("Avtomatik yaratilgan o‘zbekcha statistik va sinov grafiklari.")

    if uploaded_file is not None:
        orig_rgb, orig_size_kb = load_image_rgb(uploaded_file)
        active_image_name = uploaded_file.name
    else:
        sample_path = TEST_IMAGES_DIR / selected_sample_name
        orig_rgb, orig_size_kb = load_image_rgb(sample_path)
        active_image_name = selected_sample_name

    with st.container(border=True):
        st.markdown("##### Foydalanuvchi savoli yoki tezkor tahlil shablonlari")
        preset_cols = st.columns(3)
        presets = [
            "Umumiy tendensiya va o‘sish sur'atini tahlil qil",
            "Maksimum, minimum va anomaliya nuqtalarini top",
            "Grafik ma'lumotlarini jadval ko‘rinishida ajratib ber",
        ]
        for p_col, preset_text in zip(preset_cols, presets):
            with p_col:
                if st.button(preset_text, width="stretch"):
                    st.session_state["custom_query"] = preset_text

        user_query = st.text_area(
            "Maxsus savolingizni kiriting:",
            key="custom_query",
            height=74,
        )

    processed_rgb, opencv_ms = process_image(
        orig_rgb,
        mode=opencv_mode,
        scale_factor=scale_factor,
        clahe_clip=clahe_clip,
        denoise_strength=denoise_strength,
    )
    orig_stats = get_image_stats(orig_rgb, raw_size_kb=orig_size_kb)
    proc_stats = get_image_stats(processed_rgb)

    vis_col1, vis_col2 = st.columns(2, gap="medium")
    with vis_col1:
        with st.container(border=True):
            render_glass_container(
                "Asl Tasvir",
                meta=f"{orig_stats['width']}×{orig_stats['height']} px • {orig_stats['size_kb']} KB",
            )
            st.image(orig_rgb, width="stretch")
    with vis_col2:
        with st.container(border=True):
            render_glass_container(
                "OpenCV Qayta Ishlangan Tasvir",
                meta=f"{proc_stats['width']}×{proc_stats['height']} px • {proc_stats['size_kb']} KB • {opencv_ms} ms",
            )
            st.image(processed_rgb, width="stretch")

    analyze_clicked = st.button("🚀 Grafikni Tahlil Qilish", type="primary", width="stretch")
    if analyze_clicked:
        with st.spinner("OpenCV tasvirni optimallashtirmoqda va Gemini tahlil qilmoqda..."):
            res = analyze_chart_with_gemini(
                image_rgb=processed_rgb,
                api_key=api_key,
                model_name=selected_model,
                prompt_mode=prompt_mode,
                user_query=user_query,
            )

        if res["error"]:
            st.error(res["error"])
        else:
            total_sec = round(res["latency_sec"] + (opencv_ms / 1000.0), 3)
            payload = {
                "image_name": active_image_name,
                "model": selected_model,
                "opencv_mode": opencv_mode,
                "prompt_mode": prompt_mode,
                "user_query": user_query,
                "width": proc_stats["width"],
                "height": proc_stats["height"],
                "opencv_ms": opencv_ms,
                "gemini_sec": res["latency_sec"],
                "total_sec": total_sec,
                "analysis_text": res["text"],
            }
            saved_name = _save_report_files(payload)
            payload["saved_file"] = saved_name
            st.session_state["last_analysis"] = payload
            _log_experiment(
                image_name=active_image_name,
                width=proc_stats["width"],
                height=proc_stats["height"],
                opencv_mode=opencv_mode,
                prompt_mode=prompt_mode,
                total_sec=total_sec,
                text=res["text"],
            )

    if st.session_state["last_analysis"]:
        last = st.session_state["last_analysis"]
        render_kpi_grid(
            [
                ("Qayta ishlash vaqti", f"{last['total_sec']} s", f"OpenCV: {last['opencv_ms']} ms • LLM: {last['gemini_sec']} s"),
                ("Tasvir o‘lchami", f"{last['width']} × {last['height']}", "Piksel (kenglik × balandlik)"),
                ("OpenCV rejimi", last["opencv_mode"].split("(")[0].strip(), "Faol pre-processing quvuri"),
                ("Gemini modeli", last["model"], last["prompt_mode"].split("(")[0].strip()),
            ]
        )

        render_analysis_output(last["analysis_text"])
        st.caption(f"Hisobot avtomatik ravishda `outputs/{last['saved_file']}` fayliga saqlandi.")

        dl1, dl2, dl3 = st.columns(3)
        stem = Path(last["image_name"]).stem
        with dl1:
            st.download_button(
                "⬇️ Yuklab olish (.MD)",
                data=last["analysis_text"],
                file_name=f"{stem}_tahlil.md",
                mime="text/markdown",
                width="stretch",
            )
        with dl2:
            st.download_button(
                "⬇️ Yuklab olish (.TXT)",
                data=last["analysis_text"],
                file_name=f"{stem}_tahlil.txt",
                mime="text/plain",
                width="stretch",
            )
        with dl3:
            st.download_button(
                "⬇️ Yuklab olish (.JSON)",
                data=json.dumps(last, ensure_ascii=False, indent=2),
                file_name=f"{stem}_tahlil.json",
                mime="application/json",
                width="stretch",
            )


# ==============================================================================
# TAB 2: TAJRIBA-SINOV LABORATORIYASI (6 TA SHART)
# ==============================================================================
with tab2:
    render_section_header(
        "🧪 6-Shartli Tajriba-Sinov Laboratoriyasi",
        "Tasvir sifatining sun'iy buzilishi, OpenCV tiklash usullari, prompt strategiyalari va o‘lchamlar bo‘yicha tezlikni sinash maydoni.",
    )

    condition_options = [
        "1. Asl tasvir (Original)",
        "2. O‘lchami o‘zgartirilgan tasvir (Resized)",
        "3. Sun'iy shovqin qo‘shilgan tasvir (Noise + Denoise)",
        "4. Kontrasti pasaytirilgan/oshirilgan tasvir (Contrast + CLAHE)",
        "5. Turli promptlar taqqoslovi (Simple vs. Structured)",
        "6. Turli o‘lchamdagi tasvirlar tezligi (Latency benchmark)",
    ]

    ctrl1, ctrl2 = st.columns(2, gap="medium")
    with ctrl1:
        selected_condition = st.selectbox("Tajriba shartini tanlang:", options=condition_options)
    with ctrl2:
        lab_sample = st.selectbox(
            "Sinov uchun test grafikni tanlang:",
            options=[p.name for p in SAMPLE_PATHS],
            key="lab_sample_select",
        )

    lab_orig_rgb, _ = load_image_rgb(TEST_IMAGES_DIR / lab_sample)

    with st.container(border=True):
        st.markdown("##### Sinov shartini qo‘llash (Sun'iy buzish va OpenCV tiklash)")
        deg_col1, deg_col2 = st.columns(2)
        with deg_col1:
            degradation_choice = st.selectbox(
                "Sun'iy buzilish turi:",
                options=DEGRADATION_MODES,
                index=1 if "3." in selected_condition else (3 if "4." in selected_condition else 0),
            )
        with deg_col2:
            restore_choice = st.selectbox(
                "OpenCV tiklash usuli:",
                options=PREPROCESSING_MODES,
                index=3 if "3." in selected_condition else (2 if "4." in selected_condition else 1),
            )

    degraded_rgb = apply_synthetic_degradation(lab_orig_rgb, degradation_choice)
    restored_rgb, lab_cv_ms = process_image(
        degraded_rgb,
        mode=restore_choice,
        scale_factor=scale_factor,
        clahe_clip=clahe_clip,
        denoise_strength=denoise_strength,
    )

    deg_stats = get_image_stats(degraded_rgb)
    res_stats = get_image_stats(restored_rgb)

    c_deg, c_res = st.columns(2, gap="medium")
    with c_deg:
        with st.container(border=True):
            render_glass_container(
                "Buzilgan / Sinov Tasviri",
                meta=f"{deg_stats['width']}×{deg_stats['height']} px • {deg_stats['size_kb']} KB",
            )
            st.image(degraded_rgb, width="stretch")
    with c_res:
        with st.container(border=True):
            render_glass_container(
                "OpenCV Tiklangan Tasvir",
                meta=f"{res_stats['width']}×{res_stats['height']} px • {lab_cv_ms} ms",
            )
            st.image(restored_rgb, width="stretch")

    if selected_condition.startswith("5."):
        if st.button("⚖️ Oddiy vs Mukammal Prompt Taqqoslovini Ishga Tushirish", type="primary", width="stretch"):
            with st.spinner("Ikkala prompt strategiyasi bo‘yicha Gemini javoblari olinmoqda..."):
                simple_res = analyze_chart_with_gemini(
                    restored_rgb, api_key, selected_model, PROMPT_MODES[1]
                )
                struct_res = analyze_chart_with_gemini(
                    restored_rgb, api_key, selected_model, PROMPT_MODES[0]
                )
            p1, p2 = st.columns(2, gap="medium")
            with p1:
                with st.container(border=True):
                    st.markdown("##### Oddiy Prompt Natijasi")
                    if simple_res["error"]:
                        st.error(simple_res["error"])
                    else:
                        st.info(f"Vaqt: {simple_res['latency_sec']} s")
                        st.markdown(simple_res["text"])
                        _log_experiment(lab_sample, res_stats["width"], res_stats["height"], restore_choice, PROMPT_MODES[1], simple_res["latency_sec"], simple_res["text"])
            with p2:
                with st.container(border=True):
                    st.markdown("##### Mukammal Tuzilmali Prompt Natijasi")
                    if struct_res["error"]:
                        st.error(struct_res["error"])
                    else:
                        st.success(f"Vaqt: {struct_res['latency_sec']} s")
                        st.markdown(struct_res["text"])
                        _log_experiment(lab_sample, res_stats["width"], res_stats["height"], restore_choice, PROMPT_MODES[0], struct_res["latency_sec"], struct_res["text"])

    elif selected_condition.startswith("6."):
        if st.button("⏱️ 3 Xil O‘lchamda Tezlik (Latency) Sinovini Boshlash", type="primary", width="stretch"):
            scales = [0.5, 1.0, 1.5]
            bench_rows = []
            with st.spinner("Turli o‘lchamlarda Gemini kechikishi o‘lchanmoqda..."):
                for sc in scales:
                    scaled_img, sc_ms = process_image(lab_orig_rgb, PREPROCESSING_MODES[1], scale_factor=sc)
                    sc_stats = get_image_stats(scaled_img)
                    r = analyze_chart_with_gemini(scaled_img, api_key, selected_model, PROMPT_MODES[0])
                    if r["error"]:
                        st.error(r["error"])
                        break
                    total_s = round(r["latency_sec"] + sc_ms / 1000.0, 3)
                    bench_rows.append(
                        {
                            "Masshtab": f"{sc}x",
                            "O‘lcham (px)": f"{sc_stats['width']}×{sc_stats['height']}",
                            "OpenCV (ms)": sc_ms,
                            "Gemini API (s)": r["latency_sec"],
                            "Jami (s)": total_s,
                        }
                    )
                    _log_experiment(lab_sample, sc_stats["width"], sc_stats["height"], f"Resize {sc}x", PROMPT_MODES[0], total_s, r["text"])
            if bench_rows:
                bdf = pd.DataFrame(bench_rows)
                st.dataframe(bdf, width="stretch", hide_index=True)
                fig_bench = _build_plotly_latency_chart(
                    bdf["Masshtab"].tolist(),
                    bdf["Jami (s)"].tolist(),
                    "Tasvir Masshtabi Bo‘yicha Jami Tahlil Kechikishi (s)",
                )
                st.plotly_chart(fig_bench, width="stretch", config={"displayModeBar": False})
    else:
        if st.button("🔬 Buzilgan va Tiklangan Tasvirni Taqqoslab Tahlil Qilish", type="primary", width="stretch"):
            with st.spinner("Har ikkala holat Gemini orqali tahlil qilinmoqda..."):
                deg_res = analyze_chart_with_gemini(degraded_rgb, api_key, selected_model, PROMPT_MODES[0])
                res_res = analyze_chart_with_gemini(restored_rgb, api_key, selected_model, PROMPT_MODES[0])
            col_l, col_r = st.columns(2, gap="medium")
            with col_l:
                with st.container(border=True):
                    st.markdown("##### 1) Buzilgan Tasvir Tahlili")
                    if deg_res["error"]:
                        st.error(deg_res["error"])
                    else:
                        st.caption(f"Vaqt: {deg_res['latency_sec']} s")
                        st.markdown(deg_res["text"])
            with col_r:
                with st.container(border=True):
                    st.markdown("##### 2) OpenCV Tiklangan Tasvir Tahlili")
                    if res_res["error"]:
                        st.error(res_res["error"])
                    else:
                        st.caption(f"Vaqt: {res_res['latency_sec']} s (OpenCV: {lab_cv_ms} ms)")
                        st.markdown(res_res["text"])
                        _log_experiment(
                            lab_sample,
                            res_stats["width"],
                            res_stats["height"],
                            f"{degradation_choice} -> {restore_choice}",
                            PROMPT_MODES[0],
                            round(res_res["latency_sec"] + lab_cv_ms / 1000.0, 3),
                            res_res["text"],
                        )


# ==============================================================================
# TAB 3: SINOV NATIJALARI JURNALI
# ==============================================================================
with tab3:
    render_section_header(
        "📋 Sinov Natijalari Jurnali",
        "Barcha bajarilgan tahlil tajribalari, OpenCV usullari va kechikish metrikalari dinamik jurnali.",
    )
    history = st.session_state["test_history"]
    if not history:
        st.info("Hozircha sinov natijalari mavjud emas. 1- yoki 2-bo‘limda tahlilni ishga tushiring.")
    else:
        df = pd.DataFrame(history)
        avg_time = round(float(df["Vaqt (soniya)"].mean()), 3)
        fastest_time = round(float(df["Vaqt (soniya)"].min()), 3)
        render_kpi_grid(
            [
                ("Jami sinovlar", str(len(df)), "Jurnaldagi yozuvlar soni"),
                ("O‘rtacha vaqt", f"{avg_time} s", "OpenCV + Gemini umumiy kechikish"),
                ("Eng tez natija", f"{fastest_time} s", "Minimal qayd etilgan vaqt"),
                ("Noyob grafiklar", str(df["Rasm nomi"].nunique()), "Sinovdan o‘tgan fayllar"),
            ]
        )

        with st.container(border=True):
            fig_hist = _build_plotly_latency_chart(
                [f"#{n} ({name[:12]})" for n, name in zip(df["№"], df["Rasm nomi"])],
                df["Vaqt (soniya)"].tolist(),
                "Tajribalar Bo‘yicha Qayta Ishlash Tezligi Dinamikasi",
            )
            st.plotly_chart(fig_hist, width="stretch", config={"displayModeBar": False})

        st.dataframe(df, width="stretch", hide_index=True)

        exp1, exp2, exp3 = st.columns(3)
        with exp1:
            csv_data = df.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                "⬇️ Sinov jadvalini yuklab olish (.CSV)",
                data=csv_data,
                file_name="sinov_natijalari_jurnali.csv",
                mime="text/csv",
                width="stretch",
            )
        with exp2:
            md_table = _df_to_markdown(df)
            st.download_button(
                "⬇️ Sinov jadvalini yuklab olish (.MD)",
                data=md_table,
                file_name="sinov_natijalari_jurnali.md",
                mime="text/markdown",
                width="stretch",
            )
        with exp3:
            if st.button("🗑️ Jurnalni tozalash", width="stretch"):
                st.session_state["test_history"] = []
                st.rerun()
