
import html
import os
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Smart Ticket Intelligence",
    page_icon="🎫",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =====================================================
# 2. PROJECT PATHS AND API CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
TRAIN_FILE = DATA_DIR / "train-00000-of-00001.parquet"

try:
    API_BASE_URL = st.secrets.get("api", {}).get(
        "base_url",
        os.getenv("API_BASE_URL", "http://127.0.0.1:8000"),
    )
except Exception:
    API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

API_BASE_URL = str(API_BASE_URL).rstrip("/")


# =====================================================
# 3. LOAD TRAINING DATA AND CONNECT TO API
# =====================================================

@st.cache_data
def load_dataset():
    return pd.read_parquet(TRAIN_FILE)


train_df = load_dataset()



def api_request(method: str, endpoint: str, **kwargs):
    """Send an authenticated HTTP request to the FastAPI backend."""
    url = f"{API_BASE_URL}{endpoint}"

    # Get the current user's access token.
    token = st.session_state.get("access_token")

    # Preserve existing headers and add JWT when available.
    headers = kwargs.pop("headers", {})

    if token:
        headers["Authorization"] = f"Bearer {token}"

    timeout = kwargs.pop("timeout", 15)

    try:
        response = requests.request(
            method=method,
            url=url,
            timeout=timeout,
            headers=headers,
            **kwargs,
        )

        if response.status_code == 204:
            return None

        response.raise_for_status()

        if response.content:
            return response.json()

        return None

    except requests.exceptions.HTTPError as error:
        try:
            detail = response.json().get("detail", response.text)
        except (ValueError, AttributeError):
            detail = response.text

        raise RuntimeError(
            f"API returned HTTP {response.status_code}: {detail}"
        ) from error

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            "Could not connect to the FastAPI backend. "
            f"Make sure the API is running at {API_BASE_URL}. "
            f"Technical details: {error}"
        ) from error

# =====================================================
# 4. CONFIGURATION
# =====================================================

suggested_actions = {
    "Network": "Check network connectivity, router and DNS settings.",
    "Hardware": "Inspect the affected hardware device.",
    "Software": "Review application logs and software configuration.",
    "Access/Accounts": "Verify account permissions and credentials.",
    "Security": "Escalate this ticket to the security team.",
    "Email": "Check mail server and email account settings.",
    "Printer": "Check printer connectivity, drivers and print queue.",
    "Other": "Assign this ticket for manual review.",
}

priority_colors = {
    "Critical": "#EF4444",
    "High": "#F97316",
    "Medium": "#3B82F6",
    "Low": "#22C55E",
}

priority_order = ["Critical", "High", "Medium", "Low"]

# =====================================================
# 5. THEME
# =====================================================

st.sidebar.markdown("## 🎨 Appearance")
appearance = st.sidebar.radio(
    "Choose Theme",
    ["Light", "Dark"],
    horizontal=True,
    key="theme_choice",
)
IS_DARK = appearance == "Dark"

if IS_DARK:
    C = {
        "bg": "#0B1220",
        "card": "#111C2F",
        "card_alt": "#16243B",
        "text": "#F1F5F9",
        "muted": "#94A3B8",
        "border": "#26354D",
        "input": "#0F1A2C",
        "placeholder": "#64748B",
        "grid": "#26354D",
        "accent": "#3B82F6",
        "accent_hover": "#2563EB",
        "sidebar": "#070D19",
        "shadow": "0 4px 16px rgba(0,0,0,.35)",
        "plotly": "plotly_dark",
        "scheme": "dark",
        "info_bg": "rgba(59,130,246,.15)",
        "info_fg": "#BFDBFE",
        "info_bd": "#1E40AF",
        "ok_bg": "rgba(34,197,94,.15)",
        "ok_fg": "#BBF7D0",
        "ok_bd": "#166534",
        "warn_bg": "rgba(245,158,11,.15)",
        "warn_fg": "#FDE68A",
        "warn_bd": "#92400E",
    }
else:
    C = {
        "bg": "#F3F6FB",
        "card": "#FFFFFF",
        "card_alt": "#F8FAFC",
        "text": "#0F172A",
        "muted": "#475569",
        "border": "#E2E8F0",
        "input": "#FFFFFF",
        "placeholder": "#94A3B8",
        "grid": "#E2E8F0",
        "accent": "#2563EB",
        "accent_hover": "#1D4ED8",
        "sidebar": "#0F1B33",
        "shadow": "0 4px 16px rgba(15,35,65,.07)",
        "plotly": "plotly_white",
        "scheme": "light",
        "info_bg": "#EFF6FF",
        "info_fg": "#1E3A8A",
        "info_bd": "#BFDBFE",
        "ok_bg": "#F0FDF4",
        "ok_fg": "#14532D",
        "ok_bd": "#BBF7D0",
        "warn_bg": "#FFFBEB",
        "warn_fg": "#78350F",
        "warn_bd": "#FDE68A",
    }

# =====================================================
# 6. CUSTOM CSS
# =====================================================

CSS_VARS = f"""
:root {{
    --bg: {C['bg']};
    --card: {C['card']};
    --card-alt: {C['card_alt']};
    --text: {C['text']};
    --muted: {C['muted']};
    --border: {C['border']};
    --input: {C['input']};
    --placeholder: {C['placeholder']};
    --accent: {C['accent']};
    --accent-hover: {C['accent_hover']};
    --sidebar: {C['sidebar']};
    --shadow: {C['shadow']};
    color-scheme: {C['scheme']};
}}
"""

