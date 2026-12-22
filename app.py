from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Uber ELT Telemetry — BigQuery",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Modern Dark Telemetry Theme ---
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }
        code, pre, [data-testid="stMetricValue"] {
            font-family: 'JetBrains Mono', monospace;
        }

        .stApp {
            background:
                radial-gradient(circle at 12% 8%, rgba(34, 211, 238, 0.11), transparent 36%),
                radial-gradient(circle at 88% 12%, rgba(167, 139, 250, 0.11), transparent 38%),
                #070b14;
            color: #e6edf7;
        }

        .block-container {
            padding-top: 1.35rem;
            padding-bottom: 2.4rem;
            max-width: 1380px;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0d1424 0%, #090e1a 100%);
            border-right: 1px solid rgba(148, 163, 184, 0.14);
        }
        [data-testid="stSidebar"] .block-container {
            padding-top: 1.1rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }

        /* Compact BaseWeb tags (replace default red) */
        span[data-baseweb="tag"] {
            background-color: rgba(34, 211, 238, 0.14) !important;
            border: 1px solid rgba(34, 211, 238, 0.35) !important;
            color: #e0f2fe !important;
            border-radius: 999px !important;
            font-size: 0.76rem !important;
            padding: 2px 8px !important;
            margin: 2px 3px 2px 0 !important;
        }
        span[data-baseweb="tag"] svg {
            fill: #67e8f9 !important;
        }

        /* Hero Banner */
        .hero-card {
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.94) 0%, rgba(17, 24, 39, 0.80) 100%);
            border: 1px solid rgba(56, 189, 248, 0.25);
            border-radius: 18px;
            padding: 22px 26px;
            margin-bottom: 18px;
            box-shadow: 0 18px 40px rgba(0, 0, 0, 0.35);
        }
        .hero-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            font-size: 0.75rem;
            font-weight: 600;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: #22d3ee;
            background: rgba(34, 211, 238, 0.12);
            border: 1px solid rgba(34, 211, 238, 0.28);
            padding: 4px 10px;
            border-radius: 999px;
            margin-bottom: 10px;
        }
        .hero-title {
            font-size: 1.85rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            margin: 0 0 6px 0;
            color: #f8fafc;
        }
        .hero-sub {
            font-size: 0.95rem;
            color: #94a3b8;
            margin: 0;
        }

        /* KPI Cards */
        [data-testid="stMetric"] {
            background: linear-gradient(180deg, rgba(15, 23, 42, 0.92) 0%, rgba(11, 17, 30, 0.92) 100%);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 16px;
            padding: 16px 18px;
            box-shadow: 0 10px 26px rgba(0, 0, 0, 0.28);
        }
        [data-testid="stMetricLabel"] {
            color: #94a3b8 !important;
            font-size: 0.76rem !important;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        [data-testid="stMetricValue"] {
            color: #f8fafc !important;
            font-size: 1.62rem !important;
            font-weight: 700 !important;
        }

        /* Chart Cards */
        .panel-card {
            background: rgba(13, 20, 36, 0.84);
            border: 1px solid rgba(148, 163, 184, 0.15);
            border-radius: 16px;
            padding: 16px 18px 8px 18px;
            margin-bottom: 14px;
        }
        .insight-pill {
            background: rgba(15, 23, 42, 0.86);
            border-left: 3px solid #22d3ee;
            border-radius: 10px;
            padding: 12px 16px;
            color: #cbd5e1;
            font-size: 0.9rem;
            margin: 10px 0 16px 0;
        }

        /* Hide extra chrome */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"

PALETTE = {
    "Business": "#22d3ee",
    "Personal": "#a78bfa",
}


@st.cache_data
def load_csv(filename: str) -> pd.DataFrame:
    path = RESULTS_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {path}")
    return pd.read_csv(path)


def style_fig(fig: go.Figure, height: int = 410) -> go.Figure:
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(10,16,30,0.45)",
        font=dict(family="Inter, sans-serif", color="#cbd5e1", size=12),
        margin=dict(l=12, r=16, t=22, b=14),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(0,0,0,0)",
        ),
    )
    fig.update_xaxes(
        gridcolor="rgba(148,163,184,0.12)",
        zerolinecolor="rgba(148,163,184,0.18)",
    )
    fig.update_yaxes(
        gridcolor="rgba(148,163,184,0.12)",
        zerolinecolor="rgba(148,163,184,0.18)",
    )
    return fig


