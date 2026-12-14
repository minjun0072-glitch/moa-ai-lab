"""App styling, scoped to Streamlit's built-in widgets and named containers."""
CSS = """
:root {
  --ink:#172941; --body:#354860; --muted:#556780; --accent:#224f9c;
  --hair:#dce3ed; --paper:#fff; --canvas:#f5f7fa; --tint:#eff4fd;
  --sans:"Pretendard Variable",Pretendard,"Apple SD Gothic Neo","Noto Sans KR",
         "Noto Sans CJK KR","Malgun Gothic",system-ui,sans-serif;
}
.stApp { background:var(--canvas); color:var(--ink); }
header[data-testid=stHeader] { background:rgba(255,255,255,.97); }
.stApp [data-testid=stMainBlockContainer] {
  max-width:1216px; padding:3.6rem clamp(1.25rem,5vw,4rem) 2rem;
}
.stApp, .stApp :is(p,h1,h2,button,input,textarea,label,summary,[data-baseweb=select],
                   [data-testid=stHtml],[data-testid=stMetricValue]) {
  font-family:var(--sans); letter-spacing:-.024em;
}
.stApp p { line-height:1.6; word-break:keep-all; overflow-wrap:anywhere; }
.stApp [data-testid=stCaptionContainer] { opacity:1; }
.stApp [data-testid=stCaptionContainer] p, .stApp small {
  color:var(--muted); font-size:.875rem; line-height:1.6;
}
/* One white band runs behind the wordmark and all five destinations. */
.st-key-masthead { position:relative; isolation:isolate; }
.st-key-masthead::before {
  content:""; position:absolute; z-index:-1; inset:-6rem 0 0;
  background:white; box-shadow:0 0 0 100vmax white;
  clip-path:inset(0 -100vmax 0 -100vmax); pointer-events:none;
}
.st-key-masthead [data-testid=stHorizontalBlock] {
  display:grid; grid-template-columns:minmax(0,1fr) 9.6rem; gap:1.25rem; align-items:center;
}
.st-key-masthead [data-testid=stColumn] { width:100%; min-width:0; }
.brand { display:flex; align-items:center; gap:.52rem; min-height:3rem; }
.brand strong { color:#142e53; font-size:1.42rem; font-weight:800; letter-spacing:-.06em; }
.brand .course { font-size:.89rem; margin-left:.52rem; padding-left:1rem;
  color:var(--muted); border-left:1px solid #cad4e2; line-height:1.1; }
.live { margin-left:auto; display:flex; align-items:center; gap:.28rem;
  color:#40556e; font-size:.82rem; letter-spacing:-.01em; white-space:nowrap; }
.live i { width:7px; height:7px; background:#158263; border-radius:50%; margin-right:.2rem; }
.st-key-masthead [data-testid=stPopover] button { border-color:#cdd7e4; background:white; min-height:38px; }
.st-key-masthead [data-testid=stPopover] button p { font-size:.875rem; font-weight:600; white-space:nowrap; }
.st-key-masthead [data-testid=stPopoverButton] { padding:.35rem .45rem; }
.st-key-masthead [data-testid=stPopoverButton] [data-has-shortcut] { gap:.32rem; }
.stApp .stButtonGroup { width:100%; margin-top:.55rem; }
.stApp .stButtonGroup div:has(> button) {
  display:grid; width:100%; grid-template-columns:repeat(5,minmax(0,1fr)); gap:0;
  border-bottom:1px solid var(--hair);
}
.stApp .stButtonGroup button {
  display:flex; align-items:center; justify-content:center; gap:.55rem; position:relative;
  border:0; border-radius:0; min-height:3.25rem; margin:0; padding:.6rem .12rem;
  color:#52647b; font-weight:500; box-shadow:none; background:transparent;
  width:100%; min-width:0; height:auto; transition:color .12s,background .12s;
}
.stApp .stButtonGroup button > div { width:auto; flex:0 0 auto; }
.stApp .stButtonGroup button p { font-size:1rem; font-weight:inherit; color:inherit; line-height:1.375; }
.stApp .stButtonGroup button::before {
  content:""; display:block; height:1.2rem; width:1.2rem; flex:none; background:currentColor;
  mask:var(--symbol) center / contain no-repeat;
}
.stApp .stButtonGroup button:hover { background:#f4f7fc; color:var(--accent); }
.stApp .stButtonGroup button:is([aria-checked=true],[data-testid$="Active"],[kind$="Active"]) {
  color:var(--accent); font-weight:750;
  box-shadow:inset 0 -3px var(--accent);
}
.stApp button:focus-visible, .stApp summary:focus-visible {
  outline:3px solid #366bd3 !important; outline-offset:2px;
}
.stApp .stButtonGroup button:focus-visible { outline-offset:-4px; }
/* Titles, supporting information, and the input-to-output hierarchy. */
.intro { padding:.42rem 0 .15rem; }
.intro > div { display:flex; align-items:center; flex-wrap:wrap; gap:.5rem; justify-content:space-between; }
.stApp .intro h1 { font-size:1.82rem; line-height:1.36; font-weight:750; color:var(--ink);
  padding:0; margin:0; letter-spacing:-.055em; }
.stApp .intro p { margin:.36rem 0 0; font-size:1rem; color:var(--body); }
.method { color:var(--muted); font-size:.875rem; letter-spacing:-.015em; }
.method b { color:var(--body); font-weight:650; }
.stApp .stExpander details { background:white; border:1px solid var(--hair); border-radius:10px; }
.stApp .stExpander summary { color:var(--body); min-height:42px; }
.stApp .stExpander summary p { font-size:.9rem; }
.stApp .st-key-workspace [data-testid=stColumn]:not(.st-key-workspace [data-testid=stColumn] [data-testid=stColumn]) {
  padding:1.3rem 1.45rem; background:var(--paper); border:1px solid var(--hair);
  border-radius:14px; box-shadow:0 2px 4px rgba(25,48,86,.025);
}
.stApp [data-testid=stForm] { padding:0; border:0; }
.stApp .section { display:flex; align-items:center; gap:.58rem;
  margin:0; padding:0; min-height:2rem; font-size:1.08rem; font-weight:730;
  color:var(--ink); line-height:1.45; letter-spacing:-.038em; }
.step { width:1.58rem; height:1.58rem; border-radius:50%; background:#e8effb; color:var(--accent);
  display:grid; place-items:center; font-size:.86rem; font-weight:750; font-variant-numeric:tabular-nums; }
.stApp .st-key-result_head button { min-height:2rem; padding:0 .15rem; color:var(--muted); }
.stApp .st-key-result_head button:hover { color:var(--accent); }
.stApp .st-key-result_head button p { font-size:.86rem; }
.stApp [data-testid=stWidgetLabel] p { color:var(--body); font-size:.9rem; font-weight:600; }
.stApp :is([data-baseweb=input],[data-baseweb=textarea],[data-baseweb=select]>div) {
  background-color:#fafbfd; border-radius:8px;
}
.stApp :is([data-baseweb=input],[data-baseweb=textarea],[data-baseweb=select]>div):not(:focus-within) {
  border-color:#cad5e2;
}
.stApp :is([data-baseweb=input],[data-baseweb=textarea],[data-baseweb=select]>div):focus-within {
  border-color:#285bb0; box-shadow:0 0 0 2px #e1ebfc;
}
.stApp :is(input,textarea,[data-baseweb=select]) { font-size:1rem; color:var(--ink); }
.stApp textarea { line-height:1.65; }
.stApp button:is([kind=primary],[kind=primaryFormSubmit],[data-testid^=stBaseButton-primary]) {
  background:#224f9c; border:1px solid #224f9c; color:#fff; min-height:44px; border-radius:8px;
}
.stApp button:is([kind=primary],[kind=primaryFormSubmit],[data-testid^=stBaseButton-primary]):hover {
  background:#193f80; border-color:#193f80;
}
.stApp button[data-testid^=stBaseButton-primary] p { font-size:1rem; font-weight:650; }
.stApp [data-testid=stImage] img { border-radius:9px; }
.stApp [data-testid=stFileUploaderDropzone] { background:#f5f8fc; border:1px dashed #a8bad1; }
.stApp [data-testid=stFileUploaderDropzone] small { color:var(--muted); }
.result,.waiting { background:var(--tint); padding:1.15rem 1.25rem; border:1px solid #dbe6f7;
  border-radius:10px; line-height:1.7; font-size:1rem; color:#2e425f;
  overflow-wrap:anywhere; word-break:keep-all; }
.result span { display:block; font-size:.82rem; font-weight:650; margin-bottom:.32rem; color:var(--accent); }
.result strong,.waiting strong { font-size:1.1rem; font-weight:710; letter-spacing:-.035em;
  line-height:1.5; margin-bottom:.35rem; color:#173961; display:block; }
.result .huge { font-size:2.35rem; letter-spacing:-.035em; font-variant-numeric:tabular-nums; }
.stApp .waiting p { margin:0; font-size:1rem; }
.examples { margin-top:1.1rem; color:var(--body); font-size:.93rem; }
.examples strong { font-size:.9rem; color:var(--ink); }
.examples ul { margin:.4rem 0 0; padding-left:1.2rem; }
.examples li { padding:.15rem 0; line-height:1.6; }
.examples li::marker { color:#6482ad; }
.hint { border-left:3px solid #b4c7e1; padding-left:.75rem; font-size:.88rem; line-height:1.66;
  color:var(--muted); word-break:keep-all; overflow-wrap:anywhere; }
.stApp [data-testid=stMetric] { background:white; padding:.95rem 1.15rem; border-radius:12px; border:1px solid var(--hair); }
.stApp [data-testid=stMetricLabel] p { color:var(--muted); font-size:.86rem; font-weight:500; }
.stApp [data-testid=stMetricValue] { color:var(--ink); font-size:1.5rem; font-weight:700; font-variant-numeric:tabular-nums; }
.foot { display:flex; flex-wrap:wrap; gap:.4rem .75rem; font-size:.8rem; color:var(--muted);
  margin-top:1rem; padding:1.15rem 0; border-top:1px solid var(--hair); }
.foot span:last-child { margin-left:auto; }
@media(max-width:850px) {
  .stApp [data-testid=stMainBlockContainer] { padding:3.65rem 1.1rem 1.3rem; }
  .stApp .st-key-workspace [data-testid=stColumn]:not(.st-key-workspace [data-testid=stColumn] [data-testid=stColumn]) { padding:1rem; }
  .stApp .stButtonGroup button { gap:.35rem; }
  .stApp .stButtonGroup button p { font-size:.9375rem; }
  .st-key-masthead [data-testid=stHorizontalBlock] { gap:.7rem; grid-template-columns:minmax(0,1fr) 9rem; }
}
@media(max-width:720px) {
  .brand .course { display:none; }
  .stApp .stButtonGroup button { flex-direction:column; min-height:3.8rem; gap:.3rem; padding:.45rem 0 .65rem; }
  .stApp .stButtonGroup button p { font-size:.8125rem; white-space:normal; word-break:keep-all; }
  .stApp .intro h1 { font-size:1.55rem; }
  .stApp .intro p { font-size:.9375rem; }
  .stApp .section { font-size:1rem; }
  .st-key-overview [data-testid=stHorizontalBlock] { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:.7rem; }
  .st-key-overview [data-testid=stColumn] { width:100%; min-width:0; }
  .foot span:last-child { margin-left:0; }
}
@media(max-width:540px) {
  .stApp [data-testid=stMainBlockContainer] { padding-inline:.85rem; }
  .brand { gap:.3rem; }
  .brand strong { font-size:1.15rem; }
  .brand img { width:29px; height:29px; }
  .live { font-size:.75rem; }
  .live span { display:none; }
  .st-key-masthead [data-testid=stHorizontalBlock] { grid-template-columns:minmax(0,1fr) 8.3rem; gap:.5rem; }
  .stApp .st-key-workspace [data-testid=stColumn]:not(.st-key-workspace [data-testid=stColumn] [data-testid=stColumn]) { padding:1rem .9rem; }
}
@media(max-width:385px) {
  .stApp .stButtonGroup button { min-height:4.875rem; }
  .stApp .stButtonGroup button p { width:3.15em; line-height:1.3; }
  .live { gap:.05rem; }
  .st-key-masthead [data-testid=stPopoverButton] { padding:.3rem .18rem; }
  .st-key-masthead [data-testid=stPopoverButton] p { font-size:.8125rem; }
  .st-key-masthead [data-testid=stHorizontalBlock] { grid-template-columns:minmax(0,1fr) 7.7rem; gap:.3rem; }
}
"""