CSS_STATIC = """
/* ---------- App shell ---------- */
html, body, .stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stHeader"],
[data-testid="stBottom"] {
    background-color: var(--bg) !important;
}
[data-testid="stHeader"] * { color: var(--muted) !important; }

/* ---------- Hide three-dot menu, Deploy button and footer ---------- */
#MainMenu,
[data-testid="stMainMenu"],
[data-testid="stToolbar"],
[data-testid="stAppDeployButton"],
[data-testid="stDeployButton"],
.stDeployButton,
footer {
    display: none !important;
    visibility: hidden !important;
}

/* ---------- Hide sidebar collapse/expand arrow ---------- */
section[data-testid="stSidebar"],
section[data-testid="stSidebar"][aria-expanded="false"] {
    transform: none !important;
    margin-left: 0 !important;
    left: 0 !important;
    visibility: visible !important;
    min-width: 21rem !important;
    width: 21rem !important;
}
[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"],
[data-testid="stExpandSidebarButton"] {
    display: none !important;
    visibility: hidden !important;
}

.block-container {
    padding-top: 2.2rem;
    padding-bottom: 3rem;
    max-width: 1400px;
}

/* ---------- Typography ---------- */
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3,
[data-testid="stMain"] h4 {
    color: var(--text) !important;
    font-weight: 700 !important;
    letter-spacing: -0.01em;
}
[data-testid="stMain"] p,
[data-testid="stMain"] li,
[data-testid="stMain"] label,
[data-testid="stMain"] [data-testid="stWidgetLabel"] *,
[data-testid="stMain"] [data-testid="stCaptionContainer"] * {
    color: var(--muted) !important;
}
[data-testid="stMain"] hr { border-color: var(--border) !important; }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
    background-color: var(--sidebar) !important;
    border-right: 1px solid rgba(255,255,255,.06);
}
section[data-testid="stSidebar"] * { color: #E6EDF8 !important; }
section[data-testid="stSidebar"] hr { border-color: #2A3A57 !important; }
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {
    color: #8EA0BE !important;
}

/* ---------- Metric cards ---------- */
[data-testid="stMetric"] {
    background-color: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 16px;
    padding: 20px 22px;
    box-shadow: var(--shadow);
}
[data-testid="stMetricLabel"] * { color: var(--muted) !important; font-weight: 500; }
[data-testid="stMetricValue"] * { color: var(--text) !important; font-weight: 700 !important; }

/* ---------- Inputs ---------- */
[data-testid="stMain"] input,
[data-testid="stMain"] textarea {
    background-color: var(--input) !important;
    color: var(--text) !important;
    -webkit-text-fill-color: var(--text) !important;
    caret-color: var(--text) !important;
}
[data-testid="stMain"] [data-baseweb="input"],
[data-testid="stMain"] [data-baseweb="textarea"],
[data-testid="stMain"] [data-baseweb="base-input"] {
    background-color: var(--input) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
}
[data-testid="stMain"] [data-baseweb="input"]:focus-within,
[data-testid="stMain"] [data-baseweb="textarea"]:focus-within {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(59,130,246,.25) !important;
}
[data-testid="stMain"] input::placeholder,
[data-testid="stMain"] textarea::placeholder {
    color: var(--placeholder) !important;
    -webkit-text-fill-color: var(--placeholder) !important;
    opacity: 1 !important;
}

/* ---------- Selectbox + dropdown ---------- */
[data-baseweb="select"] > div {
    background-color: var(--input) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
}
[data-testid="stMain"] [data-baseweb="select"] * { color: var(--text) !important; }
[data-testid="stMain"] [data-baseweb="select"] svg { fill: var(--muted) !important; }

div[data-baseweb="popover"],
div[data-baseweb="popover"] > div,
div[data-baseweb="popover"] ul,
div[data-baseweb="menu"] {
    background-color: var(--card) !important;
    border-radius: 10px;
}
div[data-baseweb="popover"] li,
div[data-baseweb="popover"] li * {
    background-color: var(--card) !important;
    color: var(--text) !important;
}
div[data-baseweb="popover"] li:hover,
div[data-baseweb="popover"] li[aria-selected="true"] {
    background-color: var(--card-alt) !important;
}

/* ---------- Buttons ---------- */
.stButton button,
.stFormSubmitButton button {
    background-color: var(--accent) !important;
    border: none !important;
    border-radius: 10px;
    padding: .6rem 1rem;
    font-weight: 600;
    transition: background-color .15s ease, transform .05s ease;
}
.stButton button *,
.stFormSubmitButton button * { color: #FFFFFF !important; }
.stButton button:hover,
.stFormSubmitButton button:hover { background-color: var(--accent-hover) !important; }
.stFormSubmitButton button:active { transform: scale(.99); }

/* ---------- Download button ---------- */
.stDownloadButton button {
    background-color: var(--accent) !important;
    border: none !important;
    border-radius: 10px;
    padding: .6rem 1.2rem;
    font-weight: 600;
}
.stDownloadButton button * { color: #FFFFFF !important; }
.stDownloadButton button:hover { background-color: var(--accent-hover) !important; }

/* ---------- Form card ---------- */
[data-testid="stForm"] {
    background-color: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 16px;
    padding: 24px;
    box-shadow: var(--shadow);
}

/* ---------- Custom components ---------- */
.section-title {
    color: var(--text);
    font-size: 18px;
    font-weight: 700;
    margin: 6px 0 14px 0;
}
.page-description {
    color: var(--muted);
    font-size: 15px;
    margin-top: -6px;
    margin-bottom: 26px;
}
.card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 6px 14px 10px 14px;
    box-shadow: var(--shadow);
}
.result-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 20px 24px;
    box-shadow: var(--shadow);
}
.result-label { color: var(--muted); font-size: 14px; font-weight: 500; margin-bottom: 8px; }
.result-value { color: var(--text); font-size: 28px; font-weight: 700; }

.callout {
    border-radius: 12px;
    padding: 14px 18px;
    font-size: 15px;
    line-height: 1.5;
    margin: 8px 0 16px 0;
    border: 1px solid;
}

.badge {
    display: inline-block;
    padding: 3px 11px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
    border: 1px solid;
}

/* ---------- HTML data table ---------- */
.table-wrap {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 16px;
    box-shadow: var(--shadow);
    overflow: auto;
    max-height: 520px;
}
table.dt { width: 100%; border-collapse: collapse; font-size: 14px; }
table.dt thead th {
    position: sticky; top: 0;
    background: var(--card-alt);
    color: var(--muted);
    text-align: left;
    font-weight: 600;
    padding: 12px 16px;
    border-bottom: 1px solid var(--border);
    white-space: nowrap;
}
table.dt tbody td {
    color: var(--text);
    padding: 11px 16px;
    border-bottom: 1px solid var(--border);
    vertical-align: top;
}
table.dt tbody tr:last-child td { border-bottom: none; }
table.dt tbody tr:hover td { background: var(--card-alt); }

/* ---------- AI Assistant chat ---------- */
[data-testid="stChatMessage"] {
    background: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 16px !important;
    padding: 1rem 1.15rem !important;
    box-shadow: var(--shadow);
    margin-bottom: .8rem;
}

/* Streamlit's default chat markdown can keep a low-contrast text color.
   Explicitly apply the active theme to every text element in chat messages. */
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] li,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] ul,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] ol,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] strong,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] em,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] span,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h1,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h2,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h3,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h4,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] blockquote {
    color: var(--text) !important;
}
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] a {
    color: var(--accent) !important;
}
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] code,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] pre {
    background-color: var(--card-alt) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px;
}
[data-testid="stChatInput"] {
    border-color: var(--border) !important;
    background-color: var(--input) !important;
}
[data-testid="stChatInput"] textarea {
    color: var(--text) !important;
    -webkit-text-fill-color: var(--text) !important;
    caret-color: var(--text) !important;
}
.chat-intro {
    background: var(--card);
    border: 1px solid var(--border);
    border-left: 4px solid var(--accent);
    border-radius: 14px;
    padding: 16px 20px;
    margin: 8px 0 22px 0;
    box-shadow: var(--shadow);
}
.chat-intro-title {
    color: var(--text);
    font-size: 16px;
    font-weight: 700;
    margin-bottom: 5px;
}
.chat-intro-copy {
    color: var(--muted);
    font-size: 14px;
    line-height: 1.55;
}

/* ---------- Theme-wide contrast and Streamlit native states ---------- */
/* Streamlit chat composer is mounted in stBottom, outside stMain. */
[data-testid="stBottom"],
[data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"],
.stChatFloatingInputContainer,
[data-testid="stBottom"] [data-testid="stChatInput"],
[data-testid="stChatInput"],
[data-testid="stChatInput"] > div,
[data-testid="stChatInput"] [data-baseweb="textarea"],
[data-testid="stChatInput"] [data-baseweb="base-input"],
[data-testid="stChatInput"] textarea {
    background: var(--input) !important;
    color: var(--text) !important;
    -webkit-text-fill-color: var(--text) !important;
    border-color: var(--border) !important;
    caret-color: var(--text) !important;
}
[data-testid="stBottom"],
[data-testid="stBottomBlockContainer"],
.stChatFloatingInputContainer {
    background: var(--bg) !important;
    border-top: 1px solid var(--border) !important;
}
[data-testid="stChatInput"] textarea::placeholder {
    color: var(--placeholder) !important;
    -webkit-text-fill-color: var(--placeholder) !important;
    opacity: 1 !important;
}
[data-testid="stChatInput"] button {
    background: var(--card-alt) !important;
    border: 1px solid var(--border) !important;
}
[data-testid="stChatInput"] button svg,
[data-testid="stChatInput"] button path {
    fill: var(--text) !important;
    color: var(--text) !important;
    stroke: var(--text) !important;
}
[data-testid="stChatInput"]:focus-within,
[data-testid="stChatInput"] [data-baseweb="textarea"]:focus-within {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px color-mix(in srgb, var(--accent) 28%, transparent) !important;
}

/* Page titles and markdown headings: prevent dark text in dark mode. */
[data-testid="stAppViewContainer"] h1,
[data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3,
[data-testid="stAppViewContainer"] h4,
[data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] h1,
[data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] h2,
[data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] h3 {
    color: var(--text) !important;
}

/* Spinner / waiting indicator while the Agent is responding. */
[data-testid="stSpinner"],
[data-testid="stSpinner"] *,
[data-testid="stStatusWidget"],
[data-testid="stStatusWidget"] *,
.stSpinner, .stSpinner * {
    color: var(--text) !important;
}
[data-testid="stSpinner"] svg,
.stSpinner svg {
    stroke: var(--accent) !important;
}

/* Native alerts, validation messages, and status containers. */
[data-testid="stAlert"],
[data-testid="stNotification"],
[data-testid="stToast"],
[data-testid="stStatus"],
[data-testid="stExpander"] {
    border-color: var(--border) !important;
    background-color: var(--card) !important;
}
[data-testid="stAlert"] p,
[data-testid="stAlert"] li,
[data-testid="stNotification"] *,
[data-testid="stToast"] *,
[data-testid="stStatus"] *,
[data-testid="stExpander"] summary,
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] * {
    color: var(--text) !important;
}
[data-testid="stExpander"] details,
[data-testid="stExpander"] details > summary,
[data-testid="stExpander"] details > div {
    background: var(--card) !important;
}

/* Remaining standard widgets and disabled/read-only controls. */
[data-testid="stMain"] [data-baseweb="input"] input,
[data-testid="stMain"] [data-baseweb="textarea"] textarea,
[data-testid="stMain"] [data-testid="stNumberInput"] input,
[data-testid="stMain"] [data-testid="stDateInput"] input {
    background: var(--input) !important;
    color: var(--text) !important;
    -webkit-text-fill-color: var(--text) !important;
}
[data-testid="stMain"] [data-testid="stRadio"] label,
[data-testid="stMain"] [data-testid="stCheckbox"] label,
[data-testid="stMain"] [data-testid="stToggle"] label {
    color: var(--text) !important;
}
[data-testid="stMain"] [data-testid="stDataFrame"],
[data-testid="stMain"] [data-testid="stTable"] {
    border-color: var(--border) !important;
}

/* Chat content blocks and inline code stay readable in both themes. */
[data-testid="stChatMessage"] pre,
[data-testid="stChatMessage"] pre code {
    background: var(--card-alt) !important;
    color: var(--text) !important;
    border-color: var(--border) !important;
}
[data-testid="stChatMessage"] blockquote {
    border-left-color: var(--accent) !important;
    background: var(--card-alt) !important;
}

/* ---------- Chat composer: Streamlit mounts it outside the main page ---------- */
[data-testid="stBottom"] [data-testid="stChatInput"],
[data-testid="stBottom"] [data-testid="stChatInput"] > div,
[data-testid="stBottom"] [data-testid="stChatInput"] [data-baseweb="textarea"],
[data-testid="stBottom"] [data-testid="stChatInput"] [data-baseweb="base-input"],
[data-testid="stBottom"] [data-testid="stChatInput"] textarea,
.stChatFloatingInputContainer [data-testid="stChatInput"],
.stChatFloatingInputContainer [data-baseweb="textarea"],
.stChatFloatingInputContainer [data-baseweb="base-input"],
.stChatFloatingInputContainer textarea {
    background-color: var(--input) !important;
    color: var(--text) !important;
    -webkit-text-fill-color: var(--text) !important;
    border-color: var(--border) !important;
    caret-color: var(--text) !important;
    opacity: 1 !important;
}
[data-testid="stBottom"] [data-testid="stChatInput"] textarea,
.stChatFloatingInputContainer [data-testid="stChatInput"] textarea {
    font-size: 15px !important;
    line-height: 1.6 !important;
}
[data-testid="stBottom"] [data-testid="stChatInput"] textarea::placeholder,
.stChatFloatingInputContainer [data-testid="stChatInput"] textarea::placeholder {
    color: var(--placeholder) !important;
    -webkit-text-fill-color: var(--placeholder) !important;
    opacity: 1 !important;
}
[data-testid="stBottom"] [data-testid="stChatInput"] button,
.stChatFloatingInputContainer [data-testid="stChatInput"] button {
    background-color: var(--card-alt) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
}
[data-testid="stBottom"] [data-testid="stChatInput"] button svg,
.stChatFloatingInputContainer [data-testid="stChatInput"] button svg {
    color: var(--text) !important;
    fill: var(--text) !important;
    stroke: var(--text) !important;
}

/* ---------- Per-message language direction ---------- */
/* The keyed Streamlit container wraps each chat message. */
div[class*="st-key-chat_message_"][class*="_rtl"] [data-testid="stMarkdownContainer"] {
    direction: rtl !important;
    text-align: right !important;
    unicode-bidi: plaintext;
}
div[class*="st-key-chat_message_"][class*="_rtl"] [data-testid="stMarkdownContainer"] p,
div[class*="st-key-chat_message_"][class*="_rtl"] [data-testid="stMarkdownContainer"] li,
div[class*="st-key-chat_message_"][class*="_rtl"] [data-testid="stMarkdownContainer"] h1,
div[class*="st-key-chat_message_"][class*="_rtl"] [data-testid="stMarkdownContainer"] h2,
div[class*="st-key-chat_message_"][class*="_rtl"] [data-testid="stMarkdownContainer"] h3,
div[class*="st-key-chat_message_"][class*="_rtl"] [data-testid="stMarkdownContainer"] h4,
div[class*="st-key-chat_message_"][class*="_rtl"] [data-testid="stMarkdownContainer"] blockquote,
div[class*="st-key-chat_message_"][class*="_rtl"] [data-testid="stMarkdownContainer"] table {
    direction: rtl !important;
    text-align: right !important;
}
div[class*="st-key-chat_message_"][class*="_ltr"] [data-testid="stMarkdownContainer"] {
    direction: ltr !important;
    text-align: left !important;
}
div[class*="st-key-chat_message_"] [data-testid="stMarkdownContainer"] pre,
div[class*="st-key-chat_message_"] [data-testid="stMarkdownContainer"] pre code,
div[class*="st-key-chat_message_"] [data-testid="stMarkdownContainer"] code {
    direction: ltr !important;
    text-align: left !important;
    unicode-bidi: isolate;
}
div[class*="st-key-chat_message_"] [data-testid="stMarkdownContainer"] a {
    unicode-bidi: isolate;
}

/* Improve contrast for status/spinner text in both themes. */
[data-testid="stSpinner"] *,
[data-testid="stStatusWidget"] *,
.stSpinner * {
    color: var(--text) !important;
}
[data-testid="stSpinner"] [data-testid="stMarkdownContainer"],
[data-testid="stStatusWidget"] [data-testid="stMarkdownContainer"] {
    color: var(--text) !important;
}

"""

