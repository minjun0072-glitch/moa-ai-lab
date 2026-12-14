"""Small, directly labelled plots. All user-visible text is escaped before rendering."""
from html import escape
import streamlit as st


def percent(value):
    if 0 < value < .0005:
        return '<0.1%'
    if .9995 < value < 1:
        return '>99.9%'
    return f'{value:.1%}'


def track(value, tone='blue', marker=None):
    width = min(1, max(0, value)) * 100
    mark = '' if marker is None else f'<i style="left:{marker*100:.3f}%"></i>'
    return (f'<span class="plot-track {tone}" aria-hidden="true">'
            f'<span style="width:{width:.4f}%"></span>{mark}</span>')


def bars(heading, values, *, subtitle='', compact=False):
    """Rows are (label, fraction on a common 0–1 scale, displayed value, color)."""
    rows = ''.join(
        f'<div class="bar-row"><span>{escape(label)}</span>'
        f'{track(value,tone)}<b>{escape(number)}</b></div>'
        for label,value,number,tone in values
    )
    hint = f'<span>{escape(subtitle)}</span>' if subtitle else ''
    kind = 'compact' if compact else 'wide'
    st.html(f'<div class="plot-block {kind}"><div class="plot-head">'
            f'<strong>{escape(heading)}</strong>{hint}</div>{rows}</div>')


def prediction(probability, model):
    label = '생존' if probability >= .5 else '사망'
    st.html(f"""<div class="prediction">
      <div class="plot-head"><strong>생존 추정 확률</strong><span>{escape(model)}</span></div>
      <div class="predict-value"><b>{probability:.1%}</b><span>예측 판정 · {label}</span></div>
      {track(probability, marker=.5)}
      <div class="predict-axis"><span>0%</span><span>판정 기준 50%</span><span>100%</span></div>
    </div>""")


def comment_stats(rows, labels):
    total = len(rows)
    if not total:
        return
    counts = {status:sum(row['status'] == status for row in rows) for status in labels}
    colors = {'completed':'blue','processing':'teal','pending':'gray','paused':'amber','failed':'red'}
    parts, legend = [], []
    for key in ('completed','processing','pending','paused','failed'):
        n = counts[key]
        if not n:
            continue
        parts.append(f'<span class="tone-{colors[key]}" style="width:{n/total:.3%}"></span>')
        legend.append(f'<span><i class="tone-{colors[key]}"></i>{escape(labels[key])} <b>{n}건</b></span>')
    chart = ''
    if len(parts)>1:
        chart = f'<div class="stacked" aria-hidden="true">{"".join(parts)}</div>'
    st.html(f'<div class="status-summary"><div class="plot-head">'
            f'<strong>최근 댓글 {total}건</strong><div class="legend">{"".join(legend)}</div>'
            f'</div>{chart}</div>')


METRICS = ('Recall','F1','AUROC','PR-AUC')


def model_grid(scores, winner):
    best = {k:max(s[k] for s in scores) for k in METRICS}
    headings = ''.join(f'<th scope="col">{m}</th>' for m in METRICS)
    names = {'Random Forest':'랜덤 포레스트','Decision Tree':'의사결정나무',
             'Naive Bayes':'나이브 베이즈','Logistic Regression':'로지스틱 회귀'}
    body = []
    for s in sorted(scores,key=lambda item:item['F1'],reverse=True):
        cells = []
        for key in METRICS:
            value = s[key]
            top = value == best[key]
            label = f'<b>{value:.4f}</b>' if top else f'{value:.4f}'
            rail = track(value,'blue' if top else 'slate')
            cells.append(f'<td>{label}{rail}</td>')
        model = escape(s['model'])
        name = escape(names.get(s['model'],s['model']))
        chosen = ' class="chosen"' if s['model']==winner else ''
        body.append(f'<tr{chosen}><th scope="row" title="{model}">{name}</th>{"".join(cells)}</tr>')
    st.html(f"""<div class="grid-wrap"><table class="score-grid" aria-label="5겹 교차검증 결과">
        <thead><tr><th scope="col">모델</th>{headings}</tr></thead>
        <tbody>{''.join(body)}</tbody></table></div>""")


def reference(report):
    n, same = report['n_test'], report['agreement']
    fields = ''.join(f'<div><span>{k}</span><strong>{report["reference"][k]:.4f}</strong></div>'
                     for k in METRICS)
    st.html(f"""<div class="reference">
        <div class="plot-head"><strong>시험 데이터 {n}명 · 기준 파일과 비교</strong>
        <span>{escape(report['winner'])}</span></div>
        <div class="compare-totals"><b>일치 {same}명 ({same/n:.1%})</b><span>불일치 {n-same}명</span></div>
        <div class="stacked" aria-hidden="true">
          <span class="tone-blue" style="width:{same/n:.3%}"></span>
          <span class="tone-gray" style="width:{1-same/n:.3%}"></span>
        </div>
        <div class="reference-values">{fields}</div>
        <div class="plot-foot">genderclassmodel.csv의 예측과 비교한 값입니다. 실제 생존 기록으로 검증한 결과는 위 표에 있습니다.</div>
    </div>""")


GENRES = {'Film-Noir':'필름 누아르','Documentary':'다큐멘터리','War':'전쟁','Drama':'드라마',
          'Crime':'범죄','Animation':'애니메이션','Mystery':'미스터리','Musical':'뮤지컬',
          'Western':'서부극','Romance':'로맨스','Thriller':'스릴러','Comedy':'코미디',
          'Action':'액션','Adventure':'모험','Sci-Fi':'SF','Fantasy':'판타지',
          "Children's":'어린이','Horror':'공포'}


def movie_ratings(data):
    avg = data['average']
    genres = sorted(data['genres'], key=lambda g:g['mean'], reverse=True)
    rows = []
    for g in genres:
        name = escape(GENRES.get(g['genre'],g['genre']))
        color = 'blue' if g['mean'] >= avg else 'slate'
        scale = track(g['mean']/5, color, marker=avg/5)
        rows.append(f'<div class="rating-row"><span>{name}</span>{scale}'
                    f'<b>{g["mean"]:.3f}</b><span>{g["size"]:,}</span></div>')
    top,low = genres[0], genres[-1]
    high_name,low_name = (escape(GENRES.get(g['genre'],g['genre'])) for g in (top,low))
    st.html(f"""<div class="ratings">
        <div class="plot-head"><strong>장르별 평균 평점</strong>
          <span>전체 평균 {avg:.3f}점 · 5점 만점</span></div>
        <p class="finding">{high_name}의 평균이 가장 높고 {low_name}가 가장 낮습니다. 두 장르의 차이는 {top['mean']-low['mean']:.2f}점입니다.</p>
        <div class="rating-row rating-header"><span>장르</span>
          <div class="rating-scale"><span>0</span><span>│ 전체 평균</span><span>5</span></div>
          <span>평점</span><span>평가 수</span></div>
        {''.join(rows)}
        <div class="plot-foot">각 장르에 속한 영화의 평점을 모두 더해 평가 수로 나눴습니다. 복합 장르 영화의 평점은 해당 장르에 각각 포함됩니다.</div>
    </div>""")


def year_stats(rows, year):
    panels = []
    for sex, label, color in [('M','남아','blue'),('F','여아','amber')]:
        row = rows[sex]
        panels.append(f'<div><span><i class="tone-{color}"></i>{label}</span>'
                      f'<strong>{row["share"]:.2f}%</strong>'
                      f'<span>1위 이름　{escape(row["top"])}</span></div>')
    st.html(f'<div class="year-stats" aria-label="{year}년 상위 10개 이름 비중">{"".join(panels)}</div>')
