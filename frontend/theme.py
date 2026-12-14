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

/* Direct labels and shared scales keep results readable without hovering. */
.stApp :is(.plot-block,.score-grid,.rating-row,.reference,.year-stats,.prediction,.legend) {
  font-variant-numeric:tabular-nums; letter-spacing:-.012em;
}
.stApp :is(.st-key-model_report,.st-key-name_report,.st-key-comment_report,.reference,.ratings) {
  background:#fff; border:1px solid var(--hair); border-radius:14px;
  padding:1.15rem clamp(1rem,2vw,1.5rem); color:var(--ink);
}
.st-key-analysis_view [role=radiogroup] { gap:.55rem 1.5rem; }
.st-key-analysis_view [role=radiogroup] label { margin-right:0; min-height:2rem; }
.st-key-analysis_view label:has(input:checked) p { font-weight:700; color:var(--accent); }
.plot-head,.compare-totals,.predict-value,.predict-axis,.legend,.legend span,.year-stats span {
  display:flex; align-items:center; flex-wrap:wrap; gap:.4rem .9rem;
}
.plot-head,.compare-totals,.predict-value,.predict-axis { justify-content:space-between; }
.plot-head strong { color:var(--ink); font-size:1rem; letter-spacing:-.03em; line-height:1.45; }
.plot-head>span,.plot-foot,.compare-totals,.legend,.bar-row,.year-stats span {
  font-size:.875rem; color:var(--muted); line-height:1.55; overflow-wrap:anywhere;
}
.plot-foot { margin-top:.85rem; word-break:keep-all; }
.plot-block { container-type:inline-size; }
.plot-track,.stacked {
  display:block; position:relative; width:100%; height:.56rem;
  background:#eaf0f6; border-radius:.23rem;
}
.plot-track>span { display:block; height:100%; background:#2c60ae; border-radius:inherit; }
.plot-track.steel>span { background:#507ebc; }
.plot-track.slate>span { background:#849bb8; }
.plot-track>i { position:absolute; top:-3px; bottom:-3px; width:2px; background:#142e53; }
.bar-row { display:grid; grid-template-columns:var(--key-width,32%) minmax(0,1fr) max-content;
  gap:.5rem .8rem; align-items:center; margin-top:.65rem; color:var(--body); }
.bar-row>span:first-child { overflow-wrap:anywhere; }
.compact .bar-row { --key-width:19%; }
.bar-row b { font-weight:650; color:var(--ink); min-width:3.65rem; text-align:right; white-space:nowrap; }
@container (max-width:355px) {
  .bar-row { grid-template-columns:minmax(0,1fr) max-content; gap:.24rem .6rem; }
  .bar-row .plot-track { grid-row:2; grid-column:1 / -1; height:.42rem; }
}
.source-text { white-space:pre-wrap; overflow-wrap:anywhere; line-height:1.75; color:var(--body); font-size:.94rem; }
.source-text mark { background:#fff1ba; color:var(--ink); font-weight:650; }
.stApp .result strong:last-child { margin-bottom:0; white-space:pre-line; }
.stApp .result strong:only-child { margin:0; }
.stApp .st-key-workspace .result strong:not(.huge) { font-size:1.04rem; line-height:1.65; }
.legend span,.year-stats span { gap:.35rem; }
.legend i,.year-stats i { width:9px; height:9px; display:inline-block; border-radius:50%; }
.legend b,.compare-totals b { color:var(--ink); }
.tone-blue { background:#2455ac; }
.tone-amber { background:#ad551d; }
.tone-teal { background:#197868; }
.tone-red { background:#ae4147; }
.tone-gray { background:#93a6c3; }
.stacked { display:flex; overflow:hidden; margin-top:.5rem; height:.63rem; }
.stacked span+span { box-shadow:inset 2px 0 white; }
.prediction { padding:1rem 1.15rem; background:#f0f5ff; border:1px solid #dae5f6; border-radius:10px; }
.predict-value { margin:.36rem 0 .9rem; }
.predict-value b { color:#183f7e; font-size:2.15rem; line-height:1.2; letter-spacing:-.045em; }
.predict-value span { color:#294974; font-size:.95rem; font-weight:650; }
.prediction .plot-track { height:.7rem; background:#d4e0f1; }
.predict-axis { color:#445d7d; font-size:.8rem; margin-top:.5rem; }
.predict-axis span:first-child,.predict-axis span:last-child { width:2.6rem; }
.predict-axis span:last-child { text-align:right; }
/* Four comparable metrics share a zero baseline and a maximum of one. */
.grid-wrap { overflow-x:auto; }
.stApp table.score-grid { width:100%; text-align:right; table-layout:fixed;
  border-collapse:collapse; margin:0; font-size:.9rem; color:var(--body); }
.stApp table.score-grid :is(th,td) { padding:.46rem .9rem; border:0; border-bottom:1px solid #e8edf3;
  background:transparent; font-weight:500; text-align:right; vertical-align:middle; line-height:1.35; }
.stApp table.score-grid th:first-child { width:23%; text-align:left; font-weight:620; word-break:keep-all; }
.stApp table.score-grid thead th { color:#52647d; background:#f4f6fa; font-size:.84rem; font-weight:650; }
.stApp table.score-grid tr.chosen { background:#f0f5ff; }
.stApp table.score-grid tr.chosen th,.score-grid b { color:#194993; font-weight:750; }
.score-grid .plot-track { height:5px; margin-top:4px; }
.reference-values { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); margin-top:.9rem; gap:.5rem; }
.reference-values span { display:block; color:var(--muted); font-size:.82rem; }
.reference-values strong { color:var(--ink); font-size:1.09rem; }
.compare-totals { margin-top:.9rem; }
/* Genre scores and yearly name shares. */
.stApp .ratings .finding { font-size:.94rem; color:var(--body); margin:.35rem 0 .85rem; }
.rating-row { display:grid; grid-template-columns:6.3rem minmax(0,1fr) 3.5rem 5.6rem;
  gap:1rem; color:var(--body); align-items:center; font-size:.875rem; min-height:1.62rem; }
.rating-row b,.rating-row>span:last-child,.rating-header>span:nth-child(3) { text-align:right; }
.rating-row b { color:var(--ink); font-weight:630; }
.rating-row>span:last-child,.rating-header { color:var(--muted); font-size:.81rem; }
.rating-row .plot-track { height:.64rem; border-radius:0 3px 3px 0; background:#eff3f8; }
.rating-row .plot-track i { width:1px; top:-.5rem; bottom:-.5rem; background:#152d52; }
.rating-header { min-height:1.85rem; border-bottom:1px solid var(--hair); margin-bottom:.22rem; }
.rating-scale { display:flex; justify-content:space-between; align-items:center; gap:.2rem; }
.rating-scale span:nth-child(2) { color:var(--ink); }
.rating-row:not(.rating-header):hover { background:#f2f7ff; }
.year-stats { display:flex; flex-wrap:wrap; gap:.65rem 2rem; }
.year-stats>div { display:flex; align-items:center; flex-wrap:wrap; gap:.32rem .75rem; }
.year-stats strong { font-size:1.17rem; color:var(--ink); }
.year-stats span:last-child { padding-left:.72rem; border-left:1px solid var(--hair); }
.stApp .st-key-name_report [data-testid=stSlider] { margin:0; }
@media(max-width:700px) {
  .st-key-analysis_view [role=radiogroup] { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:.22rem .6rem; }
  .stApp table.score-grid :is(th,td) { padding:.5rem .32rem; font-size:.81rem; }
  .stApp table.score-grid thead th { font-size:.75rem; }
  .stApp table.score-grid th:first-child { width:24%; }
  .rating-row { grid-template-columns:5rem minmax(0,1fr) 2.7rem 3.65rem; gap:.5rem; font-size:.81rem; min-height:1.85rem; }
  .rating-row>span:last-child { font-size:.75rem; }
  .rating-row .plot-track i { top:-.58rem; bottom:-.58rem; }
  .rating-scale span:nth-child(2) { font-size:.75rem; }
  .reference-values { grid-template-columns:repeat(2,minmax(0,1fr)); }
}
@media(max-width:450px) {
  .stApp :is(.st-key-model_report,.st-key-name_report,.st-key-comment_report,.reference,.ratings) { padding:.95rem .72rem; }
  .stApp table.score-grid :is(th,td) { padding:.54rem .16rem; font-size:.76rem; }
  .stApp table.score-grid thead th { font-size:.7rem; overflow-wrap:anywhere; }
  .stApp table.score-grid th:first-child { font-size:.72rem; word-break:normal; }
  .rating-row { gap:.33rem; grid-template-columns:4.65rem minmax(0,1fr) 2.6rem 3.25rem; }
  .rating-scale span:nth-child(2) { display:none; }
}
"""