st.markdown(f"<style>{CSS_VARS}{CSS_STATIC}</style>", unsafe_allow_html=True)

# =====================================================
# 7. UI HELPERS
# =====================================================

def callout(kind: str, text: str):
    prefix = {"info": "ℹ️", "ok": "✅", "warn": "⚠️"}[kind]
    st.markdown(
        f'<div class="callout" style="background:{C[kind + "_bg"]};'
        f'color:{C[kind + "_fg"]};border-color:{C[kind + "_bd"]};">'
        f"{prefix}&nbsp; {html.escape(text)}</div>",
        unsafe_allow_html=True,
    )


def badge(priority: str) -> str:
    color = priority_colors.get(priority, "#64748B")
    return (
        f'<span class="badge" style="color:{color};'
        f'background:{color}22;border-color:{color}55;">'
        f"{html.escape(str(priority))}</span>"
    )


def render_table(df: pd.DataFrame, truncate: int = 90):
    """Theme-aware HTML table."""
    head = "".join(f"<th>{html.escape(str(c))}</th>" for c in df.columns)
    rows = []

    priority_columns = {
        "Priority",
        "User Priority",
        "AI Predicted Priority",
        "Final Priority",
    }

    for _, row in df.iterrows():
        cells = []

        for col in df.columns:
            val = row[col]

            if col in priority_columns:
                cells.append(f"<td>{badge(val)}</td>")
                continue

            text = "" if pd.isna(val) else str(val)

            if len(text) > truncate:
                text = text[:truncate].rstrip() + "…"

            cells.append(f"<td>{html.escape(text)}</td>")

        rows.append("<tr>" + "".join(cells) + "</tr>")

    st.markdown(
        f'<div class="table-wrap"><table class="dt"><thead><tr>{head}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>',
        unsafe_allow_html=True,
    )


