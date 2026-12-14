import base64
from collections import Counter
from pathlib import Path

import pandas as pd
import streamlit as st

from .charts import bars, percent
from .client import call
from .style import title, section, result, workspace


# The original COCO labels also appear on the annotated photo.
OBJECTS = {
    'person':'사람','bicycle':'자전거','car':'자동차','motorcycle':'오토바이','airplane':'비행기',
    'bus':'버스','train':'기차','truck':'트럭','boat':'배','traffic light':'신호등','fire hydrant':'소화전',
    'stop sign':'정지 표지판','parking meter':'주차 요금기','bench':'벤치','bird':'새','cat':'고양이',
    'dog':'개','horse':'말','sheep':'양','cow':'소','elephant':'코끼리','bear':'곰','zebra':'얼룩말',
    'giraffe':'기린','backpack':'배낭','umbrella':'우산','handbag':'핸드백','tie':'넥타이','suitcase':'여행 가방',
    'frisbee':'원반','skis':'스키','snowboard':'스노보드','sports ball':'공','kite':'연','baseball bat':'야구 방망이',
    'baseball glove':'야구 글러브','skateboard':'스케이트보드','surfboard':'서핑보드','tennis racket':'테니스 라켓',
    'bottle':'병','wine glass':'와인잔','cup':'컵','fork':'포크','knife':'나이프','spoon':'숟가락','bowl':'그릇',
    'banana':'바나나','apple':'사과','sandwich':'샌드위치','orange':'오렌지','broccoli':'브로콜리','carrot':'당근',
    'hot dog':'핫도그','pizza':'피자','donut':'도넛','cake':'케이크','chair':'의자','couch':'소파',
    'potted plant':'화분','bed':'침대','dining table':'식탁','toilet':'변기','tv':'TV','laptop':'노트북',
    'mouse':'마우스','remote':'리모컨','keyboard':'키보드','cell phone':'휴대전화','microwave':'전자레인지',
    'oven':'오븐','toaster':'토스터','sink':'싱크대','refrigerator':'냉장고','book':'책','clock':'시계',
    'vase':'꽃병','scissors':'가위','teddy bear':'곰 인형','hair drier':'헤어드라이어','toothbrush':'칫솔'
}


def classification(out):
    group = [('고양이',out['cat']),('개',out['dog']),('기타',out['other'])]
    best = max(out['cat'],out['dog'])
    if best < .25:
        result('판정', out['label'], '개와 고양이의 확률이 모두 25% 미만입니다.')
    else:
        result('판정', f"{out['label']}　{percent(best)}")
    bars('종류별 확률', [(name,p,percent(p),'blue' if name==out['label'] else 'slate')
                      for name,p in group],compact=True)
    bars('세부 분류 상위 3개', [(r['name'],r['p'],percent(r['p']),'steel') for r in out['top']])
    st.caption('사진 중앙을 1,000개 종류로 분류한 뒤 개와 고양이에 해당하는 세부 확률을 각각 합산합니다.')


def detection(out, threshold):
    items = sorted(out['objects'],key=lambda i:i['p'],reverse=True)
    section(f'탐지 결과 · {len(items)}개', 2)
    if not items:
        st.info(f'신뢰도 {threshold:.0%} 이상인 물체가 없습니다. 기준을 낮추거나 다른 사진을 선택하세요.')
        return
    st.image(base64.b64decode(out['preview']),width='stretch')
    counts = Counter(i['name'] for i in items)
    seen = Counter()
    rows = []
    for item in items[:5]:
        name,score = item['name'],item['p']
        seen[name] += 1
        label = OBJECTS.get(name,name)
        if counts[name] > 1:
            label += f' {seen[name]}'
        rows.append((label,score,percent(score),'blue'))
    bars('물체별 신뢰도' if len(items)<=5 else '신뢰도 상위 5개',rows,
         subtitle=f'표시 기준 {threshold:.0%} 이상', compact=True)
    with st.expander(f'전체 {len(items)}개 위치와 신뢰도'):
        st.dataframe(pd.DataFrame([{'물체':OBJECTS.get(i['name'],i['name']),
            '사진 표기':i['name'],'신뢰도':percent(i['p']),'위치 (픽셀)':str(i['box'])}
            for i in items]),hide_index=True,width='stretch')
        st.caption('좌표는 왼쪽 위와 오른쪽 아래 모서리의 가로·세로 위치입니다.')


def show(detect):
    if detect:
        title('객체 탐지','사진에서 물체를 찾고, 설정한 신뢰도 이상인 물체에만 상자를 그립니다.',model='YOLOv8 Nano')
    else:
        title('이미지 분류','사진의 중심 부분을 보고 개와 고양이 중 어느 쪽에 가까운지 판단합니다.',model='ResNet-18')
    a,b = workspace()
    with a:
        section('사진과 탐지 조건' if detect else '사진 선택',1)
        choice = st.selectbox('예제 사진',['고양이','커피와 식탁'],index=int(detect),key='example'+str(detect))
        up = st.file_uploader('내 사진으로 교체',['png','jpg','jpeg','webp'],key='upload'+str(detect))
        path = Path('data')/('coffee.png' if choice=='커피와 식탁' else 'chelsea.png')
        body = up.getvalue() if up else path.read_bytes()
        threshold = st.slider('최소 신뢰도',10,95,35,5,format='%d%%')/100 if detect else .35
        go = st.button('객체 찾기' if detect else '사진 분류하기',type='primary',width='stretch',
                       icon=':material/center_focus_strong:' if detect else ':material/image:')
        try:
            st.image(body,width='stretch')
        except Exception:
            st.warning('사진 파일을 확인하세요.')
            return
        if not up:
            st.caption('예제 사진 · scikit-image / Stefan van der Walt, Rachel Michetti · CC0')
    with b:
        if not go:
            section('탐지 결과' if detect else '분류 결과',2)
            if detect:
                result('표시 기준',f'신뢰도 {threshold:.0%} 이상','같은 물체에 상자가 여러 개 겹치면 신뢰도가 높은 상자를 남깁니다.')
            else:
                result('판정 기준','개와 고양이의 확률을 비교합니다.','둘 중 더 높은 값을 선택하고, 두 값 모두 25% 미만이면 ‘기타 또는 불확실’로 분류합니다.')
            return
        with st.spinner('이미지 분석 중'):
            task = 'detect' if detect else 'classify'
            out = call(f'/api/vision/{task}?threshold={threshold}','POST',files={'file':('photo',body)})
        if detect:
            detection(out,threshold)
        else:
            section('분류 결과',2)
            classification(out)