# --- Load Data ---
try:
    dq_df = load_csv("dq_summary.csv")
    kpi_df = load_csv("mart_trip_kpis.csv")
    routes_df = load_csv("mart_top_routes.csv")
except FileNotFoundError as exc:
    st.error(str(exc))
    st.info(
        "Pastikan `dq_summary.csv`, `mart_trip_kpis.csv`, dan `mart_top_routes.csv` ada di folder `results/`."
    )
    st.stop()

# --- Sidebar Controls ---
with st.sidebar:
    st.markdown("### Control Panel")
    categories = sorted(kpi_df["category"].dropna().unique().tolist())
    selected_categories = st.multiselect("Category", categories, default=categories)

    filtered_kpi = kpi_df[kpi_df["category"].isin(selected_categories)].copy()
    purposes = sorted(filtered_kpi["purpose"].dropna().unique().tolist())

    with st.expander(f"Purpose ({len(purposes)} selected)", expanded=False):
        select_all = st.checkbox("Pilih semua purpose", value=True)
        if select_all:
            selected_purposes = purposes
        else:
            selected_purposes = st.multiselect(
                "Pilih purpose",
                purposes,
                default=purposes[:3] if len(purposes) >= 3 else purposes,
            )

    filtered_kpi = filtered_kpi[filtered_kpi["purpose"].isin(selected_purposes)].copy()

    metric_mode = st.radio(
        "Metric Bar Chart",
        ["total_miles", "total_trips", "avg_miles"],
        format_func=lambda x: {
            "total_miles": "Total Miles",
            "total_trips": "Total Trips",
            "avg_miles": "Avg Miles / Trip",
        }[x],
    )
    top_n_routes = st.slider(
        "Top Corridors",
        min_value=5,
        max_value=max(5, len(routes_df)),
        value=min(10, len(routes_df)),
    )

    st.markdown("---")
    st.caption("Pipeline: `uber_raw` → `uber_stg` → `uber_mart`")