def style_fig(fig, bottom=30):
    fig.update_layout(
        template=C["plotly"],
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Arial, sans-serif", size=13, color=C["text"]),
        margin=dict(l=10, r=10, t=10, b=bottom),
        showlegend=False,
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=C["border"],
        tickfont=dict(color=C["muted"]),
        title_font=dict(color=C["muted"]),
    )
    fig.update_yaxes(
        gridcolor=C["grid"],
        zerolinecolor=C["grid"],
        tickfont=dict(color=C["muted"]),
        title_font=dict(color=C["muted"]),
    )
    return fig


def get_text_direction(value: str) -> str:
    """Return RTL when a message contains Persian/Arabic-script characters."""
    rtl_ranges = (
        (0x0600, 0x06FF),
        (0x0750, 0x077F),
        (0x08A0, 0x08FF),
        (0xFB50, 0xFDFF),
        (0xFE70, 0xFEFF),
    )
    for character in str(value):
        codepoint = ord(character)
        if any(start <= codepoint <= end for start, end in rtl_ranges):
            return "rtl"
    return "ltr"


def remove_english_only_lines(answer: str, question: str) -> str:
    """
    When the user asks in Persian, hide standalone English lines in the
    assistant response while preserving mixed Persian/English text and code.
    This is a display-only filter; it does not change the backend response.
    """
    if get_text_direction(question) != "rtl":
        return answer

    filtered_lines = []
    inside_code_block = False

    for line in str(answer).splitlines():
        stripped = line.strip()

        # Keep code blocks unchanged.
        if stripped.startswith("```"):
            inside_code_block = not inside_code_block
            filtered_lines.append(line)
            continue

        if inside_code_block or not stripped:
            filtered_lines.append(line)
            continue

        # Keep Persian or mixed Persian/English lines.
        # Hide standalone English translations for Persian questions.
        if get_text_direction(line) == "rtl":
            filtered_lines.append(line)

    # Join using real newline characters and collapse excessive blank lines.
    cleaned = "\n".join(filtered_lines).strip()
    while "\n\n\n" in cleaned:
        cleaned = cleaned.replace("\n\n\n", "\n\n")

    return cleaned or str(answer)

