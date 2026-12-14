import re
from html import escape
from pathlib import Path

import streamlit as st

from .charts import bars
from .client import call
from .style import section, title, result, workspace


def answers(out):
    sources = out['sources']
    answer = out['answer']
    if not sources:
        result('답변 보류', answer, '문서에 실제로 쓰인 단어를 넣어 다시 질문해 보세요.')
        return
    local = out['engine']=='local'
    result('원문 발췌' if local else 'Gemini 답변',answer)
    citations = set(re.findall(r'\[(\d+)\]',answer))
    passage = re.sub(r'\s*\[\d+\]\s*$','',answer) if local else ''
    section('참고한 원문')
    if len(sources)>1:
        bars('질문과의 유사도',[(f"근거 [{s['chunk']}]",s['score'],f"{s['score']:.3f}",
                            'blue' if str(s['chunk']) in citations else 'slate') for s in sources],
             subtitle='0~1',compact=True)
    for source in sources:
        num = source['chunk']
        cited = str(num) in citations
        label = f"[{num}]　{source['page']}쪽"
        if len(sources)==1:
            label += f"　·　유사도 {source['score']:.3f}"
        if cited:
            label += '　·　답변에 인용'
        with st.expander(label, expanded=False):
            raw = source['text']
            if cited and passage and passage in raw:
                before,_,after = raw.partition(passage)
                body = escape(before)+'<mark>'+escape(passage)+'</mark>'+escape(after)
            else:
                body = escape(raw)
            st.html('<div class="source-text">'+body+'</div>')
    st.caption(f"전체 {out['n']}개 구간 중 {len(sources)}개를 찾았습니다. 유사도는 질문과 원문에 겹치는 글자 조합을 바탕으로 계산합니다.")


def show(engine):
    title('문서 질문','질문과 관련된 구간을 찾아 답변과 원문 위치를 함께 보여줍니다.',engine=engine)
    a,b = workspace()
    example = Path('data/guide.txt')
    with a:
        section('문서와 질문',1)
        doc = st.file_uploader('문서 선택 · 최대 4MB, PDF 30쪽, 48,000자',['txt','md','pdf'],max_upload_size=4)
        if not doc:
            with st.expander('기본 문서 · 모아스터디 이용 안내'):
                st.text(example.read_text(encoding='utf8'))
        q = st.text_input('질문','분실물은 며칠간 보관하나요?',max_chars=600)
        go = st.button('문서에서 찾기',type='primary',width='stretch',icon=':material/search:')
    with b:
        section('답변과 출처',2)
        if go:
            with st.spinner('문서 근거 검색 중'):
                out = call('/api/rag','POST',files={'file':(doc.name,doc.getvalue()) if doc else (example.name,example.read_bytes())},
                           data={'question':q,'engine':engine},use_key=engine=='gemini')
            answers(out)
        else:
            method = '가장 가까운 원문 한 문장을 발췌합니다.' if engine=='local' else 'Gemini가 검색한 구간을 바탕으로 답변을 작성합니다.'
            result('문서 검색',method,'질문과 가까운 구간을 최대 3개까지 찾고, 근거가 부족하면 답변을 보류합니다.')
