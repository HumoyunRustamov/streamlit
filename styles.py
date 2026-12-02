"""Dark Obsidian Glass dizayn tizimi, CSS animatsiyalari va qayta ishlatiluvchi UI komponentlar."""

from __future__ import annotations

import html
import re

import streamlit as st


def inject_custom_css() -> None:
    """Ilova uchun markazlashtirilgan Dark Obsidian Glass CSS tizimini yuklaydi."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

        :root {
            --bg-canvas: #070B14;
            --bg-surface: rgba(15, 23, 42, 0.62);
            --bg-surface-strong: rgba(15, 23, 42, 0.84);
            --bg-surface-hover: rgba(30, 41, 59, 0.72);
            --border-glass: rgba(148, 163, 184, 0.16);
            --border-luminous: rgba(99, 102, 241, 0.45);
            --accent-primary: #6366F1;
            --accent-secondary: #38BDF8;
            --accent-emerald: #10B981;
            --accent-amber: #F59E0B;
            --text-primary: #F8FAFC;
            --text-secondary: #94A3B8;
            --text-muted: #64748B;
            --radius-lg: 16px;
            --radius-md: 12px;
            --blur-glass: 16px;
            --shadow-glass: 0 12px 36px -8px rgba(2, 6, 23, 0.65), inset 0 1px 0 rgba(255, 255, 255, 0.06);
            --transition-smooth: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
        }

        /* --- Standart Streamlit ortiqcha elementlarini xavfsiz yashirish --- */
        #MainMenu,
        footer,
        [data-testid="stDecoration"],
        [data-testid="stDeployButton"] {
            visibility: hidden !important;
            display: none !important;
        }

        [data-testid="stHeader"] {
            background: transparent !important;
            backdrop-filter: none !important;
        }

        /* --- Asosiy fon va animatsiyali Aurora mesh --- */
        [data-testid="stAppViewContainer"] {
            background-color: var(--bg-canvas) !important;
            font-family: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
            color: var(--text-primary);
        }

        [data-testid="stAppViewContainer"]::before {
            content: "";
            position: fixed;
            inset: -20%;
            z-index: 0;
            pointer-events: none;
            background:
                radial-gradient(circle at 18% 20%, rgba(99, 102, 241, 0.16) 0%, transparent 42%),
                radial-gradient(circle at 82% 16%, rgba(56, 189, 248, 0.12) 0%, transparent 38%),
                radial-gradient(circle at 55% 84%, rgba(16, 185, 129, 0.09) 0%, transparent 45%);
            animation: auroraDrift 18s ease-in-out infinite alternate;
        }

        .main .block-container {
            position: relative;
            z-index: 1;
            padding-top: 1.5rem !important;
            padding-bottom: 3rem !important;
            max-width: 1380px;
        }

        /* --- Tipografiya --- */
        h1, h2, h3, h4, .hero-title, .section-title {
            font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
            letter-spacing: -0.02em !important;
            color: var(--text-primary) !important;
        }

        .mono-num {
            font-family: 'JetBrains Mono', monospace !important;
            font-variant-numeric: tabular-nums;
        }

        /* --- Sof CSS Animatsiyalar --- */
        @keyframes auroraDrift {
            0% { transform: translate3d(0, 0, 0) scale(1); }
            50% { transform: translate3d(-2%, 1.5%, 0) scale(1.04); }
            100% { transform: translate3d(2%, -1.5%, 0) scale(1.02); }
        }

        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translate3d(0, 14px, 0);
            }
            to {
                opacity: 1;
                transform: translate3d(0, 0, 0);
            }
        }

        @keyframes pulseDot {
            0%, 100% {
                transform: scale(1);
                box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.55);
            }
            50% {
                transform: scale(1.18);
                box-shadow: 0 0 0 6px rgba(16, 185, 129, 0);
            }
        }

        .stagger-1 { animation: fadeInUp 0.5s cubic-bezier(0.16, 1, 0.3, 1) 0.04s both; }
        .stagger-2 { animation: fadeInUp 0.5s cubic-bezier(0.16, 1, 0.3, 1) 0.12s both; }
        .stagger-3 { animation: fadeInUp 0.5s cubic-bezier(0.16, 1, 0.3, 1) 0.20s both; }
        .stagger-4 { animation: fadeInUp 0.5s cubic-bezier(0.16, 1, 0.3, 1) 0.28s both; }

        /* --- Hero Banner --- */
        .obsidian-hero {
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.82), rgba(30, 41, 59, 0.55));
            backdrop-filter: blur(var(--blur-glass));
            -webkit-backdrop-filter: blur(var(--blur-glass));
            border: 1px solid var(--border-glass);
            border-top: 1px solid rgba(255, 255, 255, 0.12);
            border-radius: 20px;
            padding: 1.55rem 1.85rem;
            margin-bottom: 1.35rem;
            box-shadow: var(--shadow-glass);
            position: relative;
            overflow: hidden;
        }

        .obsidian-hero::after {
            content: "";
            position: absolute;
            top: 0;
            right: 0;
            width: 280px;
            height: 100%;
            background: radial-gradient(circle at top right, rgba(99, 102, 241, 0.22), transparent 70%);
            pointer-events: none;
        }

        .hero-eyebrow {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.74rem;
            text-transform: uppercase;
            letter-spacing: 0.12em;
            color: var(--accent-secondary);
            margin-bottom: 0.4rem;
        }

        .hero-title {
            font-size: 1.95rem;
            font-weight: 800;
            line-height: 1.2;
            margin: 0 0 0.35rem 0;
            background: linear-gradient(90deg, #FFFFFF 0%, #CBD5E1 65%, #A5B4FC 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .hero-subtitle {
            font-size: 0.96rem;
            color: var(--text-secondary);
            margin: 0 0 1rem 0;
            max-width: 780px;
            line-height: 1.5;
        }

        .badge-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.55rem;
            align-items: center;
        }

        .glass-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.32rem 0.82rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
            background: rgba(15, 23, 42, 0.72);
            border: 1px solid var(--border-glass);
            color: var(--text-primary);
            transition: var(--transition-smooth);
        }

        .glass-badge:hover {
            border-color: var(--border-luminous);
            transform: translateY(-1px);
        }

        .glass-badge.ok {
            border-color: rgba(16, 185, 129, 0.4);
            background: rgba(16, 185, 129, 0.12);
            color: #34D399;
        }

        .glass-badge.warn {
            border-color: rgba(245, 158, 11, 0.4);
            background: rgba(245, 158, 11, 0.12);
            color: #FBBF24;
        }

        .glass-badge.indigo {
            border-color: rgba(99, 102, 241, 0.42);
            background: rgba(99, 102, 241, 0.14);
            color: #C7D2FE;
        }

        .live-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: var(--accent-emerald);
            display: inline-block;
            animation: pulseDot 2s infinite;
        }

        .warn-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: var(--accent-amber);
            display: inline-block;
        }

        /* --- KPI Grid & Glass Cards --- */
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.9rem;
            margin: 0.9rem 0 1.25rem 0;
        }

        .glass-kpi {
            background: var(--bg-surface);
            backdrop-filter: blur(var(--blur-glass));
            -webkit-backdrop-filter: blur(var(--blur-glass));
            border: 1px solid var(--border-glass);
            border-radius: var(--radius-lg);
            padding: 1.05rem 1.2rem;
            box-shadow: var(--shadow-glass);
            transition: var(--transition-smooth);
            position: relative;
            overflow: hidden;
        }

        .glass-kpi::before {
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 2px;
            background: linear-gradient(90deg, rgba(99, 102, 241, 0.7), rgba(56, 189, 248, 0.5), transparent);
            opacity: 0.6;
        }

        .glass-kpi:hover {
            transform: translateY(-4px);
            border-color: var(--border-luminous);
            background: var(--bg-surface-hover);
        }

        .kpi-label {
            font-size: 0.74rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--text-secondary);
            margin-bottom: 0.4rem;
        }

        .kpi-value {
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.28rem;
            font-weight: 700;
            color: var(--text-primary);
            line-height: 1.25;
            word-break: break-word;
        }

        .kpi-hint {
            font-size: 0.78rem;
            color: var(--text-muted);
            margin-top: 0.35rem;
        }

        /* --- Shishasimon konteyner sarlavhalari --- */
        .glass-card-header {
            background: var(--bg-surface);
            backdrop-filter: blur(12px);
            border: 1px solid var(--border-glass);
            border-radius: var(--radius-md);
            padding: 0.8rem 1.1rem;
            margin-bottom: 0.65rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            transition: var(--transition-smooth);
        }

        .glass-card-header:hover {
            border-color: rgba(148, 163, 184, 0.32);
        }

        .glass-card-title {
            font-size: 0.94rem;
            font-weight: 700;
            color: var(--text-primary);
        }

        .glass-card-meta {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.76rem;
            color: var(--accent-secondary);
            background: rgba(56, 189, 248, 0.1);
            border: 1px solid rgba(56, 189, 248, 0.25);
            padding: 0.18rem 0.55rem;
            border-radius: 999px;
        }

        .section-banner {
            margin: 0.4rem 0 1rem 0;
            padding: 0.9rem 1.15rem;
            border-radius: var(--radius-lg);
            background: rgba(15, 23, 42, 0.5);
            border: 1px solid var(--border-glass);
        }

        .section-title {
            font-size: 1.15rem;
            font-weight: 700;
            margin: 0 0 0.2rem 0;
        }

        .section-subtitle {
            font-size: 0.88rem;
            color: var(--text-secondary);
            margin: 0;
        }

        /* --- Tahlil natijasi va shishasimon Streamlit konteynerlari --- */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background: rgba(15, 23, 42, 0.62) !important;
            backdrop-filter: blur(var(--blur-glass)) !important;
            -webkit-backdrop-filter: blur(var(--blur-glass)) !important;
            border: 1px solid var(--border-glass) !important;
            border-radius: var(--radius-lg) !important;
            box-shadow: var(--shadow-glass) !important;
            transition: var(--transition-smooth) !important;
        }

        [data-testid="stVerticalBlockBorderWrapper"]:hover {
            border-color: rgba(99, 102, 241, 0.36) !important;
        }

        .analysis-section-pill {
            display: inline-block;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            font-weight: 600;
            color: #C7D2FE;
            background: rgba(99, 102, 241, 0.18);
            border: 1px solid rgba(99, 102, 241, 0.38);
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            margin-bottom: 0.5rem;
        }

        /* --- Yon panel (Sidebar) --- */
        [data-testid="stSidebar"] {
            background: rgba(9, 14, 26, 0.96) !important;
            border-right: 1px solid var(--border-glass) !important;
            z-index: 2 !important;
        }

        [data-testid="stSidebarContent"] {
            height: 100vh !important;
            max-height: 100vh !important;
            overflow-y: auto !important;
            overflow-x: hidden !important;
            overscroll-behavior: contain;
        }

        [data-testid="stSidebarUserContent"] {
            padding-bottom: 3rem !important;
        }

        [data-testid="stSidebarContent"]::-webkit-scrollbar {
            width: 6px;
        }

        [data-testid="stSidebarContent"]::-webkit-scrollbar-track {
            background: transparent;
        }

        [data-testid="stSidebarContent"]::-webkit-scrollbar-thumb {
            background: rgba(148, 163, 184, 0.28);
            border-radius: 999px;
        }

        [data-testid="stSidebarContent"]::-webkit-scrollbar-thumb:hover {
            background: rgba(99, 102, 241, 0.65);
        }

        [data-testid="stSidebar"] .stExpander {
            background: rgba(15, 23, 42, 0.55) !important;
            border: 1px solid var(--border-glass) !important;
            border-radius: var(--radius-md) !important;
            margin-bottom: 0.65rem;
            transition: var(--transition-smooth);
        }

        [data-testid="stSidebar"] .stExpander:hover {
            border-color: rgba(99, 102, 241, 0.35) !important;
        }

        /* --- Tablar (Pill Navigation) --- */
        .stTabs [data-baseweb="tab-list"] {
            gap: 0.5rem;
            background: rgba(15, 23, 42, 0.65);
            border: 1px solid var(--border-glass);
            border-radius: 14px;
            padding: 0.35rem;
            backdrop-filter: blur(12px);
            margin-bottom: 1.1rem;
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 10px !important;
            padding: 0.55rem 1.15rem !important;
            font-weight: 600 !important;
            color: var(--text-secondary) !important;
            border: 1px solid transparent !important;
            transition: var(--transition-smooth) !important;
        }

        .stTabs [data-baseweb="tab"]:hover {
            color: var(--text-primary) !important;
            background: rgba(99, 102, 241, 0.1) !important;
        }

        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, rgba(99, 102, 241, 0.28), rgba(56, 189, 248, 0.18)) !important;
            color: #FFFFFF !important;
            border: 1px solid rgba(99, 102, 241, 0.45) !important;
            box-shadow: 0 4px 16px rgba(99, 102, 241, 0.22);
        }

        .stTabs [data-baseweb="tab-highlight"] {
            display: none !important;
        }

        /* --- Tugmalar (Gradient Sheen + Tactile Press) --- */
        .stButton > button,
        [data-testid="stDownloadButton"] > button {
            border-radius: var(--radius-md) !important;
            border: 1px solid var(--border-glass) !important;
            background: rgba(15, 23, 42, 0.72) !important;
            color: var(--text-primary) !important;
            font-weight: 600 !important;
            padding: 0.55rem 1rem !important;
            transition: var(--transition-smooth) !important;
            position: relative;
            overflow: hidden;
        }

        .stButton > button:hover,
        [data-testid="stDownloadButton"] > button:hover {
            transform: translateY(-2px);
            border-color: var(--border-luminous) !important;
            background: rgba(30, 41, 59, 0.85) !important;
            box-shadow: 0 8px 22px -6px rgba(99, 102, 241, 0.35);
        }

        .stButton > button:active,
        [data-testid="stDownloadButton"] > button:active {
            transform: scale(0.98) !important;
        }

        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #6366F1 0%, #4F46E5 55%, #0EA5E9 100%) !important;
            border: 1px solid rgba(165, 180, 252, 0.45) !important;
            color: #FFFFFF !important;
            box-shadow: 0 10px 28px -6px rgba(99, 102, 241, 0.5);
        }

        .stButton > button[kind="primary"]:hover {
            box-shadow: 0 14px 34px -6px rgba(99, 102, 241, 0.7);
            filter: brightness(1.08);
        }

        /* --- Kiritish maydonlari va Selectbox --- */
        .stTextInput input,
        .stTextArea textarea,
        .stSelectbox [data-baseweb="select"] > div {
            background: rgba(15, 23, 42, 0.72) !important;
            border: 1px solid var(--border-glass) !important;
            border-radius: var(--radius-md) !important;
            color: var(--text-primary) !important;
            transition: var(--transition-smooth) !important;
        }

        .stTextInput input:focus,
        .stTextArea textarea:focus {
            border-color: var(--accent-primary) !important;
            box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.25) !important;
        }

        /* --- Fayl yuklagich --- */
        [data-testid="stFileUploader"] section {
            background: rgba(15, 23, 42, 0.56) !important;
            border: 1.5px dashed rgba(99, 102, 241, 0.42) !important;
            border-radius: var(--radius-lg) !important;
            transition: var(--transition-smooth) !important;
        }

        [data-testid="stFileUploader"] section:hover {
            border-color: var(--accent-secondary) !important;
            background: rgba(30, 41, 59, 0.68) !important;
        }

        /* --- Tasvirlar va Jadval --- */
        [data-testid="stImage"] img {
            border-radius: var(--radius-md);
            border: 1px solid var(--border-glass);
            box-shadow: 0 8px 24px rgba(2, 6, 23, 0.45);
        }

        [data-testid="stDataFrame"] {
            border: 1px solid var(--border-glass) !important;
            border-radius: var(--radius-lg) !important;
            overflow: hidden;
        }

        /* --- Responsiv moslashuv --- */
        @media (max-width: 960px) {
            .kpi-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
            .hero-title {
                font-size: 1.5rem;
            }
        }

        @media (max-width: 560px) {
            .kpi-grid {
                grid-template-columns: 1fr;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_status_badge(label: str, variant: str = "indigo", live: bool = False) -> str:
    """Jonli indikatorli shishasimon status badge HTML matnini qaytaradi."""
    dot_html = ""
    if live:
        dot_class = "live-dot" if variant == "ok" else "warn-dot"
        dot_html = f'<span class="{dot_class}"></span>'
    safe_label = html.escape(label)
    return f'<span class="glass-badge {variant}">{dot_html}{safe_label}</span>'


def render_hero(title: str, subtitle: str, badges_html: str) -> None:
    """Asosiy Obsidian Glass sarlavha bannerini chizadi."""
    safe_title = html.escape(title)
    safe_subtitle = html.escape(subtitle)
    st.markdown(
        f"""
        <div class="obsidian-hero stagger-1">
            <div class="hero-eyebrow">MULTIMODAL VISION &bull; OPENCV PIPELINE &bull; GEMINI AI</div>
            <div class="hero-title">{safe_title}</div>
            <div class="hero-subtitle">{safe_subtitle}</div>
            <div class="badge-row">{badges_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_grid(items: list[tuple[str, str, str]]) -> None:
    """4 ta animatsiyali shishasimon KPI kartasini grid shaklida chiqaradi."""
    cards_html = []
    for idx, (label, value, hint) in enumerate(items, start=1):
        stagger = f"stagger-{min(idx, 4)}"
        cards_html.append(
            f'<div class="glass-kpi {stagger}">'
            f'<div class="kpi-label">{html.escape(label)}</div>'
            f'<div class="kpi-value">{html.escape(value)}</div>'
            f'<div class="kpi-hint">{html.escape(hint)}</div>'
            f"</div>"
        )
    st.markdown(f'<div class="kpi-grid">{"".join(cards_html)}</div>', unsafe_allow_html=True)


def render_glass_container(title: str, meta: str = "") -> None:
    """Tasvir yoki blok ustidagi ixcham shishasimon sarlavha kartasini chizadi."""
    meta_html = f'<span class="glass-card-meta">{html.escape(meta)}</span>' if meta else ""
    st.markdown(
        f'<div class="glass-card-header">'
        f'<span class="glass-card-title">{html.escape(title)}</span>'
        f"{meta_html}</div>",
        unsafe_allow_html=True,
    )


def render_section_header(title: str, subtitle: str) -> None:
    """Bo‘limlar uchun ixcham sarlavha banneri chiqaradi."""
    st.markdown(
        f'<div class="section-banner stagger-1">'
        f'<div class="section-title">{html.escape(title)}</div>'
        f'<p class="section-subtitle">{html.escape(subtitle)}</p>'
        f"</div>",
        unsafe_allow_html=True,
    )


def render_analysis_output(markdown_text: str) -> None:
    """Gemini tahlilini 5-bandli strukturali shishasimon kartochkalarda chiqaradi."""
    parts = re.split(r"(?m)^###\s+", markdown_text.strip())
    sections = [p.strip() for p in parts if p.strip()]

    if len(sections) >= 3:
        for idx, section in enumerate(sections, start=1):
            lines = section.splitlines()
            heading = lines[0].strip()
            body = "\n".join(lines[1:]).strip()
            with st.container(border=True):
                st.markdown(
                    f'<span class="analysis-section-pill">BO‘LIM {idx:02d}</span>',
                    unsafe_allow_html=True,
                )
                st.markdown(f"#### {heading}")
                if body:
                    st.markdown(body)
    else:
        with st.container(border=True):
            st.markdown(markdown_text)
