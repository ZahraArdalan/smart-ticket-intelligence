import html
from datetime import datetime
from pathlib import Path

import joblib
import pandas as pd
import plotly.express as px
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
# 2. PROJECT PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"

HISTORY_FILE = DATA_DIR / "prediction_history.csv"
TRAIN_FILE = DATA_DIR / "train-00000-of-00001.parquet"

# =====================================================
# 3. LOAD MODELS AND DATA
# =====================================================


@st.cache_resource
def load_models():
    category = joblib.load(MODEL_DIR / "ticket_category_model.joblib")
    priority = joblib.load(MODEL_DIR / "ticket_priority_model.joblib")
    return category, priority


@st.cache_data
def load_dataset():
    return pd.read_parquet(TRAIN_FILE)


category_model, priority_model = load_models()
train_df = load_dataset()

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

/* ---------- Hide sidebar collapse/expand arrow (sidebar always visible) ---------- */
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

/* ---------- Typography (main area only) ---------- */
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
[data-testid="stMetricLabel"] *  { color: var(--muted) !important; font-weight: 500; }
[data-testid="stMetricValue"] *  { color: var(--text) !important; font-weight: 700 !important; }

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

/* ---------- Selectbox + dropdown popup (rendered outside stMain) ---------- */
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
    """Theme-aware HTML table (st.dataframe ignores custom CSS themes)."""
    head = "".join(f"<th>{html.escape(str(c))}</th>" for c in df.columns)
    rows = []
    for _, row in df.iterrows():
        cells = []
        for col in df.columns:
            val = row[col]
            if col == "Priority":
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


# =====================================================
# 8. HISTORY FUNCTIONS
# =====================================================

HISTORY_COLUMNS = [
    "Date",
    "Subject",
    "Description",
    "Category",
    "Priority",
    "Suggested Action",
]


def load_history():
    """
    Return ticket history for the current Streamlit session only.
    Each visitor gets a separate history.
    """
    if "prediction_history" not in st.session_state:
        st.session_state["prediction_history"] = pd.DataFrame(
            columns=HISTORY_COLUMNS
        )

    return st.session_state["prediction_history"].copy()


def save_prediction(subject, description, category, priority, action):
    new_record = pd.DataFrame(
        [
            {
                "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Subject": subject,
                "Description": description,
                "Category": category,
                "Priority": priority,
                "Suggested Action": action,
            }
        ]
    )

    history = load_history()
    st.session_state["prediction_history"] = pd.concat(
        [history, new_record],
        ignore_index=True,
    )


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
    ["Dashboard", "New Ticket", "Ticket History", "Model Performance"],
)

st.sidebar.divider()
st.sidebar.caption("Smart Ticket Intelligence | ML Project | Version 1.0")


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
        "Monitor IT support tickets, categories and priority levels.",
    )

    history = load_history()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Training Tickets", f"{len(train_df):,}")
    col2.metric("Categories", train_df["category"].nunique())
    col3.metric(
        "Critical Tickets", f"{(train_df['priority'] == 'Critical').sum():,}"
    )
    col4.metric("Analyzed Tickets", len(history))

    st.write("")

    left, right = st.columns(2)

    with left:
        st.markdown(
            '<div class="section-title">Tickets by Category</div>',
            unsafe_allow_html=True,
        )
        category_counts = (
            train_df["category"]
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
            '<div class="section-title">Tickets by Priority</div>',
            unsafe_allow_html=True,
        )
        priority_counts = (
            train_df["priority"]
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
        '<div class="section-title">Recent Predictions</div>',
        unsafe_allow_html=True,
    )

    if not history.empty:
        render_table(history.tail(5).iloc[::-1])
    else:
        callout("info", "No predictions yet. Start by analyzing a new ticket.")

# =====================================================
# 11. NEW TICKET
# =====================================================

elif page == "New Ticket":

    page_header(
        "New Ticket Analysis",
        "Submit a support request and let the ML models analyze it.",
    )

    with st.form("ticket_form"):
        st.subheader("Ticket Information")

        subject = st.text_input(
            "Subject",
            placeholder="Example: Unable to connect to office Wi-Fi",
        )
        description = st.text_area(
            "Description",
            placeholder="Describe the issue in detail...",
            height=170,
        )
        submitted = st.form_submit_button(
            "Analyze Ticket", type="primary", use_container_width=True
        )

    if submitted:
        if subject.strip() and description.strip():
            ticket_text = subject.strip() + " " + description.strip()

            predicted_category = category_model.predict([ticket_text])[0]
            predicted_priority = priority_model.predict([ticket_text])[0]
            action = suggested_actions.get(
                predicted_category, "Assign this ticket for manual review."
            )

            save_prediction(
                subject, description, predicted_category, predicted_priority, action
            )

            st.write("")
            callout("ok", "Ticket analysis completed successfully.")

            st.subheader("Prediction Results")
            c1, c2 = st.columns(2)
            c1.markdown(
                f'<div class="result-card"><div class="result-label">Predicted Category</div>'
                f'<div class="result-value">{html.escape(str(predicted_category))}</div></div>',
                unsafe_allow_html=True,
            )
            c2.markdown(
                f'<div class="result-card"><div class="result-label">Predicted Priority</div>'
                f'<div class="result-value">{badge(predicted_priority)}</div></div>',
                unsafe_allow_html=True,
            )

            st.write("")
            st.markdown(
                '<div class="section-title">Recommended Action</div>',
                unsafe_allow_html=True,
            )
            callout("info", action)

            st.caption(
                "Predictions are estimates and should be reviewed "
                "by an IT support professional."
            )
        else:
            callout("warn", "Please enter both subject and description.")

# =====================================================
# 12. TICKET HISTORY
# =====================================================

elif page == "Ticket History":

    page_header(
        "Ticket History",
        "Review and filter previously analyzed support tickets.",
    )

    history = load_history()

    if not history.empty:
        st.metric("Total Analyzed Tickets", len(history))
        st.write("")

        col1, col2 = st.columns(2)
        with col1:
            selected_priority = st.selectbox(
                "Filter by Priority",
                ["All"] + sorted(history["Priority"].dropna().unique().tolist()),
            )
        with col2:
            selected_category = st.selectbox(
                "Filter by Category",
                ["All"] + sorted(history["Category"].dropna().unique().tolist()),
            )

        filtered = history.copy()
        if selected_priority != "All":
            filtered = filtered[filtered["Priority"] == selected_priority]
        if selected_category != "All":
            filtered = filtered[filtered["Category"] == selected_category]

        st.write("")
        st.download_button(
            "⬇️ Download Full History (CSV)",
            data=history.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"ticket_history_{datetime.now():%Y-%m-%d_%H-%M}.csv",
            mime="text/csv",
        )

        st.write("")
        render_table(filtered.iloc[::-1])
        st.caption(f"Showing {len(filtered)} of {len(history)} records.")
    else:
        callout("info", "No history available. Analyze a new ticket first.")

# =====================================================
# 13. MODEL PERFORMANCE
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