def render_chat_message(message: dict, index: int) -> None:
    """Render a chat message with language-aware direction and native Markdown."""
    content = str(message.get("content", ""))

    # Only filter assistant replies. Keep the user's original message untouched.
    if message.get("role") == "assistant":
        question = str(message.get("question", ""))
        content = remove_english_only_lines(content, question)

    direction = get_text_direction(content)
    # A keyed container lets CSS set direction without converting Markdown to HTML.
    with st.container(key=f"chat_message_{index}_{direction}"):
        with st.chat_message(message.get("role", "assistant")):
            st.markdown(content)


# =====================================================
# 8. HISTORY FUNCTIONS
# =====================================================

HISTORY_COLUMNS = [
    "ID",
    "Date",
    "Subject",
    "Description",
    "Category",
    "User Priority",
    "AI Predicted Priority",
    "Final Priority",
    "Status",
    "Suggested Action",
]


def load_history():
    """Load tickets visible to the signed-in user from the FastAPI backend."""
    # Regular users see their own tickets; admins can see every ticket.
    endpoint = "/admin/tickets" if st.session_state.get("user_role") == "admin" else "/tickets"

    try:
        tickets = api_request("GET", endpoint) or []
    except RuntimeError as error:
        st.error(str(error))
        return pd.DataFrame(columns=HISTORY_COLUMNS)

    records = []

    for ticket in tickets:
        created_at = ticket.get("created_at")

        if created_at:
            try:
                date_value = pd.to_datetime(created_at).strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            except (TypeError, ValueError):
                date_value = str(created_at)
        else:
            date_value = "—"

        category = ticket.get("category") or "Other"

        records.append(
            {
                "ID": ticket.get("id", ""),
                "Date": date_value,
                "Subject": ticket.get("subject", ""),
                "Description": ticket.get("description", ""),
                "Category": category,
                "User Priority": ticket.get("user_priority", ""),
                "AI Predicted Priority": ticket.get(
                    "ai_predicted_priority", ""
                ),
                "Final Priority": ticket.get("priority", ""),
                "Status": ticket.get("status", "Open"),
                "Suggested Action": suggested_actions.get(
                    category,
                    "Assign this ticket for manual review.",
                ),
            }
        )

    return pd.DataFrame(records, columns=HISTORY_COLUMNS)



# =====================================================
# 9. AUTHENTICATION: LOGIN / REGISTER
# =====================================================

if not st.session_state.get("access_token"):
    st.title("Welcome to Smart Ticket Intelligence")
    st.write("Log in to your account or create a new account to continue.")

    login_tab, register_tab = st.tabs(["Login", "Register"])

    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email", key="login_email")
            password = st.text_input(
                "Password",
                type="password",
                key="login_password",
            )
            login_submitted = st.form_submit_button(
                "Login",
                type="primary",
                use_container_width=True,
            )

        if login_submitted:
            if not email.strip() or not password:
                st.error("Please enter both email and password.")
            else:
                try:
                    result = api_request(
                        "POST",
                        "/auth/login",
                        json={
                            "email": email.strip(),
                            "password": password,
                        },
                    )

                    access_token = result.get("access_token") if result else None
                    if not access_token:
                        st.error("Login failed: the API did not return an access token.")
                    else:
                        st.session_state["access_token"] = access_token
                        st.session_state["user_email"] = email.strip()
                        st.session_state.pop("user_role", None)
                        st.session_state.pop("last_created_ticket", None)
                        st.session_state.pop("ticket_to_manage", None)
                        st.session_state.pop("ticket_to_manage_id", None)
                        st.session_state.pop("agent_chat_messages", None)
                        st.rerun()

                except RuntimeError as error:
                    st.error(f"Login failed: {error}")

    with register_tab:
        with st.form("register_form"):
            new_email = st.text_input(
                "Email",
                key="register_email",
            )
            new_password = st.text_input(
                "Password",
                type="password",
                key="register_password",
            )
            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                key="confirm_password",
            )
            register_submitted = st.form_submit_button(
                "Create Account",
                use_container_width=True,
            )

        if register_submitted:
            if not new_email.strip() or not new_password:
                st.error("Please enter an email and password.")
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            else:
                try:
                    api_request(
                        "POST",
                        "/auth/register",
                        json={
                            "email": new_email.strip(),
                            "password": new_password,
                        },
                    )
                    st.success(
                        "Account created successfully. You can now log in."
                    )
                except RuntimeError as error:
                    st.error(f"Registration failed: {error}")

    st.stop()


