import streamlit as st
from html import escape

def style():
    st.html("""<style>
    :root{--mint:#006d61;--ink:#142f37;--muted:#547078;--stroke:#dbe6e2}
    .stApp {background:#f8faf9}
    header[data-testid=stHeader]{background:transparent}
    .stMainBlockContainer{max-width:1180px;padding-top:3.5rem;padding-bottom:3rem}
    .stApp, .stApp *:not([data-testid=stIconMaterial]):not(code):not(pre):not([class*='material-symbols']){
        font-family:'Pretendard','Noto Sans KR','Noto Sans CJK KR','Malgun Gothic',system-ui,sans-serif}
    .stApp p{line-height:1.60}
    div[data-testid="stForm"],div[data-testid="stVerticalBlockBorderWrapper"]{border-color:var(--stroke);background:white;border-radius:16px}
    div[data-testid=stForm]{padding:1.15rem 1.35rem}
    [data-testid=stMetric]{padding:.85rem 1rem;border:1px solid var(--stroke);border-radius:14px;background:white}
    [data-testid=stMetricValue]{font-size:1.55rem;color:var(--ink);font-weight:680}
    [data-testid=stMetricLabel] p{font-size:.82rem;color:var(--muted)}
    .brand{display:flex;align-items:center;gap:12px;height:46px}
    .logomark{display:grid;grid-template-columns:repeat(2,15px);gap:3px;transform:rotate(-7deg)}
    .logomark b{height:15px;background:#07786b;border-radius:7px 7px 2px}
    .logomark b:nth-child(2){background:#8bcab4;transform:rotate(90deg)}
    .logomark b:nth-child(3){background:#eda45c;transform:rotate(-90deg)}
    .logomark b:nth-child(4){background:#173d45;transform:rotate(180deg)}
    .brand strong{font-weight:850;font-size:1.23rem;letter-spacing:.04em;color:var(--ink)}
    .brand .divider{border-left:1px solid #c9d8d5;padding-left:14px;font-size:.88rem;color:#527079}
    .live{display:flex;justify-content:flex-end;align-items:center;height:42px;gap:8px;font-size:.83rem;color:var(--mint)}
    .live i{width:7px;height:7px;border-radius:50%;background:#159575;box-shadow:0 0 0 4px #e2f3eb}
    div[data-testid=stButtonGroup]{width:100%}
    div[data-testid=stButtonGroup] div[role=group]{width:100%}
    div[data-testid=stButtonGroup] button{min-height:43px;flex:1;white-space:nowrap}
    .hero{margin:.6rem 0 .25rem;line-height:1.35}
    .hero small,.eyebrow{display:block;letter-spacing:.11em;color:var(--mint);font-weight:720;font-size:12px;margin-bottom:7px}
    .hero h1{font-size:2rem!important;color:var(--ink);font-weight:760;letter-spacing:-.045em;padding:0 0 .35rem!important}
    .hero p{font-size:.96rem;color:#536c72;margin:0}
    .section{color:var(--ink);font-weight:730;font-size:1.06rem;letter-spacing:-.035em}
    .result{padding:20px 22px;background:#e8f5f0;border-radius:13px;color:#14473f;line-height:1.78;overflow-wrap:anywhere;border:1px solid #c6e4d9}
    .result strong{display:block;font-size:1.16rem;font-weight:720;letter-spacing:-.025em;margin-bottom:5px}
    .result .huge{font-size:2.4rem;font-weight:760;letter-spacing:-.04em}
    .hint{border-left:3px solid #db9d58;padding:3px 0 3px 13px;color:#53686d;line-height:1.7;font-size:.9rem}
    .foot{margin-top:1.5rem;border-top:1px solid #dbe6e2;padding:1rem 0;font-size:12px;color:#587078;letter-spacing:.02em}
    .stApp button,.stApp input{border-radius:10px}
    .stApp [data-testid=stImage] img{border-radius:12px}
    @media(max-width:750px){.stMainBlockContainer{padding:3rem 1rem}.brand .divider{display:none}.hero h1{font-size:1.65rem!important}.live{justify-content:flex-start;height:22px}}
    </style>""")

def title(n,tag,name,lead):
    st.html(f'<div class="hero"><small>{n} &nbsp; / &nbsp; {escape(tag)}</small><h1>{escape(name)}</h1><p>{escape(lead)}</p></div>')

def section(t):st.html('<div class="section">'+escape(t)+'</div>')
def note(t):st.html('<div class="hint">'+escape(t)+'</div>')
def result(sub,heading,text='',big=False):
    st.html(f"""<div class="result"><span class="eyebrow">{escape(sub)}</span>
              <strong class="{'huge' if big else ''}">{escape(heading)}</strong>{escape(text).replace(chr(10),'<br>')}</div>""")
