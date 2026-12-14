import streamlit as st
import pandas as pd
import altair as alt
from pathlib import Path
from .style import title,section,result,note,workspace
from .client import call

def show():
    title('데이터 분석','타이타닉 생존 확률을 예측하고 모델을 비교하거나, 영화 평점과 신생아 이름 통계를 살펴보세요.')
    menu=st.radio('분석 선택',['생존 예측','모델 비교','영화 평점','신생아 이름'],horizontal=True,label_visibility='collapsed')
    if menu in ['영화 평점','신생아 이름']:
        eda(call('/api/ml/eda'),menu)
        return
    r=call('/api/ml/report')
    if menu=='모델 비교':
        section('Titanic · 891명에 대한 5겹 교차검증')
        st.dataframe(pd.DataFrame(r['scores']).round(4),hide_index=True,width='stretch')
        note('같은 5개 분할에서 각 승객을 한 번씩 검증했습니다. F1이 가장 높은 XGBoost를 선택했습니다. AUROC는 랜덤 포레스트가 근소하게 높았습니다.')
        section('별도 시험 데이터 · 418명')
        st.dataframe(pd.DataFrame([dict(model=r['winner'],**r['reference'])]).round(4),hide_index=True,width='stretch')
        st.write('과제 기준 파일 genderclassmodel.csv와 371명 일치 · 47명 불일치')
        st.caption('두 번째 표는 기준 모델과의 비교입니다. 실제 생존 결과로 평가한 성능은 위 교차검증 표를 봅니다. PR-AUC는 사다리꼴 적분, AP는 평균 정밀도입니다.')
        st.download_button('418명 비교표 내려받기',Path('data/comparison.csv').read_bytes(),'comparison.csv')
        return
    a,b=workspace()
    with a:
        with st.form('passenger',border=False):
            section('탑승객 정보',1)
            l,h=st.columns(2)
            row=dict(Pclass=l.selectbox('객실 등급',[1,2,3],index=2),Sex=h.selectbox('성별',['male','female'],format_func=lambda x:'남성' if x=='male' else '여성'),
                     Age=l.number_input('나이',1,99,26),Fare=h.number_input('운임',0.,1000.,15.),
                     SibSp=l.number_input('형제·배우자 수',0,12,0),Parch=h.number_input('부모·자녀 수',0,12,0),
                     Title=l.selectbox('호칭',['Mr','Mrs','Miss','Master','Rare']),Embarked=h.selectbox('탑승 항구',['S','C','Q']))
            run=st.form_submit_button('생존 확률 예측',type='primary',width='stretch',icon=':material/analytics:')
    with b:
        section('예측 결과',2)
        if run:
            x=call('/api/ml/predict','POST',json=row)
            p=x['probability']
            result('XGBoost · 생존 추정 확률',f'{p:.1%}','모델 판정 · '+('생존' if x['prediction'] else '사망'),True)
            st.progress(p)
        else:result('XGBoost','어떤 승객이 생존했을까요?','먼저 기본값으로 예측하고 객실 등급만 1등급으로 바꿔 보세요.')
        section('모델을 선택한 기준')
        st.write('6개 모델 중 교차검증 F1이 가장 높았습니다. 확률 50%를 경계로 생존 여부를 분류합니다.')
        st.caption('891명 학습 · 생존 342명 · 나이 결측 177건')
        note('이 수치는 과거 자료에서 학습한 추정치입니다. 변수 하나가 생존의 원인임을 입증하지 않습니다.')

def eda(d,menu):
    a,b,c=st.columns(3)
    if menu=='영화 평점':
        a.metric('평점 수',f"{d['ratings']:,}");b.metric('이용자',f"{d['users']:,}");c.metric('평균 평점',f"{d['average']:.2f} / 5")
        section('MovieLens 1M · 장르별 평균 평점')
        df=pd.DataFrame(d['genres'])
        chart=alt.Chart(df).mark_bar(color='#3666AD',cornerRadiusEnd=3).encode(
            x=alt.X('mean:Q',title='평균 평점',scale=alt.Scale(domain=[0,5])),
            y=alt.Y('genre:N',sort='-x',title=None),tooltip=['genre','mean','size']).properties(height=360)
        st.altair_chart(chart,width='stretch')
        note('필름 누아르 4.075점, 공포 3.215점입니다. 복합 장르 영화는 각 장르에 포함되므로 장르별 건수의 합은 전체 평점 수보다 큽니다.')
        st.caption('자료 · GroupLens Research, University of Minnesota. 표본의 장르 선호와 평가 참여 차이에 유의하세요.')
    else:
        df=pd.DataFrame(d['names'])
        year=st.slider('비교 연도',1880,2010,2010)
        part=df[df.year==year]
        section('미국 신생아 이름 · 성별 상위 10개 이름이 차지하는 비율')
        st.line_chart(df.pivot(index='year',columns='sex',values='share').rename(columns={'F':'여아','M':'남아'}),color=['#2455AC','#AC551B'],height=280,y_label='비율 (%)')
        for col,(_,r) in zip(st.columns(2),part.iterrows()):
            col.metric(f"{year}년 {'여아' if r.sex=='F' else '남아'} · 1위 {r.top}",f'{r.share:.2f}%')
        note('남아의 상위 10개 이름 비중은 1880년 44.22%에서 2010년 8.96%로 낮아졌습니다. 분모는 해당 연도와 성별로 자료에 기록된 출생 수입니다.')
