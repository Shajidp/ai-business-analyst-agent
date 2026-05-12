# =============================================================================
# AI Business Analyst Agent
# File: src/ui_styles.py
# Purpose: Provides reusable CSS styling and UI components for the Streamlit
#          app. Injects a professional, business-dashboard visual style using
#          st.markdown with unsafe_allow_html=True.
# =============================================================================

"""
ui_styles.py

This module contains all custom CSS styling and reusable UI components for
the AI Business Analyst Agent Streamlit app.

It provides:
    - load_custom_css(): Injects global CSS into the Streamlit page.
    - render_hero_section(): Renders a modern hero banner with marquee.

Design philosophy:
    - Professional, clean, business-dashboard aesthetic.
    - White/light background with navy, blue, and grey accents.
    - Subtle animations only — no distracting effects.
    - Priority colours: green (low), amber (medium), red (high).
"""

import streamlit as st


# =============================================================================
# FUNCTION: load_custom_css
# Injects all custom CSS into the Streamlit page.
# Call this once at the top of app/streamlit_app.py before any other content.
# =============================================================================
def load_custom_css():
    """
    Injects custom CSS into the Streamlit app using st.markdown.
    Covers layout, typography, metrics, cards, sidebar, and priority styling.
    """

    st.markdown("""
    <style>

    /* =========================================================================
       GLOBAL PAGE LAYOUT
       Remove default Streamlit padding and set background colour.
    ========================================================================= */
    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        padding-left: 2rem;
        padding-right: 2rem;
        max-width: 1200px;
    }

    html, body, [class*="css"] {
        font-family: 'Segoe UI', Arial, sans-serif;
        background-color: #F7F9FC;
        color: #1C2B4A;
    }

    /* =========================================================================
       HERO CONTAINER
       Full-width banner at the top of the app.
    ========================================================================= */
    .hero-container {
        background: linear-gradient(135deg, #1C2B4A 0%, #2E5090 60%, #3A7BD5 100%);
        border-radius: 14px;
        padding: 2.5rem 2.5rem 1.8rem 2.5rem;
        margin-bottom: 1.8rem;
        box-shadow: 0 6px 24px rgba(44, 80, 144, 0.18);
        text-align: center;
        position: relative;
        overflow: hidden;
    }

    /* Subtle diagonal shimmer overlay on hero */
    .hero-container::before {
        content: "";
        position: absolute;
        top: -40%;
        left: -40%;
        width: 180%;
        height: 180%;
        background: repeating-linear-gradient(
            60deg,
            rgba(255,255,255,0.03) 0px,
            rgba(255,255,255,0.03) 1px,
            transparent 1px,
            transparent 40px
        );
        pointer-events: none;
    }

    /* =========================================================================
       HERO TITLE AND SUBTITLE
    ========================================================================= */
    .hero-title {
        font-size: 2.4rem;
        font-weight: 800;
        color: #FFFFFF;
        letter-spacing: 0.5px;
        margin-bottom: 0.5rem;
        text-shadow: 0 2px 8px rgba(0,0,0,0.18);
    }

    .hero-subtitle {
        font-size: 1.05rem;
        color: #B8D0F0;
        font-weight: 400;
        margin-bottom: 1.4rem;
        line-height: 1.6;
        max-width: 700px;
        margin-left: auto;
        margin-right: auto;
    }

    /* =========================================================================
       MARQUEE BANNER
       A horizontally scrolling text strip beneath the hero subtitle.
    ========================================================================= */
    .marquee {
        background: rgba(255, 255, 255, 0.10);
        border-radius: 8px;
        padding: 0.55rem 0;
        overflow: hidden;
        white-space: nowrap;
        width: 100%;
    }

    .marquee-content {
        display: inline-block;
        animation: marquee-scroll 28s linear infinite;
        font-size: 0.92rem;
        color: #D6E8FF;
        font-weight: 500;
        letter-spacing: 0.4px;
        padding-left: 100%;
    }

    @keyframes marquee-scroll {
        0%   { transform: translateX(0%); }
        100% { transform: translateX(-100%); }
    }

    /* Pause marquee on hover for readability */
    .marquee:hover .marquee-content {
        animation-play-state: paused;
    }

    /* =========================================================================
       SECTION CARDS
       Wraps major sections in a clean card container.
    ========================================================================= */
    .section-card {
        background-color: #FFFFFF;
        border-radius: 12px;
        padding: 1.6rem 1.8rem;
        margin-bottom: 1.4rem;
        border: 1px solid #E3EAF4;
        box-shadow: 0 2px 10px rgba(44, 80, 144, 0.07);
        transition: box-shadow 0.2s ease;
    }

    .section-card:hover {
        box-shadow: 0 4px 18px rgba(44, 80, 144, 0.13);
    }

    /* =========================================================================
       KPI / METRIC CARDS
       Styles the Streamlit st.metric cards to look more dashboard-like.
    ========================================================================= */
    .kpi-card {
        background: #FFFFFF;
        border-radius: 10px;
        padding: 1.1rem 1.2rem;
        border: 1px solid #DDE6F5;
        box-shadow: 0 2px 8px rgba(44, 80, 144, 0.07);
        text-align: center;
    }

    /* Override Streamlit's default metric container */
    [data-testid="metric-container"] {
        background-color: #FFFFFF;
        border: 1px solid #DDE6F5;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        box-shadow: 0 2px 8px rgba(44, 80, 144, 0.06);
        transition: box-shadow 0.2s ease;
    }

    [data-testid="metric-container"]:hover {
        box-shadow: 0 4px 14px rgba(44, 80, 144, 0.12);
    }

    [data-testid="metric-container"] label {
        font-size: 0.82rem !important;
        color: #6B7FA3 !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        font-size: 1.6rem !important;
        font-weight: 800 !important;
        color: #1C2B4A !important;
    }

    /* =========================================================================
       SECTION HEADERS (st.subheader)
    ========================================================================= */
    h2, h3 {
        color: #1C2B4A !important;
        font-weight: 700 !important;
        letter-spacing: 0.2px;
    }

    h3 {
        font-size: 1.15rem !important;
        border-left: 4px solid #3A7BD5;
        padding-left: 0.7rem;
        margin-top: 0.8rem !important;
    }

    /* =========================================================================
       INSIGHT AND RECOMMENDATION CARDS
    ========================================================================= */
    .insight-card {
        background-color: #FFFFFF;
        border-radius: 10px;
        padding: 1.3rem 1.5rem;
        margin-bottom: 1.1rem;
        border: 1px solid #E3EAF4;
        box-shadow: 0 2px 8px rgba(44, 80, 144, 0.06);
        border-left: 5px solid #3A7BD5;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }

    .insight-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 18px rgba(44, 80, 144, 0.12);
    }

    /* =========================================================================
       PRIORITY COLOUR CLASSES
       Used to colour-code insight and recommendation borders.
    ========================================================================= */

    /* High priority — red left border */
    .priority-high {
        border-left: 5px solid #E53E3E !important;
        background-color: #FFF5F5 !important;
    }

    /* Medium priority — amber left border */
    .priority-medium {
        border-left: 5px solid #DD8B00 !important;
        background-color: #FFFBF0 !important;
    }

    /* Low priority — teal/blue left border */
    .priority-low {
        border-left: 5px solid #2F9E6F !important;
        background-color: #F0FBF6 !important;
    }

    /* =========================================================================
       PRIORITY BADGE LABELS (inline spans)
    ========================================================================= */
    .badge-high {
        background-color: #FED7D7;
        color: #9B2335;
        border-radius: 20px;
        padding: 2px 10px;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.4px;
    }

    .badge-medium {
        background-color: #FEEBC8;
        color: #7B4F00;
        border-radius: 20px;
        padding: 2px 10px;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.4px;
    }

    .badge-low {
        background-color: #C6F6D5;
        color: #1A5C3A;
        border-radius: 20px;
        padding: 2px 10px;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.4px;
    }

    /* =========================================================================
       SIDEBAR STYLING
    ========================================================================= */
    [data-testid="stSidebar"] {
        background-color: #1C2B4A !important;
        border-right: 1px solid #2E3F6A;
    }

    [data-testid="stSidebar"] .css-1d391kg,
    [data-testid="stSidebar"] * {
        color: #C8D8F0 !important;
    }

    [data-testid="stSidebar"] .stRadio label {
        color: #B8D0F0 !important;
        font-size: 0.9rem;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #FFFFFF !important;
        border-left: none !important;
        padding-left: 0 !important;
    }

    /* =========================================================================
       STREAMLIT DIVIDER
    ========================================================================= */
    hr {
        border: none;
        border-top: 1px solid #E3EAF4;
        margin: 1.5rem 0;
    }

    /* =========================================================================
       DATAFRAME / TABLE STYLING
    ========================================================================= */
    [data-testid="stDataFrame"] {
        border-radius: 8px;
        border: 1px solid #E3EAF4;
        overflow: hidden;
    }

    /* =========================================================================
       FILE UPLOADER AREA
    ========================================================================= */
    [data-testid="stFileUploadDropzone"] {
        background-color: #EEF3FB !important;
        border: 2px dashed #3A7BD5 !important;
        border-radius: 10px !important;
        padding: 1.5rem !important;
        transition: background-color 0.2s ease;
    }

    [data-testid="stFileUploadDropzone"]:hover {
        background-color: #DDE8F8 !important;
    }

    /* =========================================================================
       DOWNLOAD BUTTON
    ========================================================================= */
    [data-testid="stDownloadButton"] button {
        background: linear-gradient(90deg, #2E5090 0%, #3A7BD5 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.65rem 2rem !important;
        font-size: 1rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.4px !important;
        box-shadow: 0 3px 10px rgba(58, 123, 213, 0.28) !important;
        transition: transform 0.15s ease, box-shadow 0.15s ease !important;
    }

    [data-testid="stDownloadButton"] button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 18px rgba(58, 123, 213, 0.38) !important;
    }

    /* =========================================================================
       SUCCESS / WARNING / INFO / ERROR MESSAGE BOXES
    ========================================================================= */
    [data-testid="stAlert"] {
        border-radius: 8px !important;
        font-size: 0.93rem !important;
    }

    /* =========================================================================
       EXPANDER
    ========================================================================= */
    [data-testid="stExpander"] {
        border: 1px solid #E3EAF4 !important;
        border-radius: 8px !important;
        background-color: #FAFCFF !important;
    }

    </style>
    """, unsafe_allow_html=True)


