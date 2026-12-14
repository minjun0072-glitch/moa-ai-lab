import base64
from pathlib import Path
import streamlit as st
import pandas as pd
from .client import call
from .style import title,section,result,note,workspace

def show(detect):
    if detect:title('객체 탐지','사진 속 여러 물체의 위치와 탐지 신뢰도를 확인하세요.',model='YOLOv8 Nano')
    else:title('이미지 분류','사진 한 장이 개와 고양이 중 어느 쪽에 더 가까운지 확인하세요.',model='ResNet-18')
    a,b=workspace()
    with a:
        section('사진과 탐지 조건' if detect else '사진 선택',1)
        choice=st.selectbox('예제 사진',['고양이','커피와 식탁'],index=int(detect),key='example'+str(detect))
        up=st.file_uploader('내 사진으로 교체',['png','jpg','jpeg','webp'],key='upload'+str(detect))
        path=Path('data')/('coffee.png' if choice=='커피와 식탁' else 'chelsea.png')
        body=up.getvalue() if up else path.read_bytes()
        threshold=st.slider('최소 신뢰도',.10,.95,.35,.05) if detect else .35
        go=st.button('객체 찾기' if detect else '사진 분류하기',type='primary',width='stretch',
                     icon=':material/center_focus_strong:' if detect else ':material/image:')
        try:st.image(body,width='stretch')
        except Exception:st.warning('사진 파일을 확인하세요.');return
        st.caption('예제 · scikit-image / Stefan van der Walt, Rachel Michetti · CC0')
    with b:
        section('탐지 결과' if detect else '분류 결과',2)
        if not go:
            result('직접 실험하기','예제 사진으로 시작하세요.','원하는 사진도 올릴 수 있습니다. 처음 실행할 때 모델을 준비하는 데 시간이 걸립니다.')
            note('임계값을 높이면 확신이 낮은 상자는 사라집니다.' if detect else '한 장의 중심을 잘라 ImageNet 1,000개 클래스로 분류합니다.')
            return
        with st.spinner('이미지 분석 중'):
            task='detect' if detect else 'classify'
            out=call(f'/api/vision/{task}?threshold={threshold}','POST',files={'file':('photo',body)})
        if detect:
            items=out['objects']
            st.image(base64.b64decode(out['preview']),width='stretch')
            section(f'탐지 결과 · {len(items)}개')
            if items:st.dataframe(pd.DataFrame([{'객체':i['name'],'신뢰도':f"{i['p']:.1%}",'위치 (픽셀)':str(i['box'])} for i in items]),hide_index=True,width='stretch')
            else:st.info('탐지 결과가 없습니다. 임계값을 낮춰 보세요.')
        else:
            result('사진 분류 결과',out['label'],'관련 품종의 확률을 합산한 결과입니다.')
            for k,name in [('cat','고양이'),('dog','개'),('other','기타')]:
                st.progress(min(1.,out[k]),text=f'{name}  {out[k]:.1%}')
            section('상위 3개 세부 클래스')
            for item in out['top']:st.write(f"{item['name']}  ·  {item['p']:.1%}")
            st.caption('개와 고양이 중 높은 쪽이 25% 미만이면 기타 또는 불확실로 표시합니다.')
