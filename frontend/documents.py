from pathlib import Path
import streamlit as st
from .client import call
from .style import section,title,note,result,workspace

def show(engine):
    title('문서 질문','예제 안내문이나 올린 문서에 대해 질문하고, 답변의 근거가 된 문장을 확인하세요.',engine=engine)
    a,b=workspace()
    example=Path('data/guide.txt')
    with a:
        section('문서와 질문',1)
        doc=st.file_uploader('문서 선택 · 최대 4MB, PDF 30쪽, 48,000자',['txt','md','pdf'],max_upload_size=4)
        if not doc:
            st.caption('파일을 선택하지 않으면 모아스터디 안내문으로 연습합니다.')
            with st.expander('예제 안내문 읽기'):st.text(example.read_text(encoding='utf8'))
        q=st.text_input('질문','분실물은 며칠간 보관하나요?',max_chars=600)
        go=st.button('문서에서 찾기',type='primary',width='stretch',icon=':material/search:')
        note('문서를 최대 420자로 나누고 이웃 조각에 60자를 겹칩니다. 질문과 유사한 조각을 최대 3개 선택합니다.')
    with b:
        section('답변과 출처',2)
        if go:
            with st.spinner('문서 근거 검색 중'):
                out=call('/api/rag','POST',files={'file':(doc.name,doc.getvalue()) if doc else (example.name,example.read_bytes())},
                         data={'question':q,'engine':engine},use_key=engine=='gemini')
            name={'gemini':'Gemini 생성','local':'로컬 문장 발췌','abstain':'답변 보류'}[out['engine']]
            result(name,out['answer'])
            st.caption(f"전체 {out['n']}조각 중 관련 근거 {len(out['sources'])}개")
            for s in out['sources']:
                with st.expander(f"[{s['chunk']}] {s['page']}쪽 · 코사인 유사도 {s['score']:.3f}",expanded=True):
                    st.text(s['text'])
        else:result('LangChain · 벡터 검색','문서에서 근거부터 찾습니다.','관련 문장이 없으면 답변을 보류합니다. 로컬은 원문을 발췌하고 Gemini는 찾은 내용을 토대로 답합니다.')