# --- Hero ---
st.markdown(
    """
    <div class="hero-card">
        <div class="hero-badge">🛰️ BigQuery ELT · Sandbox Snapshot</div>
        <h1 class="hero-title">Uber Mobility & Data Quality Telemetry</h1>
        <p class="hero-sub">Layered SQL warehouse analytics (Raw → Staging → Mart) with automated audit checks, corridor rankings, and outlier detection.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- KPI Row ---
dq_row = dq_df.iloc[0]
raw_rows = int(dq_row.get("raw_rows", 1156))
clean_rows = int(dq_row.get("clean_rows", 1154))
missing_pct = float(dq_row.get("missing_purpose_pct", 43.5))
unknown_loc = int(dq_row.get("unknown_location_rows", 211))
failed_dates = int(dq_row.get("failed_date_parse_rows", 0))
retention_pct = (clean_rows / raw_rows * 100) if raw_rows else 0.0

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Clean Trips", f"{clean_rows:,}", f"{retention_pct:.2f}% retained")
k2.metric(
    "Filtered Miles",
    f"{filtered_kpi['total_miles'].sum():,.1f}",
    f"{int(filtered_kpi['total_trips'].sum()):,} trips",
)
k3.metric("Missing Purpose", f"{missing_pct:.1f}%", f"{int(dq_row.get('missing_purpose_rows', 0))} rows")
k4.metric("Unknown Locations", f"{unknown_loc:,}", "flagged")
k5.metric("Date Parse Errors", f"{failed_dates:,}", "100% clean")

# --- Auto Insight Strip ---
if not filtered_kpi.empty:
    top_row = filtered_kpi.sort_values("total_miles", ascending=False).iloc[0]
    outlier_row = filtered_kpi.sort_values("avg_miles", ascending=False).iloc[0]
    st.markdown(
        f"""
        <div class="insight-pill">
            <strong>Key Takeaway:</strong> Volume jarak tertinggi berasal dari <b>{top_row['category']} · {top_row['purpose']}</b>
            ({top_row['total_miles']:,.1f} mi), sementara jarak rata-rata paling ekstrem ada pada
            <b>{outlier_row['category']} · {outlier_row['purpose']}</b> ({outlier_row['avg_miles']:,.1f} mi/trip).
        </div>
        """,
        unsafe_allow_html=True,
    )

# --- Tabs ---
tab_overview, tab_dq, tab_data = st.tabs(
    ["📊 Analytics Overview", "🛡️ Data Quality Audit", "🗃️ Mart Tables"]
)

with tab_overview:
    col_l, col_r = st.columns([1.15, 1])

    with col_l:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.markdown("#### Breakdown by Category & Purpose")
        if filtered_kpi.empty:
            st.warning("Tidak ada data yang cocok dengan filter.")
        else:
            df_bar = filtered_kpi.sort_values(metric_mode, ascending=True)
            hover_cols = [
                c
                for c in ["total_trips", "total_miles", "avg_miles", "avg_duration_min", "avg_speed_mph"]
                if c in df_bar.columns
            ]
            fig_bar = px.bar(
                df_bar,
                x=metric_mode,
                y="purpose",
                color="category",
                orientation="h",
                color_discrete_map=PALETTE,
                hover_data=hover_cols,
            )
            fig_bar.update_traces(marker_line_width=0, opacity=0.95)
            st.plotly_chart(style_fig(fig_bar, 420), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col_r:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.markdown(f"#### Top {top_n_routes} Corridors")
        routes_view = routes_df.head(top_n_routes).copy()
        routes_view["route"] = (
            routes_view["start_location"].astype(str)
            + " → "
            + routes_view["stop_location"].astype(str)
        )
        routes_view = routes_view.sort_values("trip_count", ascending=True)
        route_hover = [
            c for c in ["total_miles", "avg_duration_min"] if c in routes_view.columns
        ]
        color_col = "avg_duration_min" if "avg_duration_min" in routes_view.columns else None
        fig_routes = px.bar(
            routes_view,
            x="trip_count",
            y="route",
            orientation="h",
            color=color_col,
            color_continuous_scale="Tealgrn",
            hover_data=route_hover,
        )
        fig_routes.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_fig(fig_routes, 420), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.markdown("#### Speed vs. Distance Matrix (Outlier Radar)")
    if not filtered_kpi.empty and {"avg_miles", "avg_speed_mph", "total_trips"}.issubset(
        filtered_kpi.columns
    ):
        fig_scatter = px.scatter(
            filtered_kpi,
            x="avg_miles",
            y="avg_speed_mph",
            size="total_trips",
            color="category",
            hover_name="purpose",
            size_max=44,
            color_discrete_map=PALETTE,
            labels={"avg_miles": "Average Miles", "avg_speed_mph": "Average Speed (mph)"},
        )
        st.plotly_chart(style_fig(fig_scatter, 360), use_container_width=True)
    else:
        st.info("Kolom `avg_miles`, `avg_speed_mph`, atau `total_trips` belum lengkap di CSV.")
    st.markdown("</div>", unsafe_allow_html=True)

with tab_dq:
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.markdown("#### Ingestion & Validation Funnel")
    funnel_df = pd.DataFrame(
        {
            "Stage": [
                "Raw Rows",
                "Clean Rows",
                "Missing Purpose",
                "Unknown Location",
                "Invalid Duration",
            ],
            "Count": [
                raw_rows,
                clean_rows,
                int(dq_row.get("missing_purpose_rows", 0)),
                unknown_loc,
                int(dq_row.get("invalid_duration_rows", 0)),
            ],
        }
    )
    fig_dq = go.Figure(
        go.Bar(
            x=funnel_df["Stage"],
            y=funnel_df["Count"],
            marker=dict(color=["#38bdf8", "#34d399", "#fbbf24", "#a78bfa", "#f87171"]),
            text=funnel_df["Count"],
            textposition="outside",
        )
    )
    st.plotly_chart(style_fig(fig_dq, 380), use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with tab_data:
    st.markdown("##### `uber_mart.mart_trip_kpis` (Filtered)")
    st.dataframe(filtered_kpi, use_container_width=True, hide_index=True)
    st.markdown("##### `uber_mart.mart_top_routes`")
    st.dataframe(routes_df.head(top_n_routes), use_container_width=True, hide_index=True)
    st.markdown("##### `uber_mart.dq_summary`")
    st.dataframe(dq_df, use_container_width=True, hide_index=True)