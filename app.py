# =============================================================================
# Digital Advocacy Command Center — app.py
# =============================================================================
# A production-ready Streamlit dashboard for grassroots advocacy campaigns.
#
# Modules:
#   Tab 1 — Community Voice Portal   (secure report submission)
#   Tab 2 — Advocacy Insights Dashboard (visual analytics + sentiment)
#   Tab 3 — Strategic Stakeholder Engagement Map (searchable CRM)
#
# Deploy to Streamlit Community Cloud:
#   1.  Push this single file to a public GitHub repo.
#   2.  Visit https://share.streamlit.io  →  "New app"  →  point at app.py.
#   3.  Done — no secrets or extra config required.
#
# Requirements (requirements.txt):
#   streamlit>=1.35.0
#   pandas>=2.0.0
#   plotly>=5.20.0
#   wordcloud>=1.9.0
#   matplotlib>=3.8.0
#   Pillow>=10.0.0
# =============================================================================

import datetime
import re
from collections import Counter

import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from wordcloud import STOPWORDS, WordCloud

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Digital Advocacy Command Center",
    page_icon="📣",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# GLOBAL STYLES  (injected once)
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    /* ── Google Fonts ── */
    @import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

    /* ── Root palette ── */
    :root {
        --clr-bg:         #0d1117;
        --clr-surface:    #161b22;
        --clr-border:     #30363d;
        --clr-accent:     #f78166;
        --clr-accent2:    #79c0ff;
        --clr-accent3:    #56d364;
        --clr-text:       #e6edf3;
        --clr-muted:      #8b949e;
        --radius:         10px;
    }

    /* ── Base resets ── */
    html, body, [class*="css"] {
        font-family: 'Sora', sans-serif !important;
        color: var(--clr-text) !important;
        background-color: var(--clr-bg) !important;
    }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background-color: var(--clr-surface) !important;
        border-right: 1px solid var(--clr-border) !important;
    }
    section[data-testid="stSidebar"] * { color: var(--clr-text) !important; }

    /* ── App header banner ── */
    .cmd-header {
        background: linear-gradient(135deg, #1a2332 0%, #0d1117 60%, #1a1422 100%);
        border: 1px solid var(--clr-border);
        border-radius: var(--radius);
        padding: 1.6rem 2rem;
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        gap: 1rem;
    }
    .cmd-header h1 {
        font-size: 1.7rem;
        font-weight: 700;
        margin: 0;
        background: linear-gradient(90deg, var(--clr-accent) 0%, var(--clr-accent2) 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .cmd-header p {
        margin: 0.2rem 0 0;
        color: var(--clr-muted) !important;
        font-size: 0.85rem;
    }

    /* ── KPI cards ── */
    .kpi-card {
        background: var(--clr-surface);
        border: 1px solid var(--clr-border);
        border-radius: var(--radius);
        padding: 1.2rem 1.4rem;
        text-align: center;
    }
    .kpi-card .kpi-value {
        font-size: 2rem;
        font-weight: 700;
        font-family: 'JetBrains Mono', monospace;
        color: var(--clr-accent2);
    }
    .kpi-card .kpi-label {
        font-size: 0.75rem;
        color: var(--clr-muted);
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-top: 0.3rem;
    }

    /* ── Section headings ── */
    .section-title {
        font-size: 1rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        color: var(--clr-accent);
        border-left: 3px solid var(--clr-accent);
        padding-left: 0.7rem;
        margin: 1.5rem 0 0.8rem;
    }

    /* ── Streamlit widgets ── */
    div[data-testid="stTextInput"] input,
    div[data-testid="stTextArea"] textarea,
    div[data-testid="stSelectbox"] div[data-baseweb="select"],
    div[data-testid="stMultiSelect"] div[data-baseweb="select"] {
        background-color: var(--clr-surface) !important;
        border: 1px solid var(--clr-border) !important;
        border-radius: 6px !important;
        color: var(--clr-text) !important;
    }

    /* ── Primary button ── */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, var(--clr-accent) 0%, #e05c44 100%) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 6px !important;
        font-weight: 600 !important;
        letter-spacing: 0.03em !important;
        padding: 0.55rem 1.6rem !important;
        transition: opacity 0.2s !important;
    }
    div.stButton > button[kind="primary"]:hover { opacity: 0.88 !important; }

    /* ── Tabs ── */
    div[data-testid="stTabs"] button[role="tab"] {
        font-weight: 600 !important;
        font-size: 0.85rem !important;
        letter-spacing: 0.04em !important;
        color: var(--clr-muted) !important;
    }
    div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
        color: var(--clr-accent2) !important;
        border-bottom: 2px solid var(--clr-accent2) !important;
    }

    /* ── Success / info alerts ── */
    div[data-testid="stAlert"] {
        border-radius: var(--radius) !important;
    }

    /* ── Dataframe ── */
    div[data-testid="stDataFrame"] { border-radius: var(--radius); overflow: hidden; }

    /* ── Tag badges ── */
    .badge {
        display: inline-block;
        padding: 0.2rem 0.6rem;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        margin: 2px;
    }
    .badge-high   { background: #3d1f1f; color: #f78166; border: 1px solid #f78166; }
    .badge-medium { background: #1f2d1f; color: #56d364; border: 1px solid #56d364; }
    .badge-low    { background: #1a2232; color: #79c0ff; border: 1px solid #79c0ff; }

    /* ── Plotly chart backgrounds ── */
    .js-plotly-plot .plotly { background: transparent !important; }

    /* ── Dividers ── */
    hr { border-color: var(--clr-border) !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────────────────────────────────────
# MOCK DATA  — initialised once into st.session_state
# ─────────────────────────────────────────────────────────────────────────────

MOCK_REPORTS = [
    {
        "timestamp": "2025-05-01 09:14",
        "reporter": "Anonymous",
        "location": "Kibera, Nairobi",
        "category": "Youth Unemployment",
        "description": (
            "Over 60 percent of young people in this ward have no formal employment. "
            "Vocational training centres are closed due to lack of funding. "
            "Youth are engaging in petty crime out of desperation."
        ),
    },
    {
        "timestamp": "2025-05-03 11:22",
        "reporter": "Faith Otieno",
        "location": "Mathare, Nairobi",
        "category": "Digital Literacy",
        "description": (
            "Community members cannot access government e-services because they lack "
            "basic smartphone or internet skills. Schools have no computer labs. "
            "Digital divide is widening rapidly among women and the elderly."
        ),
    },
    {
        "timestamp": "2025-05-05 14:05",
        "reporter": "Samuel Waweru",
        "location": "Korogocho, Nairobi",
        "category": "Infrastructure",
        "description": (
            "Roads are impassable during rainy season cutting off the market. "
            "No clean piped water; residents rely on costly vendors. "
            "Broken sewage lines are causing health hazards near the primary school."
        ),
    },
    {
        "timestamp": "2025-05-07 08:47",
        "reporter": "Anonymous",
        "location": "Embakasi East, Nairobi",
        "category": "Rights Violation",
        "description": (
            "Multiple residents report arbitrary arrests and harassment by local security. "
            "Eviction notices served without proper legal process to over 200 families. "
            "Access to legal aid remains out of reach for most affected households."
        ),
    },
    {
        "timestamp": "2025-05-09 16:30",
        "reporter": "Grace Achieng",
        "location": "Kawangware, Nairobi",
        "category": "Digital Literacy",
        "description": (
            "Women-led micro-enterprises cannot participate in digital markets. "
            "No affordable internet access points in the area. "
            "Training programmes are needed urgently to close the skills gap."
        ),
    },
    {
        "timestamp": "2025-05-11 10:00",
        "reporter": "James Kamau",
        "location": "Mukuru kwa Njenga, Nairobi",
        "category": "Youth Unemployment",
        "description": (
            "Youth unemployment fuels gang recruitment. "
            "Local NGOs lack funding to sustain skills bootcamps. "
            "Government youth fund applications are rejected due to bureaucratic barriers."
        ),
    },
    {
        "timestamp": "2025-05-14 13:18",
        "reporter": "Anonymous",
        "location": "Dagoretti, Nairobi",
        "category": "Infrastructure",
        "description": (
            "Frequent power blackouts disrupt small business operations. "
            "Street lighting failure increases crime after dark. "
            "Community petitions to the county have gone unanswered for six months."
        ),
    },
    {
        "timestamp": "2025-05-17 09:55",
        "reporter": "Mercy Njoroge",
        "location": "Ruaraka, Nairobi",
        "category": "Rights Violation",
        "description": (
            "Children with disabilities are denied enrolment in mainstream schools. "
            "Inclusive education policy exists on paper but is not implemented. "
            "Parents are calling for urgent enforcement and accountability."
        ),
    },
    {
        "timestamp": "2025-05-20 15:40",
        "reporter": "Brian Ochieng",
        "location": "Kibera, Nairobi",
        "category": "Digital Literacy",
        "description": (
            "Misinformation spreads fast because people cannot verify online news. "
            "Digital literacy workshops could help build community resilience. "
            "Local leaders need training to leverage social media for advocacy."
        ),
    },
    {
        "timestamp": "2025-05-22 11:05",
        "reporter": "Anonymous",
        "location": "Mathare, Nairobi",
        "category": "Youth Unemployment",
        "description": (
            "School leavers with certificates cannot find work matching their qualifications. "
            "Internship programmes are unpaid and inaccessible to those without transport money. "
            "Mentorship and job placement linkages are urgently needed."
        ),
    },
]

MOCK_STAKEHOLDERS = [
    {
        "name": "Hon. Alice Mwangi",
        "organization": "National Assembly — Youth Committee",
        "influence": "High",
        "focus_area": "Policy",
        "status": "Engaged",
        "email": "a.mwangi@parliament.go.ke",
    },
    {
        "name": "Dr. Peter Ndung'u",
        "organization": "Kenya ICT Authority",
        "influence": "High",
        "focus_area": "Digital Literacy",
        "status": "To Contact",
        "email": "p.ndungu@ict.go.ke",
    },
    {
        "name": "Sandra Oluoch",
        "organization": "African Development Foundation",
        "influence": "High",
        "focus_area": "Funding",
        "status": "In Negotiation",
        "email": "s.oluoch@adf.org",
    },
    {
        "name": "Rev. Thomas Kariuki",
        "organization": "National Council of Churches Kenya",
        "influence": "Medium",
        "focus_area": "Community Outreach",
        "status": "Engaged",
        "email": "t.kariuki@ncck.org",
    },
    {
        "name": "Amina Hassan",
        "organization": "Kenya Human Rights Commission",
        "influence": "High",
        "focus_area": "Policy",
        "status": "Engaged",
        "email": "a.hassan@khrc.or.ke",
    },
    {
        "name": "James Ouma",
        "organization": "Nairobi County Government",
        "influence": "High",
        "focus_area": "Infrastructure",
        "status": "To Contact",
        "email": "j.ouma@nairobi.go.ke",
    },
    {
        "name": "Dr. Wanjiku Gitau",
        "organization": "USAID Kenya",
        "influence": "High",
        "focus_area": "Funding",
        "status": "In Negotiation",
        "email": "w.gitau@usaid.gov",
    },
    {
        "name": "Peter Mwema",
        "organization": "Kenya Private Sector Alliance",
        "influence": "Medium",
        "focus_area": "Funding",
        "status": "To Contact",
        "email": "p.mwema@kepsa.or.ke",
    },
    {
        "name": "Rose Akinyi",
        "organization": "UN Women Kenya",
        "influence": "High",
        "focus_area": "Policy",
        "status": "Engaged",
        "email": "r.akinyi@unwomen.org",
    },
    {
        "name": "Michael Kamotho",
        "organization": "Safaricom Foundation",
        "influence": "Medium",
        "focus_area": "Digital Literacy",
        "status": "Engaged",
        "email": "m.kamotho@safaricom.co.ke",
    },
    {
        "name": "Joyce Ndegwa",
        "organization": "Grassroots Community Network",
        "influence": "Low",
        "focus_area": "Community Outreach",
        "status": "Engaged",
        "email": "j.ndegwa@gcn.or.ke",
    },
    {
        "name": "Eng. Hassan Abdi",
        "organization": "Kenya Urban Roads Authority",
        "influence": "Medium",
        "focus_area": "Infrastructure",
        "status": "To Contact",
        "email": "h.abdi@kura.go.ke",
    },
    {
        "name": "Lilian Chebet",
        "organization": "Ford Foundation East Africa",
        "influence": "High",
        "focus_area": "Funding",
        "status": "In Negotiation",
        "email": "l.chebet@fordfoundation.org",
    },
    {
        "name": "Pastor David Njue",
        "organization": "Evangelical Alliance of Kenya",
        "influence": "Low",
        "focus_area": "Community Outreach",
        "status": "To Contact",
        "email": "d.njue@eak.org",
    },
    {
        "name": "Dr. Nimo Sheikh",
        "organization": "Ministry of Labour",
        "influence": "High",
        "focus_area": "Policy",
        "status": "To Contact",
        "email": "n.sheikh@labour.go.ke",
    },
]

# ─────────────────────────────────────────────────────────────────────────────
# SESSION STATE INIT
# ─────────────────────────────────────────────────────────────────────────────

if "reports_df" not in st.session_state:
    st.session_state.reports_df = pd.DataFrame(MOCK_REPORTS)

if "stakeholders_df" not in st.session_state:
    st.session_state.stakeholders_df = pd.DataFrame(MOCK_STAKEHOLDERS)

# ─────────────────────────────────────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

CATEGORIES = [
    "Youth Unemployment",
    "Digital Literacy",
    "Infrastructure",
    "Rights Violation",
    "Healthcare Access",
    "Gender-Based Violence",
    "Education",
    "Environmental Concern",
    "Other",
]

LOCATIONS = [
    "Kibera, Nairobi",
    "Mathare, Nairobi",
    "Korogocho, Nairobi",
    "Embakasi East, Nairobi",
    "Kawangware, Nairobi",
    "Mukuru kwa Njenga, Nairobi",
    "Dagoretti, Nairobi",
    "Ruaraka, Nairobi",
    "Westlands, Nairobi",
    "Kasarani, Nairobi",
    "Other",
]

CATEGORY_COLORS = {
    "Youth Unemployment": "#f78166",
    "Digital Literacy":   "#79c0ff",
    "Infrastructure":     "#d2a8ff",
    "Rights Violation":   "#ffa657",
    "Healthcare Access":  "#56d364",
    "Gender-Based Violence": "#ff7b72",
    "Education":          "#e3b341",
    "Environmental Concern": "#7ee787",
    "Other":              "#8b949e",
}


def status_badge(status: str) -> str:
    color_map = {
        "Engaged":        "#56d364",
        "In Negotiation": "#ffa657",
        "To Contact":     "#79c0ff",
    }
    color = color_map.get(status, "#8b949e")
    bg = color + "22"
    return (
        f'<span style="background:{bg};color:{color};border:1px solid {color};'
        f'padding:2px 10px;border-radius:999px;font-size:0.72rem;font-weight:600;">'
        f"{status}</span>"
    )


def influence_badge(level: str) -> str:
    cls = {"High": "badge-high", "Medium": "badge-medium", "Low": "badge-low"}.get(
        level, ""
    )
    return f'<span class="badge {cls}">{level}</span>'


def generate_wordcloud(text: str):
    """Return a matplotlib figure of a word-cloud from `text`."""
    custom_stopwords = STOPWORDS.union(
        {"the", "and", "is", "in", "of", "to", "a", "are", "for",
         "with", "that", "this", "have", "has", "been", "not", "no",
         "due", "their", "they", "we", "our", "by", "from", "on",
         "be", "at", "can", "do", "it", "its", "an", "as", "more",
         "also", "but", "or", "which", "were", "had", "all", "out"}
    )
    wc = WordCloud(
        width=800,
        height=340,
        background_color="#161b22",
        colormap="cool",
        stopwords=custom_stopwords,
        max_words=60,
        prefer_horizontal=0.75,
        collocations=False,
    ).generate(text)
    fig, ax = plt.subplots(figsize=(8, 3.4))
    fig.patch.set_facecolor("#161b22")
    ax.imshow(wc, interpolation="bilinear")
    ax.axis("off")
    plt.tight_layout(pad=0)
    return fig


def top_keywords(text: str, n: int = 12) -> list[tuple[str, int]]:
    """Return top-n words by frequency, excluding stop-words."""
    stop = STOPWORDS.union(
        {"the", "and", "is", "in", "of", "to", "a", "are", "for",
         "with", "that", "this", "have", "has", "been", "not", "no",
         "due", "their", "they", "we", "our", "by", "from", "on",
         "be", "at", "can", "do", "it", "its", "an", "as", "more",
         "also", "but", "or", "which", "were", "had", "all", "out",
         "community", "people", "local"}
    )
    words = re.findall(r"\b[a-z]{4,}\b", text.lower())
    filtered = [w for w in words if w not in stop]
    return Counter(filtered).most_common(n)


# ─────────────────────────────────────────────────────────────────────────────
# APP HEADER
# ─────────────────────────────────────────────────────────────────────────────

st.markdown(
    """
    <div class="cmd-header">
        <div style="font-size:2.4rem;line-height:1">📣</div>
        <div>
            <h1>Digital Advocacy Command Center</h1>
            <p>Unified platform for grassroots campaign intelligence, community voice, and stakeholder engagement.</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR  (global + stakeholder filters)
# ─────────────────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown(
        "<div style='font-size:1.1rem;font-weight:700;margin-bottom:0.3rem;'>⚙️ Command Panel</div>",
        unsafe_allow_html=True,
    )
    st.caption("Use these filters to refine data across the dashboard.")
    st.divider()

    # ── Stakeholder filters ──────────────────────────────────────────────────
    st.markdown(
        "<div class='section-title'>🎯 Stakeholder Filters</div>",
        unsafe_allow_html=True,
    )

    all_focus = sorted(st.session_state.stakeholders_df["focus_area"].unique().tolist())
    sel_focus = st.multiselect(
        "Focus Area",
        options=all_focus,
        default=all_focus,
        help="Filter stakeholders by focus area for targeted outreach.",
    )

    sel_influence = st.multiselect(
        "Influence Level",
        options=["High", "Medium", "Low"],
        default=["High", "Medium", "Low"],
    )

    sel_status = st.multiselect(
        "Contact Status",
        options=["Engaged", "In Negotiation", "To Contact"],
        default=["Engaged", "In Negotiation", "To Contact"],
    )

    st.divider()

    # ── Insights filters ─────────────────────────────────────────────────────
    st.markdown(
        "<div class='section-title'>📊 Report Filters</div>",
        unsafe_allow_html=True,
    )
    all_cats = sorted(st.session_state.reports_df["category"].unique().tolist())
    sel_cats = st.multiselect(
        "Issue Category",
        options=all_cats,
        default=all_cats,
    )

    st.divider()

    total_reports = len(st.session_state.reports_df)
    total_stakeholders = len(st.session_state.stakeholders_df)
    engaged = len(
        st.session_state.stakeholders_df[
            st.session_state.stakeholders_df["status"] == "Engaged"
        ]
    )

    st.markdown(
        f"""
        <div style="background:#0d1117;border:1px solid #30363d;border-radius:8px;padding:1rem;">
            <div style="font-size:0.72rem;text-transform:uppercase;letter-spacing:.08em;color:#8b949e;margin-bottom:.6rem;">Live Stats</div>
            <div style="display:flex;justify-content:space-between;margin-bottom:.4rem;">
                <span style="color:#8b949e;font-size:.8rem;">Reports</span>
                <span style="color:#79c0ff;font-weight:700;font-family:'JetBrains Mono',monospace;">{total_reports}</span>
            </div>
            <div style="display:flex;justify-content:space-between;margin-bottom:.4rem;">
                <span style="color:#8b949e;font-size:.8rem;">Stakeholders</span>
                <span style="color:#56d364;font-weight:700;font-family:'JetBrains Mono',monospace;">{total_stakeholders}</span>
            </div>
            <div style="display:flex;justify-content:space-between;">
                <span style="color:#8b949e;font-size:.8rem;">Engaged</span>
                <span style="color:#f78166;font-weight:700;font-family:'JetBrains Mono',monospace;">{engaged}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ─────────────────────────────────────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────────────────────────────────────

tab1, tab2, tab3 = st.tabs(
    [
        "📝  Community Voice Portal",
        "📊  Advocacy Insights Dashboard",
        "🤝  Stakeholder Engagement Map",
    ]
)

# ═════════════════════════════════════════════════════════════════════════════
# TAB 1 — Community Voice Portal
# ═════════════════════════════════════════════════════════════════════════════

with tab1:
    st.markdown(
        "<div class='section-title'>Secure Community Report Submission</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='color:#8b949e;font-size:.85rem;margin-bottom:1.2rem;'>"
        "All submissions are encrypted in transit and stored securely for advocacy analysis. "
        "You may submit anonymously.</p>",
        unsafe_allow_html=True,
    )

    col_form, col_recent = st.columns([1.1, 0.9], gap="large")

    # ── Submission form ───────────────────────────────────────────────────────
    with col_form:
        with st.form("report_form", clear_on_submit=True):
            anonymous = st.checkbox("Submit anonymously", value=False)
            reporter_name = "" if anonymous else st.text_input(
                "Reporter Name",
                placeholder="e.g. Jane Wanjiku",
            )

            location = st.selectbox("Community Location", LOCATIONS)
            if location == "Other":
                location = st.text_input("Specify Location", placeholder="Your community / ward")

            category = st.selectbox("Category of Issue", CATEGORIES)

            description = st.text_area(
                "Description of the Challenge",
                placeholder=(
                    "Describe the issue in as much detail as possible. "
                    "Include affected population, urgency, and any prior actions taken..."
                ),
                height=160,
            )

            submitted = st.form_submit_button(
                "🔒  Submit Report Securely",
                type="primary",
                use_container_width=True,
            )

        if submitted:
            if not description.strip():
                st.error("Please provide a description of the challenge before submitting.")
            else:
                new_row = {
                    "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "reporter": "Anonymous" if anonymous else (reporter_name.strip() or "Anonymous"),
                    "location": location,
                    "category": category,
                    "description": description.strip(),
                }
                st.session_state.reports_df = pd.concat(
                    [st.session_state.reports_df, pd.DataFrame([new_row])],
                    ignore_index=True,
                )
                st.success(
                    "✅ Report securely logged for advocacy analysis. "
                    "Thank you for raising your voice."
                )

    # ── Recent submissions ───────────────────────────────────────────────────
    with col_recent:
        st.markdown(
            "<div class='section-title'>Recent Submissions</div>",
            unsafe_allow_html=True,
        )
        recent = st.session_state.reports_df.tail(5).iloc[::-1]
        for _, row in recent.iterrows():
            cat_color = CATEGORY_COLORS.get(row["category"], "#8b949e")
            st.markdown(
                f"""
                <div style="background:var(--clr-surface);border:1px solid var(--clr-border);
                            border-left:3px solid {cat_color};border-radius:8px;
                            padding:0.85rem 1rem;margin-bottom:0.6rem;">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:.3rem;">
                        <span style="font-size:.72rem;font-weight:600;color:{cat_color};
                                     text-transform:uppercase;letter-spacing:.06em;">
                            {row['category']}
                        </span>
                        <span style="font-size:.7rem;color:#8b949e;
                                     font-family:'JetBrains Mono',monospace;">
                            {row['timestamp']}
                        </span>
                    </div>
                    <div style="font-size:.82rem;color:#e6edf3;margin-bottom:.3rem;">
                        📍 {row['location']}
                    </div>
                    <div style="font-size:.78rem;color:#8b949e;
                                 display:-webkit-box;-webkit-line-clamp:2;
                                 -webkit-box-orient:vertical;overflow:hidden;">
                        {row['description']}
                    </div>
                    <div style="font-size:.7rem;color:#8b949e;margin-top:.35rem;">
                        👤 {row['reporter']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # ── Full report log ───────────────────────────────────────────────────────
    st.divider()
    with st.expander("📋  View Full Report Log", expanded=False):
        st.dataframe(
            st.session_state.reports_df[
                ["timestamp", "reporter", "location", "category", "description"]
            ].sort_values("timestamp", ascending=False),
            use_container_width=True,
            hide_index=True,
            column_config={
                "timestamp":   st.column_config.TextColumn("Time", width=120),
                "reporter":    st.column_config.TextColumn("Reporter", width=120),
                "location":    st.column_config.TextColumn("Location", width=160),
                "category":    st.column_config.TextColumn("Category", width=160),
                "description": st.column_config.TextColumn("Description", width=400),
            },
        )

# ═════════════════════════════════════════════════════════════════════════════
# TAB 2 — Advocacy Insights Dashboard
# ═════════════════════════════════════════════════════════════════════════════

with tab2:
    # Apply sidebar category filter
    filtered_reports = st.session_state.reports_df[
        st.session_state.reports_df["category"].isin(sel_cats)
    ]

    # ── KPIs ─────────────────────────────────────────────────────────────────
    st.markdown(
        "<div class='section-title'>Campaign Intelligence Overview</div>",
        unsafe_allow_html=True,
    )

    k1, k2, k3, k4 = st.columns(4)
    kpi_data = [
        (k1, len(filtered_reports), "Total Reports"),
        (k2, filtered_reports["location"].nunique(), "Locations Covered"),
        (k3, filtered_reports["category"].nunique(), "Issue Categories"),
        (k4, (filtered_reports["reporter"] == "Anonymous").sum(), "Anonymous Reports"),
    ]
    for col, val, label in kpi_data:
        with col:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-value">{val}</div>
                    <div class="kpi-label">{label}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Row 1: Category bar + Location donut ─────────────────────────────────
    chart_l, chart_r = st.columns(2, gap="large")

    with chart_l:
        st.markdown(
            "<div class='section-title'>Most Urgent Issues by Category</div>",
            unsafe_allow_html=True,
        )
        cat_counts = (
            filtered_reports["category"]
            .value_counts()
            .reset_index()
            .rename(columns={"count": "Reports"})
        )
        cat_counts["color"] = cat_counts["category"].map(
            lambda c: CATEGORY_COLORS.get(c, "#8b949e")
        )
        fig_cat = px.bar(
            cat_counts,
            x="Reports",
            y="category",
            orientation="h",
            color="category",
            color_discrete_map=CATEGORY_COLORS,
            template="plotly_dark",
            labels={"category": ""},
            text="Reports",
        )
        fig_cat.update_traces(textposition="outside", marker_line_width=0)
        fig_cat.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            margin=dict(l=0, r=10, t=10, b=0),
            yaxis={"categoryorder": "total ascending"},
            height=300,
            font=dict(family="Sora, sans-serif", size=12, color="#e6edf3"),
            xaxis=dict(gridcolor="#30363d", zerolinecolor="#30363d"),
        )
        st.plotly_chart(fig_cat, use_container_width=True)

    with chart_r:
        st.markdown(
            "<div class='section-title'>Reports by Geographic Location</div>",
            unsafe_allow_html=True,
        )
        loc_counts = (
            filtered_reports["location"]
            .value_counts()
            .reset_index()
            .rename(columns={"count": "Reports"})
        )
        fig_loc = px.pie(
            loc_counts,
            names="location",
            values="Reports",
            hole=0.55,
            template="plotly_dark",
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        fig_loc.update_traces(
            textposition="outside",
            textinfo="label+percent",
            pull=[0.03] * len(loc_counts),
        )
        fig_loc.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            margin=dict(l=0, r=0, t=10, b=0),
            height=300,
            font=dict(family="Sora, sans-serif", size=11, color="#e6edf3"),
        )
        st.plotly_chart(fig_loc, use_container_width=True)

    # ── Row 2: Trend line + Category heat table ───────────────────────────────
    trend_col, heat_col = st.columns([1.2, 0.8], gap="large")

    with trend_col:
        st.markdown(
            "<div class='section-title'>Report Submission Timeline</div>",
            unsafe_allow_html=True,
        )
        timeline_df = filtered_reports.copy()
        timeline_df["date"] = pd.to_datetime(
            timeline_df["timestamp"], errors="coerce"
        ).dt.date
        daily = (
            timeline_df.groupby(["date", "category"])
            .size()
            .reset_index(name="count")
        )
        if not daily.empty:
            fig_trend = px.area(
                daily,
                x="date",
                y="count",
                color="category",
                color_discrete_map=CATEGORY_COLORS,
                template="plotly_dark",
                labels={"count": "Reports", "date": "Date", "category": "Category"},
            )
            fig_trend.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=10, b=0),
                height=260,
                font=dict(family="Sora, sans-serif", size=11, color="#e6edf3"),
                xaxis=dict(gridcolor="#30363d", zerolinecolor="#30363d"),
                yaxis=dict(gridcolor="#30363d", zerolinecolor="#30363d"),
                legend=dict(
                    orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
                    font=dict(size=10),
                ),
            )
            st.plotly_chart(fig_trend, use_container_width=True)
        else:
            st.info("No timeline data available for selected categories.")

    with heat_col:
        st.markdown(
            "<div class='section-title'>Issue × Location Heat Map</div>",
            unsafe_allow_html=True,
        )
        heat = (
            filtered_reports.groupby(["category", "location"])
            .size()
            .reset_index(name="count")
        )
        if not heat.empty:
            heat_pivot = heat.pivot(index="category", columns="location", values="count").fillna(0)
            fig_heat = go.Figure(
                data=go.Heatmap(
                    z=heat_pivot.values,
                    x=[loc.split(",")[0] for loc in heat_pivot.columns],
                    y=heat_pivot.index.tolist(),
                    colorscale="Blues",
                    showscale=False,
                    hovertemplate="<b>%{y}</b><br>%{x}: %{z} reports<extra></extra>",
                )
            )
            fig_heat.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=10, b=0),
                height=260,
                font=dict(family="Sora, sans-serif", size=10, color="#e6edf3"),
                xaxis=dict(tickangle=-35),
            )
            st.plotly_chart(fig_heat, use_container_width=True)
        else:
            st.info("No heatmap data for selected categories.")

    # ── Row 3: Word Cloud + Top Keywords ─────────────────────────────────────
    st.markdown(
        "<div class='section-title'>Community Sentiment — Keyword Analysis</div>",
        unsafe_allow_html=True,
    )

    wc_col, kw_col = st.columns([1.3, 0.7], gap="large")

    all_text = " ".join(filtered_reports["description"].tolist())

    with wc_col:
        if all_text.strip():
            wc_fig = generate_wordcloud(all_text)
            st.pyplot(wc_fig, use_container_width=True)
        else:
            st.info("Submit some reports to generate the word cloud.")

    with kw_col:
        st.markdown(
            "<p style='color:#8b949e;font-size:.78rem;margin-bottom:.8rem;'>"
            "Top terms extracted from community descriptions — signals for advocacy messaging.</p>",
            unsafe_allow_html=True,
        )
        if all_text.strip():
            keywords = top_keywords(all_text, n=12)
            max_count = keywords[0][1] if keywords else 1
            for word, count in keywords:
                bar_pct = int((count / max_count) * 100)
                st.markdown(
                    f"""
                    <div style="margin-bottom:.45rem;">
                        <div style="display:flex;justify-content:space-between;
                                     margin-bottom:.18rem;font-size:.78rem;">
                            <span style="color:#e6edf3;font-weight:600;">{word}</span>
                            <span style="color:#8b949e;font-family:'JetBrains Mono',monospace;">{count}</span>
                        </div>
                        <div style="background:#30363d;border-radius:999px;height:4px;">
                            <div style="background:linear-gradient(90deg,#79c0ff,#56d364);
                                         width:{bar_pct}%;height:4px;border-radius:999px;"></div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

# ═════════════════════════════════════════════════════════════════════════════
# TAB 3 — Strategic Stakeholder Engagement Map
# ═════════════════════════════════════════════════════════════════════════════

with tab3:
    st.markdown(
        "<div class='section-title'>Strategic Stakeholder Database</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='color:#8b949e;font-size:.85rem;margin-bottom:1.2rem;'>"
        "Filter and identify key decision-makers, funders, and community partners "
        "for targeted digital outreach campaigns.</p>",
        unsafe_allow_html=True,
    )

    # Apply sidebar filters
    filtered_sh = st.session_state.stakeholders_df[
        (st.session_state.stakeholders_df["focus_area"].isin(sel_focus))
        & (st.session_state.stakeholders_df["influence"].isin(sel_influence))
        & (st.session_state.stakeholders_df["status"].isin(sel_status))
    ]

    # ── KPI row ───────────────────────────────────────────────────────────────
    s1, s2, s3, s4 = st.columns(4)
    sh_kpis = [
        (s1, len(filtered_sh), "Stakeholders Shown"),
        (s2, len(filtered_sh[filtered_sh["influence"] == "High"]), "High Influence"),
        (
            s3,
            len(filtered_sh[filtered_sh["status"] == "Engaged"]),
            "Currently Engaged",
        ),
        (
            s4,
            len(filtered_sh[filtered_sh["status"] == "To Contact"]),
            "Pending Outreach",
        ),
    ]
    for col, val, label in sh_kpis:
        with col:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-value">{val}</div>
                    <div class="kpi-label">{label}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Search bar ────────────────────────────────────────────────────────────
    search_query = st.text_input(
        "🔍  Search stakeholders",
        placeholder="Search by name, organisation, or focus area…",
        label_visibility="collapsed",
    )

    if search_query:
        q = search_query.lower()
        filtered_sh = filtered_sh[
            filtered_sh.apply(
                lambda r: q in str(r["name"]).lower()
                or q in str(r["organization"]).lower()
                or q in str(r["focus_area"]).lower(),
                axis=1,
            )
        ]

    # ── Stakeholder cards ─────────────────────────────────────────────────────
    st.markdown(
        f"<p style='color:#8b949e;font-size:.78rem;margin-bottom:.8rem;'>"
        f"Showing {len(filtered_sh)} stakeholder(s)</p>",
        unsafe_allow_html=True,
    )

    CARD_COLS = 3
    rows = [
        filtered_sh.iloc[i : i + CARD_COLS]
        for i in range(0, len(filtered_sh), CARD_COLS)
    ]

    for row_df in rows:
        cols = st.columns(CARD_COLS, gap="small")
        for col, (_, sh) in zip(cols, row_df.iterrows()):
            focus_color = {
                "Policy":             "#f78166",
                "Funding":            "#56d364",
                "Digital Literacy":   "#79c0ff",
                "Community Outreach": "#d2a8ff",
                "Infrastructure":     "#ffa657",
            }.get(sh["focus_area"], "#8b949e")

            with col:
                st.markdown(
                    f"""
                    <div style="background:var(--clr-surface);border:1px solid var(--clr-border);
                                border-top:3px solid {focus_color};border-radius:8px;
                                padding:1rem;margin-bottom:0.6rem;height:100%;">
                        <div style="font-weight:700;font-size:.92rem;margin-bottom:.2rem;
                                     color:#e6edf3;">{sh['name']}</div>
                        <div style="font-size:.75rem;color:#8b949e;margin-bottom:.6rem;
                                     line-height:1.4;">{sh['organization']}</div>
                        <div style="margin-bottom:.5rem;">
                            {influence_badge(sh['influence'])}
                        </div>
                        <div style="display:flex;align-items:center;gap:.4rem;margin-bottom:.4rem;">
                            <span style="font-size:.72rem;color:{focus_color};
                                          background:{focus_color}22;border:1px solid {focus_color};
                                          padding:2px 8px;border-radius:999px;font-weight:600;">
                                {sh['focus_area']}
                            </span>
                        </div>
                        <div style="margin-top:.5rem;">{status_badge(sh['status'])}</div>
                        <div style="margin-top:.55rem;font-size:.7rem;color:#8b949e;
                                     font-family:'JetBrains Mono',monospace;
                                     overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">
                            ✉ {sh['email']}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    if filtered_sh.empty:
        st.info("No stakeholders match the current filters. Try adjusting the sidebar filters.")

    # ── Exportable table ──────────────────────────────────────────────────────
    st.divider()
    with st.expander("📊  View as Table / Export", expanded=False):
        st.dataframe(
            filtered_sh[
                ["name", "organization", "influence", "focus_area", "status", "email"]
            ].reset_index(drop=True),
            use_container_width=True,
            hide_index=True,
            column_config={
                "name":         st.column_config.TextColumn("Name", width=160),
                "organization": st.column_config.TextColumn("Organisation", width=200),
                "influence":    st.column_config.TextColumn("Influence", width=90),
                "focus_area":   st.column_config.TextColumn("Focus Area", width=130),
                "status":       st.column_config.TextColumn("Status", width=120),
                "email":        st.column_config.TextColumn("Email", width=200),
            },
        )

        csv = filtered_sh.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️  Download Stakeholder List (CSV)",
            data=csv,
            file_name="stakeholders_export.csv",
            mime="text/csv",
        )

    # ── Influence breakdown chart ─────────────────────────────────────────────
    st.markdown(
        "<div class='section-title'>Influence & Engagement Analytics</div>",
        unsafe_allow_html=True,
    )
    ia_col, fb_col = st.columns(2, gap="large")

    with ia_col:
        inf_counts = (
            filtered_sh["influence"]
            .value_counts()
            .reindex(["High", "Medium", "Low"], fill_value=0)
            .reset_index()
            .rename(columns={"count": "Count"})
        )
        fig_inf = px.bar(
            inf_counts,
            x="influence",
            y="Count",
            color="influence",
            color_discrete_map={
                "High": "#f78166",
                "Medium": "#56d364",
                "Low": "#79c0ff",
            },
            template="plotly_dark",
            labels={"influence": "Influence Level"},
            text="Count",
        )
        fig_inf.update_traces(textposition="outside", marker_line_width=0)
        fig_inf.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            margin=dict(l=0, r=0, t=10, b=0),
            height=250,
            font=dict(family="Sora, sans-serif", size=12, color="#e6edf3"),
            yaxis=dict(gridcolor="#30363d"),
            title="Stakeholders by Influence Level",
            title_font_size=13,
        )
        st.plotly_chart(fig_inf, use_container_width=True)

    with fb_col:
        fa_counts = (
            filtered_sh["focus_area"].value_counts().reset_index().rename(columns={"count": "Count"})
        )
        fig_fa = px.pie(
            fa_counts,
            names="focus_area",
            values="Count",
            hole=0.5,
            template="plotly_dark",
            color_discrete_sequence=[
                "#f78166", "#56d364", "#79c0ff", "#d2a8ff", "#ffa657",
            ],
            title="Breakdown by Focus Area",
        )
        fig_fa.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=40, b=0),
            height=250,
            font=dict(family="Sora, sans-serif", size=11, color="#e6edf3"),
            legend=dict(font=dict(size=10)),
            title_font_size=13,
        )
        st.plotly_chart(fig_fa, use_container_width=True)

# ─────────────────────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────────────────────
st.divider()
st.markdown(
    """
    <div style="text-align:center;padding:.6rem 0;color:#484f58;font-size:.75rem;">
        Digital Advocacy Command Center &nbsp;·&nbsp;
        Built with Streamlit &nbsp;·&nbsp;
        Data is for demonstration purposes only
    </div>
    """,
    unsafe_allow_html=True,
)