# =============================================================================
# FUNCTION: render_hero_section
# Renders a modern hero banner with the project title, subtitle, and marquee.
# Call this once near the top of app/streamlit_app.py, after load_custom_css().
# =============================================================================
def render_hero_section():
    """
    Renders the hero banner section at the top of the Streamlit app.
    Includes the project title, a short subtitle, and a scrolling marquee
    showing the analysis pipeline steps.
    """

    # Marquee text — the workflow steps shown in the scrolling banner
    marquee_text = (
        "📤 Upload Data &nbsp;→&nbsp; "
        "🔍 Profile Dataset &nbsp;→&nbsp; "
        "✅ Detect Quality Issues &nbsp;→&nbsp; "
        "📈 Automated EDA &nbsp;→&nbsp; "
        "📊 Visualise Trends &nbsp;→&nbsp; "
        "💡 Generate Business Insights &nbsp;→&nbsp; "
        "🎯 Recommend Actions &nbsp;→&nbsp; "
        "📥 Download Report &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "📤 Upload Data &nbsp;→&nbsp; "
        "🔍 Profile Dataset &nbsp;→&nbsp; "
        "✅ Detect Quality Issues &nbsp;→&nbsp; "
        "📈 Automated EDA &nbsp;→&nbsp; "
        "📊 Visualise Trends &nbsp;→&nbsp; "
        "💡 Generate Business Insights &nbsp;→&nbsp; "
        "🎯 Recommend Actions &nbsp;→&nbsp; "
        "📥 Download Report"
    )

    st.markdown(f"""
    <div class="hero-container">
        <div class="hero-title">📊 AI Business Analyst Agent</div>
        <div class="hero-subtitle">
            Upload any CSV or Excel business dataset and get instant automated profiling,
            data quality checks, exploratory analysis, interactive charts,
            rule-based insights, and a downloadable Excel report —
            all without writing a single line of code.
        </div>
        <div class="marquee">
            <span class="marquee-content">{marquee_text}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)