from pathlib import Path
from string import Template
import io
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="6G Smart Factory Analytics", page_icon="🏭", layout="wide")

PALETTES = {
    "light": dict(bg="#ffffff", text="#1f2937", side="#f3f4f6", card="#f9fafb", border="#e5e7eb",
                  muted="#6b7280", strong="#111827", sub="#4b5563", accent="#2563eb",
                  plot="plotly_white", grid="rgba(148,163,184,.30)"),
    "dark":  dict(bg="#111827", text="#e5e7eb", side="#0f172a", card="#1a2332", border="#2b3648",
                  muted="#9ca3af", strong="#f9fafb", sub="#cbd5e1", accent="#60a5fa",
                  plot="plotly_dark", grid="rgba(148,163,184,.18)"),
}

def current_theme():
    """Follow the Streamlit theme the user picked (Settings > Light / Dark / System)."""
    try:
        t = st.context.theme.type
    except Exception:
        t = None
    if t not in PALETTES:
        t = st.get_option("theme.base")
    return t if t in PALETTES else "light"

THEME = current_theme()
P = PALETTES[THEME]

st.markdown(Template("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
.stApp{background:$bg;color:$text}
[data-testid="stHeader"]{background:$bg}
.block-container{padding-top:1.4rem;max-width:1600px}
[data-testid="stSidebar"]{background:$side;border-right:1px solid $border}
[data-testid="stSidebar"] *{color:$text}
[data-testid="stMetric"]{background:$card;border:1px solid $border;padding:14px;border-radius:14px}
[data-testid="stMetricLabel"]{color:$muted!important}[data-testid="stMetricValue"]{color:$strong!important}
.hero{padding:25px 28px;border:1px solid $border;border-radius:18px;background:$card;margin-bottom:18px}
.hero h1{font-family:'Space Grotesk';font-size:2.25rem;margin:0;color:$strong}
.hero p{color:$sub;margin:.5rem 0 0}.eyebrow{color:$accent;font-size:.72rem;font-weight:800;letter-spacing:2px}
h1,h2,h3{font-family:'Space Grotesk';color:$strong}.small{color:$muted;font-size:.82rem}
div[data-testid="stPlotlyChart"]{background:$card;border:1px solid $border;border-radius:14px;padding:6px}
</style>
""").substitute(P), unsafe_allow_html=True)

ROOT = Path(__file__).resolve().parent
CANDIDATES = [
    ROOT/"processing"/"outputs"/"manufacturing_cleaned.csv",
    ROOT/"processing"/"Thales_Group_Manufacturing.csv",
    ROOT/"Thales_Group_Manufacturing.csv",
    ROOT/"Manufacturing_Cleaned_Dataset.csv",
    ROOT/"data"/"Thales_Group_Manufacturing.csv",
]
ALIASES = {
    "Date":["date"], "Timestamp":["time","timestamp"],
    "Machine_ID":["machine id","machine_id","machine"],
    "Operation_Mode":["operation mode","operation_mode","mode"],
    "Network_Latency_ms":["network latency (ms)","latency_ms","latency"],
    "Packet_Loss_%":["packet loss (%)","packet_loss","packet loss"],
    "Production_Speed_units_per_hr":["production speed","production_speed","speed"],
    "Quality_Control_Defect_Rate_%":["defect rate (%)","defect_rate","defect_rate_%"],
    "Error_Rate_%":["error rate (%)","error_rate"],
    "Efficiency_Status":["efficiency status","efficiency_class","efficiency"],
    "Temperature_C":["temperature (c)","temperature"],
    "Vibration_Hz":["vibration (hz)","vibration"],
    "Power_Consumption_kW":["power consumption (kw)","power_consumption"],
}

def standardize(df):
    df=df.copy()
    lookup={str(c).strip().lower():c for c in df.columns}
    ren={}
    for canonical, aliases in ALIASES.items():
        for alias in [canonical,*aliases]:
            if alias.lower() in lookup:
                ren[lookup[alias.lower()]]=canonical
                break
    return df.rename(columns=ren)

def prepare(raw):
    d=standardize(raw)
    required=["Machine_ID","Operation_Mode","Network_Latency_ms","Packet_Loss_%","Production_Speed_units_per_hr"]
    missing=[c for c in required if c not in d]
    if missing: raise ValueError("Required columns missing: "+", ".join(missing))
    nums=["Network_Latency_ms","Packet_Loss_%","Production_Speed_units_per_hr",
          "Quality_Control_Defect_Rate_%","Error_Rate_%","Temperature_C","Vibration_Hz","Power_Consumption_kW"]
    for c in nums:
        if c in d: d[c]=pd.to_numeric(d[c],errors="coerce").replace([np.inf,-np.inf],np.nan)
    if "Date" in d:
        date=pd.to_datetime(d["Date"],errors="coerce",dayfirst=True)
        if "Timestamp" in d:
            tm=pd.to_datetime(d["Timestamp"].astype(str),format="%H:%M:%S",errors="coerce")
            if tm.isna().all(): tm=pd.to_datetime(d["Timestamp"],errors="coerce")
            d["Datetime"]=pd.to_datetime(date.dt.strftime("%Y-%m-%d")+" "+tm.dt.strftime("%H:%M:%S"),errors="coerce")
        else: d["Datetime"]=date
    elif "Timestamp" in d: d["Datetime"]=pd.to_datetime(d["Timestamp"],errors="coerce",dayfirst=True)
    else: d["Datetime"]=pd.NaT
    d=d.drop_duplicates().dropna(subset=required).copy()
    for c in nums:
        if c in d and d[c].isna().any():
            med=d[c].median()
            d[c]=d[c].fillna(0 if pd.isna(med) else med)
    d["Machine_ID"]=d["Machine_ID"].astype(str)
    d["Operation_Mode"]=d["Operation_Mode"].astype(str)
    if "Efficiency_Status" not in d: d["Efficiency_Status"]="Not available"
    d["Efficiency_Status"]=d["Efficiency_Status"].fillna("Unknown").astype(str)
    lm=max(float(d["Network_Latency_ms"].max()),1e-12)
    pm=max(float(d["Packet_Loss_%"].max()),1e-12)
    d["Network_Quality_Index"]=((1-d["Network_Latency_ms"]/lm).clip(0,1)+(1-d["Packet_Loss_%"]/pm).clip(0,1))*50
    q1,q2=d["Network_Quality_Index"].quantile([1/3,2/3])
    d["Network_Quality_Band"]=pd.cut(d["Network_Quality_Index"],[-np.inf,q1,q2,np.inf],
                                      labels=["Low","Medium","High"],include_lowest=True).astype(str)
    return d.sort_values("Datetime",na_position="last").reset_index(drop=True)

@st.cache_data(show_spinner="Loading manufacturing data...")
def read_path(path): return prepare(pd.read_csv(path))
@st.cache_data(show_spinner="Reading uploaded CSV...")
def read_upload(blob): return prepare(pd.read_csv(io.BytesIO(blob)))

def get_data():
    up=st.sidebar.file_uploader("Upload manufacturing CSV",type="csv")
    if up: return read_upload(up.getvalue())
    for p in CANDIDATES:
        if p.exists(): return read_path(str(p))
    st.error("CSV not found. Upload it above or place it in one of these locations:")
    for p in CANDIDATES: st.code(str(p))
    st.stop()

def stability(d):
    if d.empty:return np.nan
    lat=d["Network_Latency_ms"].clip(lower=0); loss=d["Packet_Loss_%"].clip(lower=0)
    lmax=max(float(lat.max()),1e-12); pmax=max(float(loss.max()),1e-12)
    return float((((1-lat/lmax).clip(0,1)+(1-loss/pmax).clip(0,1))*50).mean())

def filtered_data(d):
    st.sidebar.markdown("---")
    st.sidebar.subheader("Interactive filters")
    machines=sorted(d.Machine_ID.unique())
    modes=sorted(d.Operation_Mode.unique())
    qualities=["Low","Medium","High"]
    eff=sorted(d.Efficiency_Status.unique())
    sm=st.sidebar.multiselect("Machine ID",machines,default=machines)
    so=st.sidebar.multiselect("Operation mode",modes,default=modes)
    sq=st.sidebar.multiselect("Network quality",qualities,default=qualities)
    se=st.sidebar.multiselect("Efficiency class",eff,default=eff)
    x=d[d.Machine_ID.isin(sm)&d.Operation_Mode.isin(so)&d.Network_Quality_Band.isin(sq)&d.Efficiency_Status.isin(se)].copy()
    if d.Datetime.notna().any() and x.Datetime.notna().any():
        lo=x.Datetime.min().date(); hi=x.Datetime.max().date()
        dates=st.sidebar.date_input("Time window",value=(lo,hi),min_value=d.Datetime.min().date(),max_value=d.Datetime.max().date())
        if isinstance(dates,tuple) and len(dates)==2:
            x=x[x.Datetime.dt.date.between(dates[0],dates[1])]
    st.sidebar.caption(f"{len(x):,} / {len(d):,} records selected")
    return x

def layout(fig,height=390):
    fig.update_layout(template=P["plot"],height=height,paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",font=dict(color=P["text"],family="DM Sans"),
        margin=dict(l=15,r=15,t=55,b=15),title_font=dict(size=16,color=P["strong"]))
    fig.update_xaxes(showgrid=False);fig.update_yaxes(gridcolor=P["grid"])
    return fig

def metrics(d):
    cols=st.columns(5)
    vals=[("Records",f"{len(d):,}"),("Avg latency",f"{d.Network_Latency_ms.mean():.2f} ms"),
          ("Packet loss",f"{d['Packet_Loss_%'].mean():.3f}%"),
          ("Production speed",f"{d.Production_Speed_units_per_hr.mean():.2f} units/hr"),
          ("Stability index",f"{stability(d):.1f}/100")]
    for c,(label,value) in zip(cols,vals): c.metric(label,value)

def network_overview(d):
    st.header("Network Performance Overview")
    st.caption("Latency, packet-loss trends and network stability scorecards.")
    metrics(d)
    if d.Datetime.notna().any():
        t=d.dropna(subset=["Datetime"]).set_index("Datetime").resample("1h").agg(
            Latency=("Network_Latency_ms","mean"),Packet_Loss=("Packet_Loss_%","mean")).reset_index()
        fig=go.Figure()
        fig.add_trace(go.Scatter(x=t.Datetime,y=t.Latency,name="Latency (ms)",line=dict(color="#22D3EE",width=2.5)))
        fig.update_layout(title="Network latency trend",yaxis_title="Latency (ms)")
        st.plotly_chart(layout(fig),use_container_width=True)
        fig=px.area(t,x="Datetime",y="Packet_Loss",title="Packet-loss trend",color_discrete_sequence=["#FBBF24"])
    else:
        fig=px.histogram(d,x="Network_Latency_ms",nbins=35,title="Latency distribution")
    st.plotly_chart(layout(fig),use_container_width=True)
    a,b=st.columns(2)
    mix=d.Network_Quality_Band.value_counts().reindex(["Low","Medium","High"],fill_value=0).rename_axis("Quality").reset_index(name="Records")
    a.plotly_chart(layout(px.pie(mix,names="Quality",values="Records",hole=.6,title="Network quality mix",
        color="Quality",color_discrete_map={"Low":"#FB7185","Medium":"#FBBF24","High":"#34D399"}),340),use_container_width=True)
    m=d.groupby("Machine_ID",as_index=False).agg(Latency=("Network_Latency_ms","mean"),Loss=("Packet_Loss_%","mean")).nlargest(15,"Latency")
    b.plotly_chart(layout(px.bar(m,x="Machine_ID",y="Latency",color="Loss",title="Highest-latency machines",color_continuous_scale="Turbo"),340),use_container_width=True)
    x,y,z=st.columns(3)
    x.metric("Network Stability Index",f"{stability(d):.2f}/100")
    y.metric("Latency standard deviation",f"{d.Network_Latency_ms.std():.2f} ms")
    z.metric("Latency P95",f"{d.Network_Latency_ms.quantile(.95):.2f} ms")
    st.info("Stability is a dataset-relative inverse-penalty score, not an official 6G standard or SLA.")

def efficiency_dashboard(d):
    st.header("Network vs Efficiency Dashboard")
    st.caption("Efficiency composition by network quality and latency-efficiency relationships.")
    metrics(d)
    a,b=st.columns(2)
    count=d.groupby(["Network_Quality_Band","Efficiency_Status"],observed=False).size().reset_index(name="Records")
    a.plotly_chart(layout(px.bar(count,x="Network_Quality_Band",y="Records",color="Efficiency_Status",barmode="stack",
        title="Efficiency distribution by network quality")),use_container_width=True)
    b.plotly_chart(layout(px.box(d,x="Efficiency_Status",y="Production_Speed_units_per_hr",color="Efficiency_Status",
        title="Production speed by efficiency class")),use_container_width=True)
    sample=d.sample(min(10000,len(d)),random_state=42)
    fig=px.scatter(sample,x="Network_Latency_ms",y="Production_Speed_units_per_hr",color="Efficiency_Status",
        symbol="Operation_Mode",hover_data=["Machine_ID","Packet_Loss_%","Network_Quality_Band"],
        opacity=.7,title="Latency-efficiency scatter plot")
    st.plotly_chart(layout(fig,470),use_container_width=True)
    st.subheader("Efficiency composition (%)")
    st.dataframe((pd.crosstab(d.Network_Quality_Band,d.Efficiency_Status,normalize="index")*100).round(2),use_container_width=True)
    st.caption("Correlations are descriptive associations and do not demonstrate causality.")

def quality_panel(d):
    st.header("Quality & Error Impact Panel")
    st.caption("Error rate vs packet loss and defect-rate changes under network conditions.")
    if "Error_Rate_%" not in d or "Quality_Control_Defect_Rate_%" not in d:
        st.warning("The CSV must contain Error_Rate_% and Quality_Control_Defect_Rate_% for this panel.")
        return
    a,b,c=st.columns(3)
    a.metric("Average error rate",f"{d['Error_Rate_%'].mean():.3f}%")
    b.metric("Average defect rate",f"{d['Quality_Control_Defect_Rate_%'].mean():.3f}%")
    c.metric("Packet-loss P90",f"{d['Packet_Loss_%'].quantile(.90):.3f}%")
    sample=d.sample(min(10000,len(d)),random_state=9)
    x,y=st.columns(2)
    x.plotly_chart(layout(px.scatter(sample,x="Packet_Loss_%",y="Error_Rate_%",color="Operation_Mode",
        trendline="ols",opacity=.65,title="Error rate vs packet loss")),use_container_width=True)
    y.plotly_chart(layout(px.scatter(sample,x="Packet_Loss_%",y="Quality_Control_Defect_Rate_%",
        color="Network_Quality_Band",trendline="ols",opacity=.65,title="Defect rate vs packet loss",
        color_discrete_map={"Low":"#FB7185","Medium":"#FBBF24","High":"#34D399"})),use_container_width=True)
    q1,q2=d["Packet_Loss_%"].quantile([1/3,2/3])
    w=d.copy()
    w["Packet_Loss_Zone"]=pd.cut(w["Packet_Loss_%"],[-np.inf,q1,q2,np.inf],
        labels=["Lower loss","Moderate loss","Higher loss"],include_lowest=True)
    summary=w.groupby("Packet_Loss_Zone",observed=False).agg(Records=("Machine_ID","size"),
        Mean_Loss=("Packet_Loss_%","mean"),Mean_Error=("Error_Rate_%","mean"),
        Mean_Defect=("Quality_Control_Defect_Rate_%","mean"),
        Mean_Speed=("Production_Speed_units_per_hr","mean")).reset_index()
    st.subheader("Outcomes across packet-loss risk zones")
    st.dataframe(summary.round(4),use_container_width=True)
    st.plotly_chart(layout(px.bar(summary,x="Packet_Loss_Zone",y=["Mean_Error","Mean_Defect"],barmode="group",
        title="Error and defect rates by packet-loss zone"),360),use_container_width=True)
    st.info("Risk zones are relative tertiles of the selected dataset, not universal communication thresholds.")

def optimization(d):
    st.header("6G Optimization Insights")
    st.caption("Empirical latency tolerance benchmarks and packet-loss risk zones.")
    lp=d.Network_Latency_ms.quantile([.5,.9,.95,.99])
    pp=d["Packet_Loss_%"].quantile([.5,.9,.95])
    cols=st.columns(4)
    for c,(label,val) in zip(cols,[("Latency P50",lp.iloc[0]),("Latency P90",lp.iloc[1]),("Latency P95",lp.iloc[2]),("Latency P99",lp.iloc[3])]):
        c.metric(label,f"{val:.2f} ms")
    a,b=st.columns(2)
    fig=px.ecdf(d,x="Network_Latency_ms",title="Empirical latency distribution (ECDF)")
    fig.add_vline(x=lp.iloc[2],line_dash="dash",line_color="#FBBF24",annotation_text="P95")
    a.plotly_chart(layout(fig),use_container_width=True)
    fig=px.histogram(d,x="Packet_Loss_%",nbins=40,marginal="box",title="Packet-loss distribution")
    fig.add_vline(x=pp.iloc[1],line_dash="dash",line_color="#FB7185",annotation_text="P90")
    b.plotly_chart(layout(fig),use_container_width=True)
    work=d.copy()
    work["Latency_Band"]=pd.qcut(work.Network_Latency_ms.rank(method="first"),q=min(10,max(2,work.Network_Latency_ms.nunique())),duplicates="drop")
    prof=work.groupby("Latency_Band",observed=False).agg(Latency=("Network_Latency_ms","median"),
        Speed=("Production_Speed_units_per_hr","mean")).reset_index()
    fig=px.line(prof,x="Latency",y="Speed",markers=True,title="Production speed across empirical latency bands")
    st.plotly_chart(layout(fig,390),use_container_width=True)
    bench=pd.DataFrame({"Benchmark":["Latency P50","Latency P90","Latency P95","Latency P99","Packet loss P50","Packet loss P90","Packet loss P95"],
        "Observed value":[*lp.values,*pp.values],"Unit":["ms"]*4+["%"]*3})
    st.subheader("Latency tolerance & packet-loss benchmarks")
    st.dataframe(bench.round(4),use_container_width=True)
    st.info("These are dataset-derived reference points, not official 6G guarantees. Validate operational limits against application requirements and controlled experiments.")
    st.subheader("Explore a candidate latency ceiling")
    ceiling=st.slider("Latency ceiling (ms)",float(d.Network_Latency_ms.min()),float(max(d.Network_Latency_ms.max(),d.Network_Latency_ms.min()+.01)),float(lp.iloc[2]))
    inside=d[d.Network_Latency_ms<=ceiling]; outside=d[d.Network_Latency_ms>ceiling]
    u,v,w=st.columns(3)
    u.metric("Records within ceiling",f"{len(inside):,}")
    v.metric("Share within ceiling",f"{len(inside)/len(d)*100:.1f}%")
    diff=inside.Production_Speed_units_per_hr.mean()-outside.Production_Speed_units_per_hr.mean() if len(outside) else np.nan
    w.metric("Speed difference (within vs above)",f"{diff:.2f} units/hr" if pd.notna(diff) else "—")

def main():
    st.sidebar.markdown("## 🏭 6G SMART FACTORY")
    st.sidebar.caption("NETWORK INTELLIGENCE PLATFORM")

    # Navigation is intentionally placed at the top of the sidebar.
    pages=["Network Performance Overview","Network vs Efficiency Dashboard","Quality & Error Impact Panel","6G Optimization Insights"]
    page=st.sidebar.radio("DASHBOARD MODULES",pages)
    st.sidebar.markdown("---")

    try: raw=get_data()
    except Exception as e:
        st.error(f"Dataset loading failed: {e}")
        st.stop()
    d=filtered_data(raw)
    if d.empty:
        st.warning("No data matches these filters. Change the sidebar selections.")
        st.stop()
    st.markdown("""<div class="hero"><div class="eyebrow">Industrial intelligence • Network QoS • Smart manufacturing</div>
    <h1>6G Network Performance &<br>Manufacturing Efficiency</h1>
    <p>Explore how communication reliability aligns with production throughput, quality and operational efficiency.</p></div>""",unsafe_allow_html=True)
    if page==pages[0]: network_overview(d)
    elif page==pages[1]: efficiency_dashboard(d)
    elif page==pages[2]: quality_panel(d)
    else: optimization(d)
    st.markdown("---")
    st.download_button("⬇ Download filtered data",d.to_csv(index=False).encode("utf-8"),
        "filtered_6g_manufacturing_data.csv","text/csv")
    st.markdown('<p class="small">6G Smart Factory Analytics • Research and decision-support dashboard</p>',unsafe_allow_html=True)

if __name__=="__main__": main()