# =====================================================
# 9A. LOAD AUTHENTICATED USER PROFILE
# =====================================================

# Resolve the role from the backend instead of trusting a value supplied by the UI.
# This also supports sessions that were already logged in before this update.
if "user_role" not in st.session_state:
    try:
        current_user = api_request("GET", "/auth/me")
        st.session_state["user_role"] = current_user.get("role", "user")
        st.session_state["user_email"] = current_user.get(
            "email", st.session_state.get("user_email", "User")
        )
    except RuntimeError as error:
        # An expired/invalid token should return the user to the login screen.
        for key in ("access_token", "user_email", "user_role"):
            st.session_state.pop(key, None)
        st.error(f"Your session is no longer valid. Please log in again. Details: {error}")
        st.rerun()

is_admin = st.session_state.get("user_role") == "admin"


# =====================================================
# 9. SIDEBAR NAVIGATION
# =====================================================

st.sidebar.markdown(
    """
    <div style="padding: 15px 0 20px 0;">
        <div style="font-size: 27px;">🎫</div>
        <div style="font-size: 21px; font-weight: 700;">Ticket Intelligence</div>
        <div style="font-size: 13px; opacity:.7;">IT Service Desk Platform</div>
    </div>
    """,
    unsafe_allow_html=True,
)

page = st.sidebar.radio(
    "MAIN MENU",
    ["Dashboard", "New Ticket", "Ticket History", "AI Assistant", "Model Performance"],
)

st.sidebar.caption(f"Signed in as: {st.session_state.get('user_email', 'User')}")
st.sidebar.caption(f"Role: {'Admin' if is_admin else 'User'}")

if st.sidebar.button("Logout", use_container_width=True):
    for key in (
        "access_token",
        "user_email",
        "user_role",
        "last_created_ticket",
        "ticket_to_manage",
        "ticket_to_manage_id",
        "agent_chat_messages",
        "ticket_success_message",
        "ticket_error_message",
        "clear_ticket_form",
    ):
        st.session_state.pop(key, None)
    st.rerun()

st.sidebar.divider()
st.sidebar.caption("Smart Ticket Intelligence | Version 1.0")
st.sidebar.caption(f"API: {API_BASE_URL}")


def page_header(title: str, description: str):
    st.title(title)
    st.markdown(
        f'<div class="page-description">{html.escape(description)}</div>',
        unsafe_allow_html=True,
    )


# =====================================================
# 10. DASHBOARD
# =====================================================

