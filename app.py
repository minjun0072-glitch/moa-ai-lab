"""Streamlit Community Cloud entry point."""
import streamlit as st
import time
from frontend.style import BOOK, style, brand, footer
from frontend.client import ServiceError,call

st.set_page_config(page_title='실습노트',page_icon=BOOK,layout='wide')
style()
with st.container(key='masthead',gap=None):
    a,c=st.columns([5,1], vertical_alignment='center')
    navigation=st.container()
try:
    if 'health' not in st.session_state:
        with st.spinner('FastAPI를 연결하고 있습니다.'):
            st.session_state.health=call('/health')
    health=st.session_state.health
    with a:brand()
    with c:
        with st.popover('AI 연결 설정',icon=':material/tune:',width='stretch'):
            st.markdown('**댓글·문서 답변 방식**')
            mode=st.radio('생성 방식',['로컬','Gemini'],horizontal=True,key='provider',label_visibility='collapsed')
            st.caption('로컬에서는 규정 조회와 문장 발췌를 사용합니다. Gemini 선택 시 해당 댓글 또는 질문과 근거가 Google로 전송됩니다.')
            if mode=='Gemini':
                st.text_input('Gemini API 키',type='password',key='gemini_key',max_chars=300,
                          placeholder='서버 키 사용 가능' if health['server_key'] else '현재 세션에서만 사용')
                st.caption('모델 · '+health['model']+'  /  공유 PC에서는 사용 후 탭을 닫아 주세요.')
    engine='local' if mode=='로컬' else 'gemini'
    options=['댓글 답변','데이터 분석','이미지 분류','객체 탐지','문서 질문']
    page=navigation.segmented_control('실습 메뉴',options,default=options[0],required=True,
                        key='module',label_visibility='collapsed',width='stretch')
    if page in (options[0],options[4]):
        if engine=='gemini' and not (st.session_state.get('gemini_key') or health['server_key']):
            st.warning('오른쪽 위 AI 연결 설정에 Gemini 키를 입력하세요. 키 없이 시험하려면 로컬을 선택하세요.')
    if page==options[0]:
        from frontend.comments import show
        show(engine)
    elif page==options[1]:
        from frontend.analysis import show
        show()
    elif page in options[2:4]:
        from frontend.images import show
        show(page==options[3])
    else:
        from frontend.documents import show
        show(engine)
    footer()
except ServiceError as e:
    st.error(str(e))
    if st.button('다시 연결'):
        st.session_state.pop('health',None)
        st.rerun()
