import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ======================================================================
#  EDIT THESE: project details shown on the dashboard
# ======================================================================
PROJECT_TITLE = "Air Quality in Indian Cities"
PROJECT_SUBTITLE = "Seasonal patterns, pollutant drivers and the COVID-19 lockdown effect, 2015 - 2020"
TEAM = "Vineela, Karthika, Vaishnavi, Sneha"          # e.g. "Name 1, Name 2, Name 3"
COURSE = "Foundations of Data Science Laboratory"
UNIVERSITY = "Aurora Deemed to be University"

st.set_page_config(page_title="India Air Quality Dashboard", layout="wide")

# ======================================================================
#  Palette and constants
# ======================================================================
NAVY, TEAL, SKY, SLATE = "#0B1F3A", "#14919B", "#2F80ED", "#5B6B82"
BUCKETS = ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"]
BUCKET_RANGES = ["0-50", "51-100", "101-200", "201-300", "301-400", "401-500"]
BUCKET_COLORS = {"Good": "#2E9E5B", "Satisfactory": "#8BC34A", "Moderate": "#F4C430",
                 "Poor": "#F28C28", "Very Poor": "#D9411E", "Severe": "#8B1A1A"}
SEASONS = ["Winter", "Summer", "Monsoon", "Post-Monsoon"]
SEASON_COLORS = {"Winter": "#2F80ED", "Summer": "#F5A623", "Monsoon": "#14919B", "Post-Monsoon": "#9B59B6"}
POLLUTANTS = ["PM2.5", "PM10", "NO", "NO2", "NOx", "NH3", "CO", "SO2", "O3", "Benzene"]
AQI_SCALE = [[0, "#2E9E5B"], [0.2, "#8BC34A"], [0.4, "#F4C430"], [0.6, "#F28C28"], [0.8, "#D9411E"], [1, "#8B1A1A"]]

COORDS = {
    "Ahmedabad": (23.03, 72.58), "Aizawl": (23.73, 92.72), "Amaravati": (16.51, 80.52),
    "Amritsar": (31.63, 74.87), "Bengaluru": (12.97, 77.59), "Bhopal": (23.26, 77.41),
    "Brajrajnagar": (21.82, 83.92), "Chandigarh": (30.73, 76.78), "Chennai": (13.08, 80.27),
    "Coimbatore": (11.02, 76.96), "Delhi": (28.61, 77.21), "Ernakulam": (9.98, 76.28),
    "Gurugram": (28.46, 77.03), "Guwahati": (26.14, 91.74), "Hyderabad": (17.39, 78.49),
    "Jaipur": (26.91, 75.79), "Jorapokhar": (23.71, 86.41), "Kochi": (9.93, 76.27),
    "Kolkata": (22.57, 88.36), "Lucknow": (26.85, 80.95), "Mumbai": (19.08, 72.88),
    "Patna": (25.59, 85.14), "Shillong": (25.58, 91.89), "Talcher": (20.95, 85.23),
    "Thiruvananthapuram": (8.52, 76.94), "Visakhapatnam": (17.69, 83.22),
}


def bucket_of(v):
    for name, hi in zip(BUCKETS, [50, 100, 200, 300, 400, 500]):
        if v <= hi:
            return name
    return "Severe"