if page == "Dashboard":

    page_header(
        "Dashboard Overview",
        "Monitor ticket activity, categories and priority levels.",
    )

    history = load_history()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Training Tickets", f"{len(train_df):,}")
    col2.metric("Categories", train_df["category"].nunique())
    col3.metric(
        "Critical Training Tickets",
        f"{(train_df['priority'] == 'Critical').sum():,}",
    )
    col4.metric("Saved Tickets", len(history))

    # Prefer real tickets stored in PostgreSQL.
    if not history.empty:
        category_source = history["Category"]
        priority_source = history["Final Priority"]
        chart_label = "Saved Tickets"
    else:
        category_source = train_df["category"]
        priority_source = train_df["priority"]
        chart_label = "Training Dataset"

    st.write("")

    left, right = st.columns(2)

    with left:
        st.markdown(
            f'<div class="section-title">{chart_label} by Category</div>',
            unsafe_allow_html=True,
        )

        category_counts = (
            category_source
            .value_counts()
            .rename_axis("Category")
            .reset_index(name="Tickets")
        )

        fig_cat = px.bar(
            category_counts,
            x="Category",
            y="Tickets",
            color="Category",
            text="Tickets",
            color_discrete_sequence=[
                "#3B82F6", "#0EA5E9", "#6366F1", "#14B8A6",
                "#8B5CF6", "#F59E0B", "#EC4899", "#64748B",
            ],
        )

        style_fig(fig_cat, bottom=60)
        fig_cat.update_traces(
            textposition="outside",
            textfont=dict(color=C["text"], size=12),
            marker_line_width=0,
        )
        fig_cat.update_xaxes(tickangle=-30, title="")
        fig_cat.update_yaxes(title="Number of Tickets")

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.plotly_chart(fig_cat, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown(
            f'<div class="section-title">{chart_label} by Priority</div>',
            unsafe_allow_html=True,
        )

        priority_counts = (
            priority_source
            .value_counts()
            .rename_axis("Priority")
            .reset_index(name="Tickets")
        )

        fig_pri = px.pie(
            priority_counts,
            names="Priority",
            values="Tickets",
            hole=0.62,
            color="Priority",
            color_discrete_map=priority_colors,
            category_orders={"Priority": priority_order},
        )

        style_fig(fig_pri, bottom=10)
        fig_pri.update_layout(
            showlegend=True,
            legend=dict(font=dict(color=C["text"]), orientation="h", y=-0.05),
        )
        fig_pri.update_traces(
            textinfo="percent",
            textfont=dict(color="#FFFFFF", size=13),
            marker=dict(line=dict(color=C["card"], width=3)),
            sort=False,
        )

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.plotly_chart(fig_pri, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.write("")
    st.markdown(
        '<div class="section-title">Recent Tickets</div>',
        unsafe_allow_html=True,
    )

    if not history.empty:
        render_table(history.head(5))
    else:
        callout("info", "No saved tickets yet. Create a new ticket to get started.")



# =====================================================
# 11. NEW TICKET
# =====================================================

elif page == "New Ticket":

    page_header(
        "New Ticket",
        "Submit a support request. The backend will save it and run the ML models automatically.",
    )

    # Reset fields only after successful submission
    if st.session_state.pop("clear_ticket_form", False):
        st.session_state["subject_input"] = ""
        st.session_state["description_input"] = ""
        st.session_state["priority_input"] = "Medium"

    # Display messages above the form
    success_message = st.session_state.pop("ticket_success_message", None)
    error_message = st.session_state.pop("ticket_error_message", None)

    if success_message:
        st.success(success_message)

    if error_message:
        st.error(error_message)

    # -------------------------------------------------
    # Ticket form
    # -------------------------------------------------

    with st.form("ticket_form", clear_on_submit=False):

        st.subheader("Ticket Information")

        subject = st.text_input(
            "Subject",
            placeholder="Example: Unable to connect to office Wi-Fi",
            key="subject_input",
        )

        description = st.text_area(
            "Description",
            placeholder="Describe the issue in detail...",
            height=170,
            help="Maximum allowed length: 5,000 characters.",
            key="description_input",
        )

        user_priority = st.selectbox(
            "Your Estimated Priority",
            ["Low", "Medium", "High", "Critical"],
            index=1,
            key="priority_input",
            help="Select the priority you believe this ticket should have.",
        )

        submitted = st.form_submit_button(
            "Create and Analyze Ticket",
            type="primary",
            use_container_width=True,
        )

    # -------------------------------------------------
    # Validation and submission
    # -------------------------------------------------

    if submitted:

        clean_subject = subject.strip()
        clean_description = description.strip()

        validation_error = None

        if len(clean_subject) < 3:
            validation_error = "Subject must contain at least 3 characters."

        elif len(clean_description) < 5:
            validation_error = "Description must contain at least 5 characters."

        elif len(clean_description) > 5000:
            validation_error = (
                "Description is too long. Maximum allowed length is 5,000 characters."
            )

        if validation_error:

            st.session_state["ticket_error_message"] = validation_error
            st.rerun()

        else:

            try:
                created_ticket = api_request(
                    "POST",
                    "/tickets",
                    json={
                        "subject": clean_subject,
                        "description": clean_description,
                        "user_priority": user_priority,
                    },
                )

                st.session_state["last_created_ticket"] = created_ticket

                st.session_state["ticket_success_message"] = (
                    f"Ticket #{created_ticket['id']} was created successfully."
                )

                st.session_state["clear_ticket_form"] = True

                st.rerun()

            except RuntimeError as error:

                # Show only the error, never echo the submitted description
                st.session_state["ticket_error_message"] = str(error)
                st.rerun()

    # -------------------------------------------------
    # Display latest ticket and AI results
    # -------------------------------------------------

    created_ticket = st.session_state.get("last_created_ticket")

    if created_ticket:

        predicted_category = created_ticket.get("category") or "Other"

        user_selected_priority = created_ticket.get(
            "user_priority", "Unknown"
        )

        ai_predicted_priority = created_ticket.get(
            "ai_predicted_priority", "Unknown"
        )

        final_priority = created_ticket.get(
            "priority", "Unknown"
        )

        action = suggested_actions.get(
            predicted_category,
            "Assign this ticket for manual review.",
        )

        st.write("")
        st.subheader("Ticket and AI Results")

        c1, c2 = st.columns(2)

        c1.markdown(
            f'<div class="result-card">'
            f'<div class="result-label">Ticket ID</div>'
            f'<div class="result-value">#{html.escape(str(created_ticket.get("id", "")))}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        c2.markdown(
            f'<div class="result-card">'
            f'<div class="result-label">Status</div>'
            f'<div class="result-value">{html.escape(str(created_ticket.get("status", "Open")))}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        st.write("")
        st.markdown(
            '<div class="section-title">AI Classification</div>',
            unsafe_allow_html=True,
        )

        c1, c2 = st.columns(2)

        c1.markdown(
            f'<div class="result-card">'
            f'<div class="result-label">Predicted Category</div>'
            f'<div class="result-value">{html.escape(str(predicted_category))}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        c2.markdown(
            f'<div class="result-card">'
            f'<div class="result-label">User Selected Priority</div>'
            f'<div class="result-value">{badge(user_selected_priority)}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        st.write("")

        c1, c2 = st.columns(2)

        c1.markdown(
            f'<div class="result-card">'
            f'<div class="result-label">AI Predicted Priority</div>'
            f'<div class="result-value">{badge(ai_predicted_priority)}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        c2.markdown(
            f'<div class="result-card">'
            f'<div class="result-label">Final System Priority</div>'
            f'<div class="result-value">{badge(final_priority)}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        st.write("")
        st.markdown(
            '<div class="section-title">Recommended Action</div>',
            unsafe_allow_html=True,
        )

        callout("info", action)

        st.caption(
            "AI predictions are estimates and should be reviewed "
            "by an IT support professional."
        )


# =====================================================
# 12. TICKET HISTORY
# =====================================================

elif page == "Ticket History":

    page_header(
        "Ticket History",
        "Review and filter tickets saved in the database.",
    )

    history = load_history()

    if not history.empty:
        st.metric("Total Analyzed Tickets", len(history))
        st.write("")

        col1, col2 = st.columns(2)

        with col1:
            selected_priority = st.selectbox(
                "Filter by Final Priority",
                ["All"] + sorted(
                    history["Final Priority"].dropna().unique().tolist()
                ),
            )

        with col2:
            selected_category = st.selectbox(
                "Filter by Category",
                ["All"] + sorted(
                    history["Category"].dropna().unique().tolist()
                ),
            )

        filtered = history.copy()

        if selected_priority != "All":
            filtered = filtered[
                filtered["Final Priority"] == selected_priority
            ]

        if selected_category != "All":
            filtered = filtered[
                filtered["Category"] == selected_category
            ]

        st.write("")

        st.download_button(
            "⬇️ Download Full History (CSV)",
            data=history.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"ticket_history_{datetime.now():%Y-%m-%d_%H-%M}.csv",
            mime="text/csv",
        )

        st.write("")
        render_table(filtered)

        st.caption(f"Showing {len(filtered)} of {len(history)} records.")

        if is_admin:
            callout(
                "info",
                "You are viewing all users' tickets. Admin status-management actions "
                "will be enabled after the admin update endpoint is added to the backend.",
            )
        else:
            # -------------------------------------------------
            # Ticket status management
            # -------------------------------------------------

            st.write("")
            st.divider()
            st.subheader("Manage Ticket Status")
            st.caption(
                "Enter a ticket ID to find it and update its status. "
                "The change will be saved in the database."
            )

            id_col, find_col = st.columns([3, 1])

            with id_col:
                ticket_id_to_find = st.number_input(
                    "Ticket ID",
                    min_value=1,
                    step=1,
                    value=1,
                    help="Enter the ID of the ticket you want to update.",
                    key="manage_ticket_id_input",
                )

            with find_col:
                st.write("")
                st.write("")
                find_ticket = st.button(
                    "Find Ticket",
                    type="primary",
                    use_container_width=True,
                )

            if find_ticket:
                try:
                    ticket_data = api_request(
                        "GET",
                        f"/tickets/{int(ticket_id_to_find)}",
                    )
                    st.session_state["ticket_to_manage"] = ticket_data
                    st.session_state["ticket_to_manage_id"] = int(ticket_id_to_find)

                except RuntimeError as error:
                    st.session_state.pop("ticket_to_manage", None)
                    st.session_state.pop("ticket_to_manage_id", None)
                    error_message = str(error)

                    if "404" in error_message:
                        st.error(f"Ticket #{int(ticket_id_to_find)} not found.")
                    else:
                        st.error(error_message)

            selected_ticket = st.session_state.get("ticket_to_manage")
            selected_ticket_id = st.session_state.get("ticket_to_manage_id")

            # Only show the editor for the ID that was most recently searched.
            if (
                selected_ticket
                and selected_ticket_id == int(ticket_id_to_find)
            ):
                current_status = selected_ticket.get("status", "Open")
                status_options = [
                    "Open",
                    "In Progress",
                    "Resolved",
                    "Closed",
                ]

                st.success(
                    f"Ticket #{selected_ticket_id} found: "
                    f"{selected_ticket.get('subject', 'Untitled ticket')}"
                )
                st.write(f"Current status: **{current_status}**")

                current_status_index = (
                    status_options.index(current_status)
                    if current_status in status_options
                    else 0
                )

                with st.form("update_ticket_status_form"):
                    new_status = st.selectbox(
                        "New Status",
                        options=status_options,
                        index=current_status_index,
                        key=f"new_status_{selected_ticket_id}_{current_status}",
                    )

                    update_submitted = st.form_submit_button(
                        "Update Status",
                        type="primary",
                        use_container_width=True,
                    )

                if update_submitted:
                    if new_status == current_status:
                        st.info("The selected ticket already has this status.")
                    else:
                        try:
                            api_request(
                                "PATCH",
                                f"/tickets/{int(selected_ticket_id)}/status",
                                json={"status": new_status},
                            )
                            st.success(
                                f"Ticket #{int(selected_ticket_id)} status "
                                f"was updated to {new_status}."
                            )
                            st.session_state.pop("ticket_to_manage", None)
                            st.session_state.pop("ticket_to_manage_id", None)
                            st.rerun()

                        except RuntimeError as error:
                            st.error(str(error))


    else:
        callout("info", "No history available. Analyze a new ticket first.")


# =====================================================
# 13. AI ASSISTANT
# =====================================================

elif page == "AI Assistant":

    page_header(
        "AI Assistant",
        "Ask questions about your tickets or get IT troubleshooting guidance.",
    )

    st.markdown(
        """
        <div class="chat-intro">
            <div class="chat-intro-title">Your intelligent IT support assistant</div>
            <div class="chat-intro-copy">
                I can look up tickets available to your account and search the IT
                knowledge base for troubleshooting guidance. Ticket information
                follows your account permissions.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "agent_chat_messages" not in st.session_state:
        st.session_state["agent_chat_messages"] = []

    chat_col, clear_col = st.columns([5, 1])
    with clear_col:
        if st.button("Clear chat", use_container_width=True):
            st.session_state["agent_chat_messages"] = []
            st.rerun()

    # Render each message using its own detected text direction.
    for message_index, message in enumerate(st.session_state["agent_chat_messages"]):
        render_chat_message(message, message_index)

    prompt = st.chat_input(
        "Ask about your tickets or an IT issue...",
        max_chars=2000,
    )

    if prompt and prompt.strip():

        clean_question = prompt.strip()

        st.session_state["agent_chat_messages"].append(
            {
                "role": "user",
                "content": clean_question,
            }
        )

        try:
            with st.spinner("AI Assistant is thinking..."):
                result = api_request(
                    "POST",
                    "/ai/chat",
                    json={"question": clean_question},
                    timeout=90,
                )

            answer = result.get("response", "The assistant returned an empty response.")

        except RuntimeError as error:
            answer = (
                "I couldn't complete that request. "
                f"Please check the API connection and try again.\n\n"
                f"Details: {error}"
            )

        st.session_state["agent_chat_messages"].append(
            {
                "role": "assistant",
                "content": answer,
                "question": clean_question,
            }
        )

        st.rerun()


# =====================================================
# 14. MODEL PERFORMANCE
# =====================================================

elif page == "Model Performance":

    page_header(
        "Model Performance",
        "Validation results of the machine learning models.",
    )

    st.subheader("Category Classification")

    c1, c2, c3 = st.columns(3)
    c1.metric("Algorithm", "Linear SVM")
    c2.metric("Accuracy", "93%")
    c3.metric("Macro F1", "92%")

    st.write("")
    st.subheader("Priority Prediction")

    c1, c2, c3 = st.columns(3)
    c1.metric("Algorithm", "Linear SVM")
    c2.metric("Accuracy", "68.45%")
    c3.metric("Macro F1", "68.51%")

    st.write("")
    st.subheader("Evaluation Summary")

    performance = pd.DataFrame(
        {
            "Task": ["Category Classification", "Priority Prediction"],
            "Algorithm": ["Linear SVM", "Linear SVM"],
            "Accuracy": [f"{0.93:.2%}", f"{0.684492:.2%}"],
            "Macro F1": [f"{0.92:.2%}", f"{0.685063:.2%}"],
        }
    )

    render_table(performance)

    st.write("")
    callout(
        "info",
        "Metrics are based on the validation dataset. "
        "Final test-set evaluation has not yet been reported.",
    )

