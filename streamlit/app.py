from pathlib import Path
from io import BytesIO
import base64
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / 'data' / 'HDFCBANK_raw.csv'
NAVY, BLUE, TEAL, GOLD, RED, GREEN = '#F4F7FC', '#2563EB', '#0F9D8A', '#D97706', '#DC4455', '#16845B'
PLOT_BG, PAPER_BG, GRID, TEXT = '#FFFFFF', '#F4F7FC', '#D9E2EF', '#243247'
PALETTE = [BLUE, TEAL, GOLD, '#7C3AED', RED, '#0891B2', '#64748B']

st.set_page_config(page_title='HDFC Bank | Market Intelligence', page_icon='📈', layout='wide', initial_sidebar_state='expanded')
HEADER_IMAGE = ROOT / 'assets' / 'hdfcbank_header.png'
HEADER_B64 = base64.b64encode(HEADER_IMAGE.read_bytes()).decode('ascii') if HEADER_IMAGE.exists() else ''
st.markdown(f'''<style>
:root {{ color-scheme: light; }}
.stApp {{ background:linear-gradient(135deg,#F4F7FC 0%,#EEF4FF 52%,#F8FAFC 100%); color:#243247; }}
.block-container {{ padding-top:.85rem; padding-bottom:2.5rem; max-width:1900px; }}

/* Top Streamlit header bar (Deploy / 3-dots menu) */
header[data-testid="stHeader"],
[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"] {{
    background: linear-gradient(90deg, #0C234F 0%, #1748A0 55%, #0F9D8A 100%) !important;
    color: #FFFFFF !important;
}}
header[data-testid="stHeader"] *,
[data-testid="stHeader"] * {{
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
}}

/* Sidebar background + force readable text everywhere */
section[data-testid="stSidebar"],
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div {{
    background: linear-gradient(180deg, #E8EFFA 0%, #DCE6F7 100%) !important;
    border-right: 1px solid #C6D5EC !important;
}}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] .stCaption,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{
    color: #0F172A !important;
    opacity: 1 !important;
}}
section[data-testid="stSidebar"] [data-testid="stFileUploader"] {{
    background: #FFFFFF !important;
    border: 1px dashed #9FB4D6 !important;
    border-radius: 14px !important;
    padding: 8px !important;
}}
section[data-testid="stSidebar"] [data-testid="stFileUploader"] small,
section[data-testid="stSidebar"] [data-testid="stFileUploader"] span,
section[data-testid="stSidebar"] [data-testid="stFileUploader"] button {{
    color: #0F172A !important;
}}
section[data-testid="stSidebar"] [data-baseweb="select"] > div,
section[data-testid="stSidebar"] [data-testid="stDateInput"] input {{
    background: #FFFFFF !important;
    color: #0F172A !important;
    border-color: #C7D4E6 !important;
}}
section[data-testid="stSidebar"] [data-baseweb="tag"] {{
    background: #DBEAFE !important;
    border: 1px solid #93B8F7 !important;
}}
section[data-testid="stSidebar"] [data-baseweb="tag"] span {{
    color: #1D4ED8 !important;
}}

.hero {{ position:relative; overflow:hidden; min-height:165px; display:flex; flex-direction:column; justify-content:center; background:linear-gradient(90deg,rgba(12,35,79,.96) 0%,rgba(20,59,115,.86) 42%,rgba(20,59,115,.20) 100%), url("data:image/png;base64,{HEADER_B64}") right center/cover no-repeat; padding:27px 32px; border:1px solid rgba(37,99,235,.25); border-radius:22px; color:#FFFFFF; box-shadow:0 12px 30px rgba(38,72,126,.14),inset 0 1px 0 rgba(255,255,255,.18); margin-bottom:17px; }}
.hero:after {{ content:'📈  🏦  ✦  📊'; position:absolute; right:20px; bottom:12px; color:rgba(255,255,255,.92); font-size:1.05rem; letter-spacing:9px; text-shadow:0 2px 12px rgba(8,25,60,.4); }}
.hero .eyebrow {{ color:#BDEBFF; font-size:.76rem; font-weight:800; letter-spacing:2px; text-transform:uppercase; margin-bottom:8px; }}
.hero h1 {{ color:#FFFFFF; font-size:2.25rem; margin:0 0 7px 0; letter-spacing:-.8px; text-shadow:0 2px 15px rgba(0,0,0,.2); }}
.hero p {{ color:#F0F6FF; margin:0; font-size:.98rem; max-width:850px; }}
.section-title {{ font-size:1.08rem; font-weight:800; color:#1F3556; padding:10px 14px; margin:10px 0 4px; border-left:4px solid {TEAL}; border-radius:0 10px 10px 0; background:linear-gradient(90deg,#E2F7F2,#EAF1FF 70%,transparent); }}
.section-note {{ color:#52647D; font-size:.84rem; margin:0 0 10px 15px; }}
[data-testid="stMetric"] {{ background:linear-gradient(145deg,#FFFFFF,#F7FAFF); border:1px solid #D7E2F0; border-radius:16px; padding:15px 16px; box-shadow:0 6px 18px rgba(37,70,120,.07),inset 0 1px 0 #FFFFFF; min-height:112px; }}
[data-testid="stMetricLabel"] p {{ color:#52647D !important; font-size:.84rem !important; font-weight:650 !important; }}
[data-testid="stMetricValue"] {{ color:#172B4D !important; font-weight:800 !important; }}
[data-testid="stMetricDelta"] {{ font-weight:750 !important; }}
[data-testid="stTabs"] [role="tablist"] {{ gap:7px; padding:7px; border:1px solid #D8E3F3; background:#FFFFFF; border-radius:14px; box-shadow:0 4px 14px rgba(37,70,120,.05); }}
[data-testid="stTabs"] button[role="tab"] {{ border-radius:10px; padding:10px 13px; color:#52647D; font-weight:700; }}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{ color:#1748A0; background:linear-gradient(120deg,#DFF7F1,#E5EDFF); border:1px solid #B9D9F5; }}
[data-testid="stPlotlyChart"] {{ background:#FFFFFF; border:1px solid #D8E3F3; border-radius:16px; padding:7px 7px 0; box-shadow:0 6px 20px rgba(37,70,120,.06); }}
[data-testid="stSelectbox"], [data-testid="stDateInput"], [data-testid="stMultiSelect"], [data-testid="stFileUploader"] {{ background:rgba(255,255,255,.9); border-radius:12px; }}
[data-testid="stSelectbox"] label, [data-testid="stDateInput"] label, [data-testid="stMultiSelect"] label, [data-testid="stFileUploader"] label {{ color:#0F172A !important; }}
[data-baseweb="select"] > div, [data-testid="stDateInput"] input {{ background:#FFFFFF !important; border-color:#C7D4E6 !important; color:#0F172A !important; }}
[data-baseweb="tag"] {{ background:#DBEAFE !important; border:1px solid #93B8F7 !important; }}
[data-baseweb="tag"] span {{ color:#1D4ED8 !important; }}
div.stButton>button, div.stDownloadButton>button {{ border-radius:11px; border:1px solid #B8CEF0; background:linear-gradient(120deg,#2563EB,#0F9D8A); color:#FFFFFF; font-weight:750; transition:all .18s ease; }}
div.stButton>button:hover,div.stDownloadButton>button:hover {{ border-color:#0F9D8A; color:#FFFFFF; box-shadow:0 5px 15px rgba(15,157,138,.18); transform:translateY(-1px); }}
[data-testid="stDataFrame"], [data-testid="stTable"] {{ border:1px solid #D8E3F3; border-radius:14px; overflow:hidden; }}
[data-testid="stAlert"] {{ border-radius:14px; }}
.small-muted {{ color:#52647D; font-size:.84rem; }}
hr {{ border-color:#D8E3F3; }}
@media (max-width: 900px) {{ .hero {{ padding:22px 18px; min-height:145px; }} .hero h1 {{ font-size:1.65rem; }} .hero p {{ max-width:95%; }} }}
</style>''', unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def load_data(uploaded_bytes=None):
    df = pd.read_csv(BytesIO(uploaded_bytes)) if uploaded_bytes is not None else pd.read_csv(DEFAULT_DATA)
    mapping = {'date':'Date','datetime':'Date','timestamp':'Date','open':'Open','high':'High','low':'Low','close':'Close','volume':'Volume'}
    ren = {}
    for c in df.columns:
        key = str(c).strip().lower().replace(' ', '_')
        if key in mapping: ren[c] = mapping[key]
    df = df.rename(columns=ren).drop(columns=[c for c in df.columns if str(c).lower().startswith('unnamed')], errors='ignore')
    required = ['Date','Open','High','Low','Close','Volume']
    missing = [c for c in required if c not in df.columns]
    if missing: raise ValueError('CSV is missing required columns: ' + ', '.join(missing))
    df = df[required].copy()
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce', utc=True).dt.tz_convert('Asia/Kolkata').dt.tz_localize(None)
    for c in required[1:]: df[c] = pd.to_numeric(df[c], errors='coerce')
    audit = {'rows_in':len(df), 'missing_rows':int(df[required].isna().any(axis=1).sum())}
    df = df.dropna(subset=required)
    audit['duplicate_timestamps'] = int(df['Date'].duplicated().sum())
    df = df.drop_duplicates('Date').sort_values('Date').reset_index(drop=True)
    bad = ((df['High'] < df[['Open','Low','Close']].max(axis=1)) | (df['Low'] > df[['Open','High','Close']].min(axis=1)) | (df['High'] < df['Low']) | (df[['Open','High','Low','Close']] <= 0).any(axis=1) | (df['Volume'] < 0))
    audit['invalid_ohlc'] = int(bad.sum())
    df = df.loc[~bad].copy().reset_index(drop=True)
    df['SessionDate'] = df['Date'].dt.date.astype(str)
    df['Time'] = df['Date'].dt.strftime('%H:%M')
    g = df.groupby('SessionDate', sort=False)
    df['BarReturnPct'] = g['Close'].pct_change()*100
    df['PriceChange'] = g['Close'].diff()
    # Indicators are calculated over the chronological series; session returns are separately grouped to avoid overnight bar returns.
    df['SMA20'] = df['Close'].rolling(20, min_periods=20).mean()
    df['SMA50'] = df['Close'].rolling(50, min_periods=50).mean()
    df['EMA20'] = df['Close'].ewm(span=20, adjust=False).mean()
    df['EMA50'] = df['Close'].ewm(span=50, adjust=False).mean()
    df['Range'] = df['High'] - df['Low']
    df['RangePct'] = df['Range'] / df['Open'] * 100
    df['TypicalPrice'] = (df['High'] + df['Low'] + df['Close'])/3
    df['VWAP'] = (df['TypicalPrice']*df['Volume']).groupby(df['SessionDate']).cumsum()/df['Volume'].groupby(df['SessionDate']).cumsum().replace(0,np.nan)
    ch = df['Close'].diff(); gain=ch.clip(lower=0); loss=-ch.clip(upper=0)
    ag=gain.ewm(alpha=1/14,min_periods=14,adjust=False).mean(); al=loss.ewm(alpha=1/14,min_periods=14,adjust=False).mean()
    rs=ag/al.replace(0,np.nan); df['RSI14']=100-100/(1+rs)
    df.loc[(al==0)&(ag>0),'RSI14']=100
    e12=df['Close'].ewm(span=12,adjust=False).mean(); e26=df['Close'].ewm(span=26,adjust=False).mean()
    df['MACD']=e12-e26; df['MACDSignal']=df['MACD'].ewm(span=9,adjust=False).mean(); df['MACDHist']=df['MACD']-df['MACDSignal']
    mid=df['Close'].rolling(20,min_periods=20).mean(); sd=df['Close'].rolling(20,min_periods=20).std()
    df['BBUpper']=mid+2*sd; df['BBLower']=mid-2*sd; df['BBWidthPct']=(df['BBUpper']-df['BBLower'])/mid*100
    df['ATR14'] = pd.concat([(df['High']-df['Low']), (df['High']-df['Close'].shift()).abs(), (df['Low']-df['Close'].shift()).abs()],axis=1).max(axis=1).ewm(alpha=1/14,min_periods=14,adjust=False).mean()
    df['OBV'] = (np.sign(df['Close'].diff()).fillna(0)*df['Volume']).cumsum()
    df['TypicalPrice'] = df['TypicalPrice'].astype(float)
    audit['rows_out']=len(df); audit['sessions']=int(df['SessionDate'].nunique())
    return df, audit

def session_aggregate(frame):
    s=frame.groupby('SessionDate',as_index=False).agg(Open=('Open','first'),High=('High','max'),Low=('Low','min'),Close=('Close','last'),Volume=('Volume','sum'),Count=('Close','size'),Date=('Date','first'))
    s['SessionReturnPct']=s['Close'].pct_change()*100
    s['RangePct']=(s['High']-s['Low'])/s['Open']*100
    s['CumulativeReturnPct']=((1+s['SessionReturnPct'].fillna(0)/100).cumprod()-1)*100
    s['IntradayChangePct']=(s['Close']/s['Open']-1)*100
    return s

def chart_layout(fig, title=None, height=390, legend=True):
    fig.update_layout(title=dict(text=title or '',font=dict(size=16,color='#1E3557')),height=height,template='plotly_white',paper_bgcolor='rgba(255,255,255,0)',plot_bgcolor='rgba(255,255,255,0)',font=dict(family='Inter, Segoe UI, Arial, sans-serif',color=TEXT,size=12),margin=dict(l=18,r=18,t=58,b=20),hovermode='x unified',legend=dict(orientation='h',yanchor='bottom',y=1.02,xanchor='left',x=0,bgcolor='rgba(255,255,255,.86)',font=dict(color='#334155')) if legend else dict(visible=False),xaxis=dict(showgrid=False,linecolor=GRID,zerolinecolor=GRID,tickfont=dict(color='#52647D')),yaxis=dict(gridcolor='rgba(100,116,139,.18)',zerolinecolor=GRID,tickfont=dict(color='#52647D')))
    return fig

def section(title, note=None):
    st.markdown(f'<div class="section-title">{title}</div>' + (f'<div class="section-note">{note}</div>' if note else ''), unsafe_allow_html=True)

st.markdown(f'''<div class="hero"><div class="eyebrow">✦ MARKET INTELLIGENCE &nbsp; · &nbsp; HISTORICAL DATA LAB</div><h1>🏦 HDFC Bank <span style="color:{TEAL}">|</span> Stock Analytics</h1><p>📈 Decode price action &nbsp; ✦ &nbsp; Track market participation &nbsp; ✦ &nbsp; Explore technical signals and risk</p></div>''',unsafe_allow_html=True)
with st.sidebar:
    st.markdown('## 📊 Dashboard controls')
    st.caption('Explore the supplied historical sample. Live refresh is intentionally not enabled.')
    upload=st.file_uploader('Upload another OHLCV CSV',type=['csv'],help='Expected fields: Date, Open, High, Low, Close, Volume')
    try: df,audit=load_data(upload.getvalue() if upload else None)
    except Exception as e: st.error(str(e)); st.stop()
    min_d,max_d=df.Date.min().date(),df.Date.max().date()
    dates=st.date_input('Analysis date range',value=(min_d,max_d),min_value=min_d,max_value=max_d)
    if isinstance(dates,(tuple,list)) and len(dates)==2: start,end=dates
    else: start,end=min_d,max_d
    overlays=st.multiselect('Price-chart overlays',['SMA20','SMA50','EMA20','EMA50','VWAP','Bollinger Bands'],default=['SMA20','SMA50','VWAP'])
    st.markdown('---')
    st.markdown('**Chart colour key**')
    st.markdown(f'<span style="color:{BLUE}">● Price</span> &nbsp; <span style="color:{TEAL}">● Momentum</span> &nbsp; <span style="color:{GOLD}">● Volatility</span> &nbsp; <span style="color:{RED}">● Negative move</span>',unsafe_allow_html=True)
    st.caption('SMA/EMA windows are observation-based. VWAP resets by session. RSI/MACD are descriptive, not trade signals.')
sel=df[(df.Date.dt.date>=start)&(df.Date.dt.date<=end)].copy()
if sel.empty: st.warning('No observations found for this date range. Select a wider range.'); st.stop()
sessions=session_aggregate(sel)
first_close=float(sessions.Close.iloc[0]); last_close=float(sessions.Close.iloc[-1]); period_return=(last_close/first_close-1)*100 if first_close else np.nan
up_sessions=int((sessions.SessionReturnPct>0).sum()); down_sessions=int((sessions.SessionReturnPct<0).sum())
section('⚡ Market snapshot',f'{start:%d %b %Y} — {end:%d %b %Y} · {len(sel):,} five-minute observations · {sel.SessionDate.nunique()} sessions · Historical sample')
k=st.columns(6)
k[0].metric('💹 Last session close',f'₹{last_close:,.2f}',f'{period_return:+.2f}% period change')
k[1].metric('🔺 Period high',f'₹{sel.High.max():,.2f}')
k[2].metric('🔻 Period low',f'₹{sel.Low.min():,.2f}')
k[3].metric('📊 Total recorded volume',f'{sel.Volume.sum()/1e6:,.2f}M')
k[4].metric('🌪️ Avg. session range',f'{sessions.RangePct.mean():.2f}%')
k[5].metric('🟢 / 🔴 Positive vs negative',f'{up_sessions} / {down_sessions}')

T=st.tabs(['🏦 Overview','🕯️ Price Action','📐 Technical Indicators','🌪️ Risk & Volume','🧪 Data Lab'])
with T[0]:
    a,b=st.columns([1.65,1])
    with a:
        section('📈 Price movement & trend overlays','Use the legend to show or hide individual indicators; hover for exact timestamps and values.')
        f=go.Figure(); f.add_trace(go.Scatter(x=sel.Date,y=sel.Close,mode='lines',name='Close',line=dict(color=BLUE,width=2.8)))
        for col,color in [('SMA20',TEAL),('SMA50',GOLD),('EMA20','#8B5CF6'),('EMA50','#0EA5E9'),('VWAP','#334155')]:
            if col in overlays: f.add_trace(go.Scatter(x=sel.Date,y=sel[col],name=col,line=dict(color=color,width=1.7)))
        if 'Bollinger Bands' in overlays:
            f.add_trace(go.Scatter(x=sel.Date,y=sel.BBUpper,name='BB upper',line=dict(color=GOLD,width=1,dash='dot')))
            f.add_trace(go.Scatter(x=sel.Date,y=sel.BBLower,name='BB lower',line=dict(color=GOLD,width=1,dash='dot'),fill='tonexty',fillcolor='rgba(245,158,11,.08)'))
        chart_layout(f,'Closing price with technical overlays',430); f.update_yaxes(title='Price (₹)'); st.plotly_chart(f,use_container_width=True)
    with b:
        section('📊 Session volume','Daily aggregation of the supplied five-minute volume records.')
        v=go.Figure(go.Bar(x=sessions.SessionDate,y=sessions.Volume,marker_color=[TEAL if x>=sessions.Volume.median() else BLUE for x in sessions.Volume],name='Volume'))
        chart_layout(v,'Recorded volume by session',270,False); v.update_yaxes(title='Volume'); st.plotly_chart(v,use_container_width=True)
        section('🎯 Session close vs open')
        comp=go.Figure(); comp.add_trace(go.Bar(x=sessions.SessionDate,y=sessions.IntradayChangePct,marker_color=[GREEN if x>=0 else RED for x in sessions.IntradayChangePct],name='Close vs open'))
        chart_layout(comp,'Intraday change by session (%)',245,False); comp.add_hline(y=0,line_color='#64748B'); comp.update_yaxes(title='Change (%)'); st.plotly_chart(comp,use_container_width=True)
    st.info('Historical sample only: the displayed figures are recalculated from the selected CSV and date range. This is not live market data or investment advice.')
with T[1]:
    section('Candlestick explorer','Candlesticks show open, high, low and close for each recorded five-minute bar. Zoom and pan to inspect detail.')
    candle=go.Figure(go.Candlestick(x=sel.Date,open=sel.Open,high=sel.High,low=sel.Low,close=sel.Close,increasing_line_color=GREEN,decreasing_line_color=RED,name='OHLC'))
    chart_layout(candle,'Five-minute OHLC candlesticks',510,False); candle.update_layout(xaxis_rangeslider_visible=False,yaxis_title='Price (₹)'); st.plotly_chart(candle,use_container_width=True)
    x1,x2=st.columns(2)
    with x1:
        f=go.Figure(); f.add_trace(go.Scatter(x=sel.Date,y=sel.High,name='High',line=dict(color=TEAL,width=1.8))); f.add_trace(go.Scatter(x=sel.Date,y=sel.Low,name='Low',line=dict(color=GOLD,width=1.8),fill='tonexty',fillcolor='rgba(20,184,166,.10)')); f.add_trace(go.Scatter(x=sel.Date,y=sel.Close,name='Close',line=dict(color=BLUE,width=2)))
        chart_layout(f,'High–low channel and close',350); f.update_yaxes(title='Price (₹)'); st.plotly_chart(f,use_container_width=True)
    with x2:
        f=go.Figure(); f.add_trace(go.Bar(x=sel.Date,y=sel.Volume,marker_color=[GREEN if c>=o else RED for c,o in zip(sel.Close,sel.Open)],name='Volume'))
        chart_layout(f,'Five-minute volume (green = close ≥ open)',350,False); f.update_yaxes(title='Volume'); st.plotly_chart(f,use_container_width=True)
    # Intraday time-of-day profile aggregates repeated clock times across the selected sessions.
    intraday=sel.groupby('Time',as_index=False).agg(AvgVolume=('Volume','mean'),AvgRangePct=('RangePct','mean'),AvgReturnPct=('BarReturnPct','mean'))
    y1,y2=st.columns(2)
    with y1:
        f=px.line(intraday,x='Time',y='AvgVolume',markers=True,color_discrete_sequence=[TEAL],title='Average volume by time of day'); chart_layout(f,None,330,False); f.update_yaxes(title='Average volume'); st.plotly_chart(f,use_container_width=True)
    with y2:
        f=px.line(intraday,x='Time',y='AvgRangePct',markers=True,color_discrete_sequence=[GOLD],title='Average intrabar range by time of day'); chart_layout(f,None,330,False); f.update_yaxes(title='Average range (%)'); st.plotly_chart(f,use_container_width=True)
    if len(sel) >= 2:
        xx=np.arange(len(sel),dtype=float); yy=sel['Close'].to_numpy(dtype=float); slope,intercept=np.polyfit(xx,yy,1); trend=intercept+slope*xx; residual=yy-trend; spread=np.nanstd(residual)
        f=go.Figure(); f.add_trace(go.Scatter(x=sel.Date,y=sel.Close,name='Close',line=dict(color=BLUE,width=1.5))); f.add_trace(go.Scatter(x=sel.Date,y=trend,name='Linear trend',line=dict(color=TEAL,width=2.5))); f.add_trace(go.Scatter(x=sel.Date,y=trend+spread,name='Trend + 1 residual SD',line=dict(color=GOLD,width=1,dash='dot'))); f.add_trace(go.Scatter(x=sel.Date,y=trend-spread,name='Trend - 1 residual SD',line=dict(color=GOLD,width=1,dash='dot'),fill='tonexty',fillcolor='rgba(245,158,11,.07)')); chart_layout(f,'Linear trend & residual boundaries',370); f.update_yaxes(title='Price (₹)'); st.plotly_chart(f,use_container_width=True)
with T[2]:
    a,b=st.columns(2)
    with a:
        f=go.Figure(go.Scatter(x=sel.Date,y=sel.RSI14,mode='lines',name='RSI(14)',line=dict(color=TEAL,width=2.2))); chart_layout(f,'Relative Strength Index · 14 observations',340,False); f.add_hrect(y0=30,y1=70,fillcolor='rgba(20,184,166,.08)',line_width=0); f.add_hline(y=70,line_dash='dash',line_color=RED); f.add_hline(y=30,line_dash='dash',line_color=GREEN); f.update_yaxes(range=[0,100],title='RSI'); st.plotly_chart(f,use_container_width=True)
    with b:
        f=go.Figure(); f.add_trace(go.Scatter(x=sel.Date,y=sel.MACD,name='MACD',line=dict(color=BLUE,width=2))); f.add_trace(go.Scatter(x=sel.Date,y=sel.MACDSignal,name='Signal',line=dict(color=GOLD,width=2))); f.add_trace(go.Bar(x=sel.Date,y=sel.MACDHist,name='Histogram',marker_color=[GREEN if x>=0 else RED for x in sel.MACDHist],opacity=.5)); chart_layout(f,'MACD · (12, 26, 9)',340); f.update_yaxes(title='MACD value'); st.plotly_chart(f,use_container_width=True)
    a,b=st.columns(2)
    with a:
        f=go.Figure(); f.add_trace(go.Scatter(x=sel.Date,y=sel.BBUpper,name='Upper band',line=dict(color=GOLD,width=1,dash='dot'))); f.add_trace(go.Scatter(x=sel.Date,y=sel.SMA20,name='Middle · SMA20',line=dict(color=BLUE,width=1.8))); f.add_trace(go.Scatter(x=sel.Date,y=sel.BBLower,name='Lower band',line=dict(color=GOLD,width=1,dash='dot'),fill='tonexty',fillcolor='rgba(245,158,11,.09)')); f.add_trace(go.Scatter(x=sel.Date,y=sel.Close,name='Close',line=dict(color=TEAL,width=1.6))); chart_layout(f,'Bollinger Bands · 20 observations, ±2 SD',350); f.update_yaxes(title='Price (₹)'); st.plotly_chart(f,use_container_width=True)
    with b:
        f=go.Figure(go.Scatter(x=sel.Date,y=sel.ATR14,name='ATR(14)',line=dict(color='#8B5CF6',width=2),fill='tozeroy',fillcolor='rgba(139,92,246,.10)')); chart_layout(f,'Average True Range · 14 observations',350,False); f.update_yaxes(title='ATR (₹)'); st.plotly_chart(f,use_container_width=True)
    a,b=st.columns(2)
    with a:
        f=go.Figure(go.Scatter(x=sel.Date,y=sel.OBV,name='OBV',line=dict(color='#0EA5E9',width=2))); chart_layout(f,'On-Balance Volume (OBV)',320,False); f.update_yaxes(title='Cumulative volume units'); st.plotly_chart(f,use_container_width=True)
    with b:
        f=go.Figure(go.Scatter(x=sel.Date,y=sel.BBWidthPct,name='Band width',line=dict(color=GOLD,width=2),fill='tozeroy',fillcolor='rgba(245,158,11,.10)')); chart_layout(f,'Bollinger Band width (%)',320,False); f.update_yaxes(title='Width (%)'); st.plotly_chart(f,use_container_width=True)
    sel_vol=sel['BarReturnPct'].rolling(20,min_periods=10).std()
    f=go.Figure(go.Scatter(x=sel.Date,y=sel_vol,name='Rolling std dev',line=dict(color=RED,width=2),fill='tozeroy',fillcolor='rgba(239,68,68,.08)')); chart_layout(f,'Rolling 20-bar return volatility',320,False); f.update_yaxes(title='Standard deviation of bar returns (%)'); st.plotly_chart(f,use_container_width=True)
    st.caption('Technical indicators are descriptive mathematical transforms. They are not predictive guarantees or validated trading recommendations; indicator initialization may vary by platform.')
with T[3]:
    a,b=st.columns(2)
    with a:
        r=sel.dropna(subset=['BarReturnPct']); f=px.histogram(r,x='BarReturnPct',nbins=45,color_discrete_sequence=[BLUE],title='Distribution of within-session bar returns'); chart_layout(f,None,340,False); f.update_xaxes(title='Return (%)'); f.update_yaxes(title='Number of bars'); st.plotly_chart(f,use_container_width=True)
    with b:
        f=go.Figure(); f.add_trace(go.Scatter(x=sel.Date,y=sel.BarReturnPct,mode='markers',name='Bar return',marker=dict(color=[GREEN if (pd.notna(x) and x>=0) else RED for x in sel.BarReturnPct],size=5,opacity=.7))); chart_layout(f,'Five-minute return timeline',340,False); f.add_hline(y=0,line_color='#64748B'); f.update_yaxes(title='Return (%)'); st.plotly_chart(f,use_container_width=True)
    a,b=st.columns(2)
    with a:
        f=px.scatter(sel.dropna(subset=['BarReturnPct']),x='RangePct',y='Volume',color='BarReturnPct',color_continuous_scale=['#EF4444','#F8FAFC','#14B8A6'],hover_data=['Date','Open','High','Low','Close'],title='Intrabar range vs volume'); chart_layout(f,None,360,False); f.update_xaxes(title='High–low range / open (%)'); f.update_yaxes(title='Volume'); st.plotly_chart(f,use_container_width=True)
    with b:
        f=go.Figure(go.Bar(x=sessions.SessionDate,y=sessions.SessionReturnPct,marker_color=[GREEN if pd.notna(x) and x>=0 else RED for x in sessions.SessionReturnPct],name='Session return')); chart_layout(f,'Session close-to-close returns',360,False); f.add_hline(y=0,line_color='#64748B'); f.update_yaxes(title='Return (%)'); st.plotly_chart(f,use_container_width=True)
    a,b=st.columns(2)
    with a:
        f=go.Figure(go.Scatter(x=sessions.SessionDate,y=sessions.CumulativeReturnPct,mode='lines+markers',line=dict(color=BLUE,width=2.5),fill='tozeroy',fillcolor='rgba(37,99,235,.10)',name='Cumulative')); chart_layout(f,'Cumulative session close return (selected window)',330,False); f.add_hline(y=0,line_color='#64748B'); f.update_yaxes(title='Cumulative return (%)'); st.plotly_chart(f,use_container_width=True)
    with b:
        f=go.Figure(go.Bar(x=sessions.SessionDate,y=sessions.RangePct,marker_color=GOLD,name='Session range')); chart_layout(f,'Session high–low range relative to open',330,False); f.update_yaxes(title='Range (%)'); st.plotly_chart(f,use_container_width=True)
    ret=sel.BarReturnPct.dropna()
    q1,q2,q3,q4=st.columns(4)
    q1.metric('Bar-return volatility',f'{ret.std():.4f}%' if len(ret)>1 else 'N/A')
    q2.metric('Best bar return',f'{ret.max():+.3f}%' if len(ret) else 'N/A')
    q3.metric('Worst bar return',f'{ret.min():+.3f}%' if len(ret) else 'N/A')
    q4.metric('Bars with positive return',f'{(ret>0).mean()*100:.1f}%' if len(ret) else 'N/A')
with T[4]:
    section('Data quality audit','Validation metrics are calculated from the active file before charting.')
    q=st.columns(5)
    q[0].metric('Rows received',f"{audit['rows_in']:,}")
    q[1].metric('Rows with missing fields',f"{audit['missing_rows']:,}")
    q[2].metric('Duplicate timestamps',f"{audit['duplicate_timestamps']:,}")
    q[3].metric('Invalid OHLC / volume rows',f"{audit['invalid_ohlc']:,}")
    q[4].metric('Rows after validation',f"{audit['rows_out']:,}")
    st.caption(f"Validated data: {audit['rows_out']:,} observations across {audit['sessions']} sessions. Source timestamps are normalized to Asia/Kolkata for display.")
    section('Session summary','Daily-level summary is recalculated for the currently selected date window.')
    st.dataframe(sessions[['SessionDate','Open','High','Low','Close','Volume','Count','SessionReturnPct','IntradayChangePct','RangePct','CumulativeReturnPct']],use_container_width=True,hide_index=True)
    section('Filtered five-minute observations')
    showcols=['Date','SessionDate','Time','Open','High','Low','Close','Volume','BarReturnPct','SMA20','SMA50','EMA20','EMA50','VWAP','RSI14','MACD','MACDSignal','MACDHist','BBUpper','BBLower','ATR14','OBV','RangePct']
    st.dataframe(sel[showcols],use_container_width=True,hide_index=True,height=420)
    c1,c2,c3=st.columns(3)
    c1.download_button('⬇️ Download filtered analytics',sel.to_csv(index=False).encode('utf-8'),file_name='hdfcbank_filtered_analytics.csv',mime='text/csv',use_container_width=True)
    c2.download_button('⬇️ Download session summary',sessions.to_csv(index=False).encode('utf-8'),file_name='hdfcbank_session_summary.csv',mime='text/csv',use_container_width=True)
    c3.download_button('⬇️ Download quality audit',pd.Series(audit).to_json(indent=2).encode('utf-8'),file_name='hdfcbank_data_quality_audit.json',mime='application/json',use_container_width=True)

st.markdown('---')
st.markdown(f'<div style="text-align:center;color:#64748B;font-size:.82rem">Built with Python · Pandas · NumPy · Plotly · Streamlit &nbsp; | &nbsp; Historical sample only · No live refresh · Not investment advice</div>',unsafe_allow_html=True)