from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from .charts import bars, model_grid, movie_ratings, prediction, reference, year_stats
from .client import call
from .style import title, section, result, workspace


def show():
    title('데이터 분석')
    menu = st.radio('분석 선택', ['생존 예측','모델 비교','영화 평점','신생아 이름'],
                    horizontal=True, label_visibility='collapsed', key='analysis_view')
    if menu in ('영화 평점','신생아 이름'):
        data = call('/api/ml/eda')
        if menu == '영화 평점':
            st.caption(f"MovieLens 1M　·　이용자 {data['users']:,}명　·　평점 {data['ratings']:,}건")
            movie_ratings(data)
            st.caption('자료 제공 · 미국 미네소타대학교 GroupLens')
        else:
            names(data['names'])
        return
    report = call('/api/ml/report')
    if menu == '모델 비교':
        compare(report)
    else:
        predict(report)


def predict(report):
    left, right = workspace()
    with left:
        with st.form('passenger', border=False):
            section('타이타닉 탑승객 정보', 1)
            l, h = st.columns(2)
            row = dict(
                Pclass=l.selectbox('객실 등급',[1,2,3],index=2,format_func=lambda n:f'{n}등급'),
                Sex=h.selectbox('성별',['male','female'],format_func=lambda x:'남성' if x=='male' else '여성'),
                Age=l.number_input('나이',1,99,26), Fare=h.number_input('운임',0.,1000.,15.),
                SibSp=l.number_input('형제·배우자 수',0,12,0), Parch=h.number_input('부모·자녀 수',0,12,0),
                Title=l.selectbox('호칭',['Mr','Mrs','Miss','Master','Rare']),
                Embarked=h.selectbox('탑승 항구',['S','C','Q'],format_func=lambda x:{
                    'S':'사우샘프턴 (S)','C':'셰르부르 (C)','Q':'퀸스타운 (Q)'}[x]))
            run = st.form_submit_button('생존 확률 예측',type='primary',width='stretch',icon=':material/analytics:')
    with right:
        section('예측 결과', 2)
        if run:
            estimate = call('/api/ml/predict','POST',json=row)
            prediction(estimate['probability'], estimate['model'])
        else:
            result(report['winner'], '입력한 조건으로 생존 확률을 추정합니다.',
                   '나이와 객실 등급 등 여러 조건을 함께 봅니다. 추정 확률이 50% 이상이면 생존으로 분류합니다.')
        history = []
        for group in report['by_class']:
            k, n, total = group['pclass'], group['survived'], group['total']
            history.append((f'{k}등급', n/total, f'{n}/{total}명　{n/total:.1%}',
                            'blue' if run and k == row['Pclass'] else 'steel'))
        bars('객실 등급별 실제 생존율', history, subtitle='생존자 / 탑승객', compact=True)
        st.caption(f"학습 자료 {report['count']}명 중 {report['positives']}명이 생존했습니다. "
                   "등급별 비율에는 나이와 성별 등 다른 조건의 차이도 포함됩니다.")


def compare(report):
    winner = next(s for s in report['scores'] if s['model'] == report['winner'])
    with st.container(key='model_report',gap='xsmall'):
        section(f"타이타닉 생존 예측 · F1 1위 {winner['model']} ({winner['F1']:.4f})")
        st.caption(f"승객 {report['count']}명을 다섯 그룹으로 나눠 각 그룹을 한 번씩 검증했습니다. "
                   "막대는 0~1 범위이며, 지표별 최고점은 굵게 표시했습니다.")
        model_grid(report['scores'], report['winner'])
        st.markdown('**선정 기준**　생존자를 얼마나 잘 찾아냈는지와 생존 예측이 얼마나 정확했는지를 함께 보는 F1을 우선했습니다.')
        with st.expander('네 가지 지표 읽는 법'):
            st.markdown(
                '**Recall**　실제 생존자 중 생존으로 맞힌 비율입니다.\n\n'
                '**F1**　정밀도와 재현율의 조화평균입니다. 정밀도는 생존으로 예측한 사람 중 실제 생존자의 비율입니다.\n\n'
                '**AUROC**　생존자와 사망자를 한 명씩 뽑았을 때 모델이 생존자에게 더 높은 점수를 주는 정도입니다.\n\n'
                '**PR-AUC**　판정 기준을 바꾸며 그린 정밀도와 재현율 곡선의 아래 면적입니다.')
    reference(report)
    st.download_button('418명 비교표 내려받기', Path('data/comparison.csv').read_bytes(),
                       'comparison.csv', icon=':material/download:')


def names(records):
    df = pd.DataFrame(records).sort_values(['year','sex'])
    start, end = int(df.year.min()), int(df.year.max())
    with st.container(key='name_report',gap='xsmall'):
        section('미국 신생아 이름 · 상위 10개 이름의 비중')
        st.caption('해당 연도와 성별의 출생 기록 중 가장 많이 쓰인 이름 10개가 차지하는 비율입니다.')
        year = st.slider('비교 연도',start,end,end)
        selected = df.loc[df.year==year].set_index('sex').to_dict('index')
        year_stats(selected,year)
        df['group'] = df.sex.map({'M':'남아','F':'여아'})
        df['fraction'] = df.share / 100
        keys = ['남아','여아']
        palette = alt.Scale(domain=keys, range=['#2455ac','#ad551d'])
        enc = alt.Chart(df).encode(
            x=alt.X('year:Q', title=None, scale=alt.Scale(domain=[start,end],nice=False),
                    axis=alt.Axis(format='d',values=[start,1910,1940,1970,end],
                                  labelAngle=0,grid=False,labelPadding=9)),
            y=alt.Y('fraction:Q',title=None,scale=alt.Scale(domain=[0,.5]),
                    axis=alt.Axis(format='.0%',tickCount=6,gridColor='#e3e9f1',labelPadding=7)),
            color=alt.Color('group:N',scale=palette,legend=None),
            tooltip=[alt.Tooltip('year:Q',title='연도',format='d'),
                     alt.Tooltip('group:N',title='성별'),
                     alt.Tooltip('fraction:Q',title='상위 10개 비중',format='.2%'),
                     alt.Tooltip('top:N',title='1위 이름')])
        lines = enc.mark_line(strokeWidth=2.6,clip=True).encode(
            strokeDash=alt.StrokeDash('group:N',scale=alt.Scale(domain=keys,range=[[1,0],[6,3]]),legend=None))
        marker = alt.Chart(pd.DataFrame({'year':[year]})).mark_rule(
            color='#8995a7',strokeDash=[3,3]).encode(x='year:Q')
        points = enc.transform_filter(alt.datum.year==year).mark_circle(size=95,stroke='white',strokeWidth=1.5)
        hits = enc.mark_point(opacity=0,size=90)
        chart = ((marker+lines+points+hits).properties(height=230)
                 .configure_view(stroke=None).configure_axis(domain=False,ticks=False,labelFontSize=12,
                                                            labelColor='#445a73'))
        st.altair_chart(chart, width='stretch', theme=None)
        boys = df.loc[df.sex=='M'].set_index('year')
        st.caption(f"남아의 상위 10개 이름 비중은 {start}년 {boys.loc[start,'share']:.2f}%에서 "
                   f"{end}년 {boys.loc[end,'share']:.2f}%로 낮아졌습니다.")