# ======================================================================
#  Styling
# ======================================================================
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stApp {{ font-family: 'Poppins', 'Segoe UI', sans-serif; }}
.stApp {{ background: #F3F6FB; }}
.block-container {{ padding-top: 1.2rem; padding-bottom: 2rem; max-width: 1400px; }}
#MainMenu, footer {{ visibility: hidden; }}
header[data-testid="stHeader"] {{ background: transparent; }}

/* hero banner */
.hero {{ background: linear-gradient(120deg, {NAVY} 0%, #123B63 55%, {TEAL} 100%);
         border-radius: 20px; padding: 32px 38px; color: white; margin-bottom: 22px;
         box-shadow: 0 10px 30px rgba(11,31,58,.25); position: relative; overflow: hidden; }}
.hero:before {{ content:""; position:absolute; right:-60px; top:-80px; width:320px; height:320px;
                border-radius:50%; background: rgba(255,255,255,.07); }}
.hero:after {{ content:""; position:absolute; right:120px; bottom:-120px; width:260px; height:260px;
               border-radius:50%; background: rgba(255,255,255,.05); }}
.hero h1 {{ margin:0; font-size: 2.1rem; font-weight: 700; letter-spacing:.2px; color:white; padding:0; }}
.hero p {{ margin: 6px 0 16px 0; font-size: 1.02rem; opacity:.88; }}
.pill {{ display:inline-block; background: rgba(255,255,255,.16); border:1px solid rgba(255,255,255,.28);
         padding: 5px 14px; border-radius: 30px; font-size:.8rem; margin-right:8px; backdrop-filter: blur(4px); }}

/* KPI cards */
.kpi {{ background:white; border-radius:16px; padding:18px 20px; box-shadow: 0 4px 16px rgba(20,40,80,.08);
        border-top: 5px solid var(--c); height: 128px; transition: transform .2s, box-shadow .2s; }}
.kpi:hover {{ transform: translateY(-3px); box-shadow: 0 10px 24px rgba(20,40,80,.14); }}
.kpi .label {{ font-size:.72rem; letter-spacing:.9px; text-transform:uppercase; color:{SLATE}; font-weight:600; }}
.kpi .value {{ font-size:1.7rem; font-weight:700; color:{NAVY}; line-height:1.25; margin-top:6px; }}
.kpi .sub {{ font-size:.8rem; color:{SLATE}; margin-top:2px; }}
.tag {{ display:inline-block; padding:2px 10px; border-radius:20px; color:white; font-size:.72rem; font-weight:600; }}

/* AQI legend strip */
.legend {{ display:flex; gap:6px; margin: 18px 0 6px 0; }}
.legend div {{ flex:1; text-align:center; color:white; padding:8px 4px; border-radius:10px; font-size:.78rem; font-weight:600; }}
.legend span {{ display:block; font-weight:400; font-size:.7rem; opacity:.92; }}

/* tabs */
[data-testid="stTabs"] [role="tablist"], .stTabs [data-baseweb="tab-list"] {{ gap: 8px !important; background: white !important;
        padding: 8px !important; border-radius: 14px !important; box-shadow: 0 2px 10px rgba(20,40,80,.06) !important; }}
[data-testid="stTabs"] button[role="tab"], .stTabs [data-baseweb="tab"] {{ border-radius: 10px !important;
        padding: 10px 22px !important; min-width: 0 !important; height: auto !important; background: transparent !important; }}
[data-testid="stTabs"] button[role="tab"] p, .stTabs [data-baseweb="tab"] p {{ font-size: .95rem !important; font-weight: 500 !important;
        color: {SLATE} !important; margin: 0 !important; padding: 0 14px !important; }}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"], .stTabs [aria-selected="true"] {{
        background: linear-gradient(90deg, {NAVY}, {TEAL}) !important; }}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] p, .stTabs [aria-selected="true"] p {{ color: white !important; }}
[data-testid="stTabs"] [data-baseweb="tab-highlight"], [data-testid="stTabs"] [data-baseweb="tab-border"],
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display:none !important; }}

/* charts as cards */
[data-testid="stPlotlyChart"] {{ background:white; border-radius:16px; padding:10px 8px;
                                box-shadow: 0 4px 16px rgba(20,40,80,.07); }}
[data-testid="stDataFrame"] {{ border-radius:12px; overflow:hidden; }}

/* sidebar */
[data-testid="stSidebar"] {{ background: white; border-right: 1px solid #E3E9F2; }}
[data-testid="stSidebar"] h2 {{ color:{NAVY}; font-weight:700; font-size:1.2rem; }}
[data-baseweb="tag"] {{ background-color: {TEAL} !important; border-radius: 8px !important; }}
[data-testid="stSlider"] [role="slider"] {{ background-color: {TEAL} !important; }}
[data-testid="stSlider"] [data-testid="stThumbValue"], [data-testid="stSlider"] [data-testid="stTickBarMin"], [data-testid="stSlider"] [data-testid="stTickBarMax"] {{ color: {TEAL} !important; }}
[data-testid="stCheckbox"] [data-baseweb="checkbox"] > div:first-child {{ border-color: {TEAL} !important; }}

/* insight cards */
.insight {{ background:white; border-radius:16px; padding:20px 22px; margin-bottom:16px;
            box-shadow: 0 4px 16px rgba(20,40,80,.08); border-left: 6px solid var(--c); }}
.insight .n {{ font-size:.72rem; letter-spacing:1px; text-transform:uppercase; color:var(--c); font-weight:700; }}
.insight .h {{ font-size:1.08rem; font-weight:600; color:{NAVY}; margin:4px 0 6px 0; }}
.insight .b {{ font-size:.9rem; color:{SLATE}; line-height:1.55; }}

.section {{ font-size:1.15rem; font-weight:600; color:{NAVY}; margin: 6px 0 10px 2px; }}
.footer {{ text-align:center; color:{SLATE}; font-size:.78rem; margin-top:30px; padding-top:14px; border-top:1px solid #DDE4EF; }}
</style>
""", unsafe_allow_html=True)


# ======================================================================
#  Helpers
# ======================================================================
def show(fig):
    try:
        st.plotly_chart(fig, width="stretch")
    except TypeError:
        st.plotly_chart(fig, use_container_width=True)


def show_table(data):
    try:
        st.dataframe(data, width="stretch")
    except TypeError:
        st.dataframe(data, use_container_width=True)


def style(fig, height=380, title=None, legend=True):
    fig.update_layout(
        font=dict(family="Poppins, Segoe UI, sans-serif", size=12, color=NAVY),
        title=dict(text=f"<b>{title}</b>" if title else None, font=dict(size=15), x=0.02, y=0.96),
        margin=dict(l=20, r=20, t=60 if title else 20, b=20), height=height,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=legend,
        legend=dict(orientation="h", y=-0.18, x=0.5, xanchor="center"),
        hoverlabel=dict(font_family="Poppins", bgcolor="white"),
    )
    fig.update_xaxes(showgrid=False, linecolor="#DDE4EF")
    fig.update_yaxes(gridcolor="#EDF1F7", zeroline=False)
    return fig


def kpi(label, value, sub="", color=TEAL):
    size = "1.7rem" if len(str(value)) <= 12 else ("1.3rem" if len(str(value)) <= 16 else "1.05rem")
    return (f'<div class="kpi" style="--c:{color}"><div class="label">{label}</div>'
            f'<div class="value" style="font-size:{size}">{value}</div><div class="sub">{sub}</div></div>')


def insight(n, head, body, color):
    return f'<div class="insight" style="--c:{color}"><div class="n">{n}</div><div class="h">{head}</div><div class="b">{body}</div></div>'


@st.cache_data
def load_data(path="final_dataset.csv"):
    d = pd.read_csv(path, parse_dates=["Date"])
    d["AQI_Bucket"] = pd.Categorical(d["AQI_Bucket"], categories=BUCKETS, ordered=True)
    return d


try:
    df = load_data()
except FileNotFoundError:
    st.error("final_dataset.csv was not found. Place it in the same folder as app.py.")
    st.stop()

# ======================================================================
#  Sidebar filters
# ======================================================================
st.sidebar.markdown("## Filters")
all_regions = sorted(df["Region"].unique())
regions = st.sidebar.multiselect("Region", all_regions, default=all_regions)
city_pool = sorted(df[df["Region"].isin(regions)]["City"].unique())
cities = st.sidebar.multiselect("City", city_pool, default=city_pool)
y_min, y_max = int(df["Year"].min()), int(df["Year"].max())
years = st.sidebar.slider("Year range", y_min, y_max, (y_min, y_max))
seasons = st.sidebar.multiselect("Season", SEASONS, default=SEASONS)
only_full = st.sidebar.checkbox("Only cities with at least 500 days of data", value=False,
                                help="Fairer for rankings, because some cities joined the dataset late.")
st.sidebar.markdown("---")
st.sidebar.caption("Tip: use the filters to focus on a region or season. Every chart and number updates instantly.")

f = df[(df["City"].isin(cities)) & (df["Year"].between(*years)) & (df["Season"].isin(seasons))]
if only_full:
    f = f[f["Low_Coverage"] == 0]

# ======================================================================
#  Hero banner
# ======================================================================
n_cities = f["City"].nunique() if not f.empty else 0
span = f"{f['Date'].min():%b %Y} - {f['Date'].max():%b %Y}" if not f.empty else "-"
st.markdown(f"""
<div class="hero">
  <h1>{PROJECT_TITLE}</h1>
  <p>{PROJECT_SUBTITLE}</p>
  <span class="pill">{n_cities} cities</span><span class="pill">{span}</span><span class="pill">{len(f):,} daily records</span>
</div>
""", unsafe_allow_html=True)

if f.empty:
    st.warning("No data for the selected filters. Please widen your selection.")
    st.stop()

# ======================================================================
#  KPI row
# ======================================================================
city_mean = f.groupby("City")["AQI_Capped"].mean()
ranked = f[f["Low_Coverage"] == 0].groupby("City")["AQI_Capped"].mean()
if ranked.empty:
    ranked = city_mean
worst_city, best_city = ranked.idxmax(), ranked.idxmin()
avg_aqi = f["AQI_Capped"].mean()
avg_bucket = bucket_of(avg_aqi)

c1, c2, c3, c4, c5 = st.columns(5)
c1.markdown(kpi("Average AQI", f"{avg_aqi:.0f}",
                f'<span class="tag" style="background:{BUCKET_COLORS[avg_bucket]}">{avg_bucket}</span>',
                BUCKET_COLORS[avg_bucket]), unsafe_allow_html=True)
c2.markdown(kpi("Most polluted city", worst_city, f"Average AQI {ranked.max():.0f}", "#D9411E"), unsafe_allow_html=True)
c3.markdown(kpi("Cleanest city", best_city, f"Average AQI {ranked.min():.0f}", "#2E9E5B"), unsafe_allow_html=True)
c4.markdown(kpi("Unhealthy days", f"{f['Is_Unhealthy'].mean() * 100:.0f}%", "Poor, Very Poor or Severe", "#F28C28"),
            unsafe_allow_html=True)
c5.markdown(kpi("Cities in view", f"{n_cities}", f"{len(f):,} records", SKY), unsafe_allow_html=True)

legend = "".join(f'<div style="background:{BUCKET_COLORS[b]}">{b}<span>{r}</span></div>' for b, r in zip(BUCKETS, BUCKET_RANGES))
st.markdown(f'<div class="legend">{legend}</div>', unsafe_allow_html=True)
st.write("")

_pad = "\u2003"
tabs = st.tabs([f"{_pad}{t}{_pad}" for t in
                ["Overview", "Seasons & trends", "Pollutants", "COVID-19 lockdown", "Key insights", "About"]])

# ======================================================================
#  Tab 1: Overview
# ======================================================================
with tabs[0]:
    g1, g2, g3 = st.columns([1.1, 1.6, 1.3])
    with g1:
        gauge = go.Figure(go.Indicator(
            mode="gauge+number", value=avg_aqi, number=dict(font=dict(size=44, color=NAVY)),
            gauge=dict(axis=dict(range=[0, 500], tickwidth=1, tickcolor="#9AA7BA"),
                       bar=dict(color=NAVY, thickness=0.28),
                       steps=[dict(range=[lo, hi], color=BUCKET_COLORS[b]) for b, lo, hi in
                              zip(BUCKETS, [0, 50, 100, 200, 300, 400], [50, 100, 200, 300, 400, 500])])))
        style(gauge, 330, "Average AQI in view", legend=False)
        gauge.update_layout(margin=dict(l=30, r=30, t=70, b=10))
        show(gauge)
    with g2:
        top = city_mean.sort_values(ascending=False).head(10).reset_index()
        top.columns = ["City", "Average AQI"]
        bar = px.bar(top.sort_values("Average AQI"), x="Average AQI", y="City", orientation="h",
                     color="Average AQI", color_continuous_scale=AQI_SCALE, range_color=[0, 400])
        bar.update_traces(hovertemplate="%{y}: %{x:.0f}<extra></extra>")
        style(bar, 330, "Top 10 most polluted cities", legend=False)
        bar.update_layout(coloraxis_showscale=False, yaxis_title=None, margin=dict(l=20, r=40, t=60, b=20))
        show(bar)
    with g3:
        dist = f["AQI_Bucket"].value_counts().reindex(BUCKETS).reset_index()
        dist.columns = ["Category", "Days"]
        pie = px.pie(dist, names="Category", values="Days", hole=0.55, color="Category",
                     color_discrete_map=BUCKET_COLORS, category_orders={"Category": BUCKETS})
        pie.update_traces(textinfo="percent", textposition="inside", sort=False)
        style(pie, 330, "Share of days by category", legend=False)
        pie.update_layout(uniformtext_minsize=10, uniformtext_mode="hide")
        show(pie)

    st.markdown('<div class="section">Where is the air worst? (press play to watch it change by year)</div>', unsafe_allow_html=True)
    mm = f.groupby(["City", "Year"])["AQI_Capped"].mean().reset_index()
    mm.columns = ["City", "Year", "Average AQI"]
    mm["lat"] = mm["City"].map(lambda c: COORDS.get(c, (None, None))[0])
    mm["lon"] = mm["City"].map(lambda c: COORDS.get(c, (None, None))[1])
    mm = mm.dropna().sort_values("Year")
    new_api = hasattr(px, "scatter_map")
    map_fn = px.scatter_map if new_api else px.scatter_mapbox
    kw = dict(lat="lat", lon="lon", size="Average AQI", color="Average AQI", hover_name="City",
              animation_frame="Year", color_continuous_scale=AQI_SCALE, range_color=[0, 450],
              size_max=30, zoom=3.5, center={"lat": 22.5, "lon": 80}, height=560)
    kw["map_style" if new_api else "mapbox_style"] = "carto-positron"
    mp = map_fn(mm, **kw)
    mp.update_layout(margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)",
                     coloraxis_colorbar=dict(title="AQI", thickness=12, len=0.7))
    # lock the view on India (animated maps can otherwise reset to a world view)
    view = dict(center=dict(lat=22.5, lon=80), zoom=3.4)
    mp.update_layout(**{"map" if new_api else "mapbox": view})
    for fr in mp.frames:
        fr.layout = {"map" if new_api else "mapbox": view}
    show(mp)

# ======================================================================
#  Tab 2: Seasons and trends
# ======================================================================
with tabs[1]:
    a, b = st.columns(2)
    with a:
        box = px.box(f, x="Season", y="AQI_Capped", color="Season", category_orders={"Season": SEASONS},
                     color_discrete_map=SEASON_COLORS)
        style(box, 400, "AQI distribution by season", legend=False)
        box.update_layout(yaxis_title="AQI (capped at 500)", xaxis_title=None)
        show(box)
    with b:
        monthly = f.groupby(["Year", "Month"])["AQI_Capped"].mean().reset_index()
        monthly["Date"] = pd.to_datetime(dict(year=monthly["Year"], month=monthly["Month"], day=1))
        line = px.area(monthly, x="Date", y="AQI_Capped")
        line.update_traces(line_color=TEAL, fillcolor="rgba(20,145,155,0.18)", hovertemplate="%{x|%b %Y}: %{y:.0f}<extra></extra>")
        style(line, 400, "Average AQI by month", legend=False)
        line.update_layout(yaxis_title="Average AQI", xaxis_title=None)
        show(line)

    order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    pivot = f.pivot_table(index="City", columns="Month_Name", values="AQI_Capped", aggfunc="mean")
    pivot = pivot[[m for m in order if m in pivot.columns]]
    heat = px.imshow(pivot, color_continuous_scale=AQI_SCALE, aspect="auto", zmin=0, zmax=450,
                     labels=dict(color="AQI"))
    style(heat, max(420, 24 * len(pivot) + 120), "Average AQI by city and month", legend=False)
    heat.update_layout(coloraxis_colorbar=dict(thickness=12), xaxis_title=None, yaxis_title=None)
    show(heat)
    st.caption("2020 contains January to July only, so partial-year values should be read with care.")

# ======================================================================
#  Tab 3: Pollutants
# ======================================================================
with tabs[2]:
    a, b = st.columns(2)
    with a:
        corr = f[POLLUTANTS + ["AQI"]].corr()["AQI"].drop("AQI").sort_values()
        cb = px.bar(corr.reset_index(), x="AQI", y="index", orientation="h", color="AQI",
                    color_continuous_scale=[[0, "#9FD3D6"], [1, "#0B3C5D"]], range_color=[0, 1])
        cb.update_traces(hovertemplate="%{y}: r = %{x:.2f}<extra></extra>")
        style(cb, 430, "How strongly each pollutant tracks AQI", legend=False)
        cb.update_layout(coloraxis_showscale=False, yaxis_title=None, xaxis_title="Correlation (r)")
        show(cb)
    with b:
        pol = st.selectbox("Choose a pollutant to compare with AQI", POLLUTANTS, index=0)
        sample = f.sample(min(len(f), 4000), random_state=1)
        sc = px.scatter(sample, x=pol, y="AQI_Capped", color="Season", opacity=0.55,
                        category_orders={"Season": SEASONS}, color_discrete_map=SEASON_COLORS)
        style(sc, 370, f"{pol} against AQI (sample of days)")
        sc.update_layout(yaxis_title="AQI (capped)")
        show(sc)
    st.caption("Correlation shows that two things move together. It does not prove that one causes the other.")

# ======================================================================
#  Tab 4: Lockdown
# ======================================================================
cmp_ = pd.DataFrame()
with tabs[3]:
    st.markdown("Compares **25 March to 31 May** in 2019 and 2020 for the same cities. "
                "Cities without data in both years are left out.")
    base = df[df["City"].isin(cities)]

    def window(year):
        return base[(base["Date"] >= f"{year}-03-25") & (base["Date"] <= f"{year}-05-31")]

    w19 = window(2019).groupby("City")["AQI_Capped"].mean()
    w20 = window(2020).groupby("City")["AQI_Capped"].mean()
    cmp_ = pd.concat([w19, w20], axis=1, keys=["2019", "2020"]).dropna()
    if cmp_.empty:
        st.info("No selected city has data for both periods.")
    else:
        cmp_["Change %"] = (cmp_["2020"] - cmp_["2019"]) / cmp_["2019"] * 100
        k1, k2, k3 = st.columns(3)
        k1.markdown(kpi("Cities compared", f"{len(cmp_)}", "with data in both years", SKY), unsafe_allow_html=True)
        k2.markdown(kpi("Average AQI", f"{cmp_['2019'].mean():.0f} to {cmp_['2020'].mean():.0f}", "2019 compared with 2020", "#F28C28"),
                    unsafe_allow_html=True)
        k3.markdown(kpi("Average change", f"{cmp_['Change %'].mean():.1f}%", "negative means cleaner air", "#2E9E5B"),
                    unsafe_allow_html=True)
        st.write("")
        long = cmp_[["2019", "2020"]].reset_index().melt(id_vars="City", var_name="Year", value_name="AQI")
        gb = px.bar(long, x="City", y="AQI", color="Year", barmode="group",
                    color_discrete_map={"2019": "#D9411E", "2020": "#2F80ED"})
        style(gb, 420, "Average AQI in the lockdown window, 2019 against 2020")
        gb.update_layout(xaxis_title=None, yaxis_title="Average AQI")
        show(gb)
        ch = cmp_["Change %"].sort_values().reset_index()
        ch.columns = ["City", "Change %"]
        cc = px.bar(ch, x="Change %", y="City", orientation="h", color="Change %",
                    color_continuous_scale=[[0, "#2E9E5B"], [0.5, "#F4C430"], [1, "#D9411E"]])
        cc.update_traces(hovertemplate="%{y}: %{x:.1f}%<extra></extra>")
        style(cc, max(380, 22 * len(ch) + 100), "Change in AQI by city (%)", legend=False)
        cc.update_layout(coloraxis_showscale=False, yaxis_title=None, yaxis=dict(autorange="reversed"))
        show(cc)
        with st.expander("See the full comparison table"):
            show_table(cmp_.sort_values("Change %").round(1))

# ======================================================================
#  Tab 5: Insights (auto-generated from the current filters)
# ======================================================================
with tabs[4]:
    st.markdown('<div class="section">What the data says (updates with your filters)</div>', unsafe_allow_html=True)
    cards = []
    sm = f.groupby("Season")["AQI_Capped"].mean()
    if "Winter" in sm.index and "Monsoon" in sm.index:
        diff = (sm["Winter"] / sm["Monsoon"] - 1) * 100
        cards.append(("Seasonality", f"Winter air is {diff:.0f}% more polluted than monsoon air",
                      f"Average AQI is {sm['Winter']:.0f} in winter and {sm['Monsoon']:.0f} in the monsoon. "
                      "Alerts and emission controls should start before October.", SEASON_COLORS["Winter"]))
    cards.append(("Hotspot", f"{worst_city} is the most polluted city in view",
                  f"Its average AQI is {ranked.max():.0f}, compared with {ranked.min():.0f} in {best_city}. "
                  f"Across all cities in view, {f['Is_Unhealthy'].mean() * 100:.0f}% of days were Poor or worse.", "#D9411E"))
    if len(f) > 50:
        cr = f[POLLUTANTS + ["AQI"]].corr()["AQI"].drop("AQI").sort_values(ascending=False)
        cards.append(("Pollutants", f"{cr.index[0]} and {cr.index[1]} track AQI most closely",
                      f"Correlation with AQI is {cr.iloc[0]:.2f} for {cr.index[0]} and {cr.iloc[1]:.2f} for {cr.index[1]}. "
                      f"{cr.index[-1]} is the least related ({cr.iloc[-1]:.2f}).", TEAL))
    mo = f.groupby("Month_Name")["AQI_Capped"].mean()
    cards.append(("Worst month", f"{mo.idxmax()} has the highest average AQI",
                  f"{mo.idxmax()} averages {mo.max():.0f}, while {mo.idxmin()} is the cleanest month at {mo.min():.0f}.", "#F28C28"))
    if not cmp_.empty:
        cards.append(("COVID-19 lockdown", f"AQI changed by {cmp_['Change %'].mean():.0f}% during the lockdown",
                      f"Across {len(cmp_)} cities, the average AQI went from {cmp_['2019'].mean():.0f} (2019) "
                      f"to {cmp_['2020'].mean():.0f} (2020) over the same weeks, showing how much traffic and industry contribute.", "#2E9E5B"))
    left, right = st.columns(2)
    for i, (n_, h_, b_, col_) in enumerate(cards):
        (left if i % 2 == 0 else right).markdown(insight(n_, h_, b_, col_), unsafe_allow_html=True)

    st.markdown('<div class="section">Recommended actions</div>', unsafe_allow_html=True)
    r1, r2 = st.columns(2)
    r1.markdown(insight("Action 1", "Prepare before winter",
                        "Start emission controls and public health alerts before October, when AQI begins to climb.", SKY), unsafe_allow_html=True)
    r2.markdown(insight("Action 2", "Focus on the hotspots",
                        "Give priority for monitoring and intervention to the cities with the highest average AQI.", "#9B59B6"), unsafe_allow_html=True)
    r1.markdown(insight("Action 3", "Target particulates and combustion",
                        "PM2.5 and CO follow AQI most closely, so vehicles, industry and burning are the main sources to tackle.", TEAL), unsafe_allow_html=True)
    r2.markdown(insight("Action 4", "Learn from the lockdown",
                        "Cleaner air during reduced traffic and industry shows that policy on transport and emissions can work quickly.", "#2E9E5B"), unsafe_allow_html=True)

# ======================================================================
#  Tab 6: About
# ======================================================================
with tabs[5]:
    a, b = st.columns([1.3, 1])
    with a:
        st.markdown(insight("Project", PROJECT_TITLE, PROJECT_SUBTITLE, NAVY), unsafe_allow_html=True)
        st.markdown(insight("Dataset", "Air Quality Data in India (2015 - 2020)",
                            "Kaggle dataset by Vopani. Daily city-level readings of PM2.5, PM10, NO, NO2, NOx, NH3, CO, SO2, O3 and "
                            "Benzene, with the AQI, for 26 cities from January 2015 to July 2020.", TEAL), unsafe_allow_html=True)
        st.markdown(insight("Method", "From raw data to dashboard",
                            "Cleaning (dropped Xylene and Toluene, removed rows without AQI, filled gaps with city-and-month medians), "
                            "feature engineering (season, region, lockdown period, unhealthy-day flag), exploratory analysis, "
                            "hypothesis tests (Welch and paired t-tests) and this dashboard. AQI is capped at 500, the top of the official scale.",
                            SKY), unsafe_allow_html=True)
    with b:
        st.markdown(insight("Team", TEAM, f"{COURSE}<br>{UNIVERSITY}", "#9B59B6"), unsafe_allow_html=True)
        st.markdown(insight("Tools", "Python, Pandas, Plotly and Streamlit",
                            "Analysis in Google Colab. Dashboard built with Streamlit.", "#F28C28"), unsafe_allow_html=True)
    with st.expander("View and download the filtered data"):
        show_table(f.head(500))
        st.download_button("Download filtered data (CSV)", f.to_csv(index=False).encode("utf-8"),
                           "filtered_air_quality.csv", "text/csv")

st.markdown(f'<div class="footer">{PROJECT_TITLE} &nbsp;|&nbsp; {COURSE} &nbsp;|&nbsp; {UNIVERSITY}</div>', unsafe_allow_html=True)