"""Presentation shared by the five workspaces. No remote assets or JS."""
from base64 import b64encode
from html import escape
from .theme import CSS

import streamlit as st

BOOK = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40">
<rect x="3" y="2" width="33" height="36" rx="7" fill="#193962"/>
<path d="M11 2v36" stroke="#82A4D8" stroke-width="1.6"/>
<path d="M23 2h7v14l-3.5-2.8L23 16z" fill="#A8C8FF"/>
<path d="M17 22h12m-12 5h8" stroke="white" stroke-width="2.3" stroke-linecap="round"/>
</svg>"""

# Each tab keeps its Korean label even if the browser cannot display masks.
ICONS = {
    '댓글 답변': 'M6 18l-3 3V6a3 3 0 0 1 3-3h12a3 3 0 0 1 3 3v9a3 3 0 0 1-3 3H6ZM7.5 8.5h9m-9 4H13',
    '데이터 분석': 'M3 3v17h18M8 15v-5m5 5V4m5 11V8',
    '이미지 분류': 'M6 3h12a3 3 0 0 1 3 3v12a3 3 0 0 1-3 3H6a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3Zm-3 14 5-5 4 4 5-6 4 5M10 8a1.5 1.5 0 1 1-3 0 1.5 1.5 0 1 1 3 0Z',
    '객체 탐지': 'M3 8V5a2 2 0 0 1 2-2h3m8 0h3a2 2 0 0 1 2 2v3m0 8v3a2 2 0 0 1-2 2h-3m-8 0H5a2 2 0 0 1-2-2v-3M8 8h8v8H8z',
    '문서 질문': 'M11 21H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h8l5 5v2m-5-7v5h5M8 8h2m-2 4h3m8.5 4a3.5 3.5 0 1 1-7 0 3.5 3.5 0 1 1 7 0ZM19 19l3 3',
}


def uri(svg):
    return 'data:image/svg+xml;base64,' + b64encode(svg.encode()).decode()


def style():
    css = ''
    for index, path in enumerate(ICONS.values(), 1):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
               f'stroke="black" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
               f'<path d="{path}"/></svg>')
        css += f'.stButtonGroup button:nth-of-type({index}){{ --symbol:url("{uri(svg)}"); }}'
    st.html(f'<style>{CSS}{css}</style>')


def brand():
    st.html(f"""<div class="brand"><img alt="" width="35" height="35" src="{uri(BOOK)}">
        <strong>실습노트</strong><span class="course">인공지능모델운영</span>
        <span class="live"><i></i><span>FastAPI</span> 연결됨</span></div>""")


def title(name, lead='', *, model='', engine=None):
    if engine:
        model = '답변 방식 &nbsp; <b>' + ('Gemini + LangChain' if engine == 'gemini' else '로컬 검색') + '</b>'
    else:
        model = escape(model)
    tag = f'<span class="method">{model}</span>' if model else ''
    description = f'<p>{escape(lead)}</p>' if lead else ''
    st.html(f'<div class="intro"><div><h1>{escape(name)}</h1>{tag}</div>{description}</div>')


def workspace():
    with st.container(key='workspace', gap=None):
        return st.columns(2, gap='small', border=True)


def section(t, step=None):
    badge = f'<span class="step">{int(step)}</span>' if step else ''
    st.html(f'<h2 class="section">{badge}{escape(t)}</h2>',width='content')


def note(t):
    st.html('<div class="hint">' + escape(t) + '</div>')


def result(sub, heading, text='', big=False):
    st.html(f"""<div class="result"><span>{escape(sub)}</span>
        <strong class="{'huge' if big else ''}">{escape(heading)}</strong>
        {escape(text).replace(chr(10),'<br>')}</div>""")


def empty_reply():
    st.html("""<div class="waiting">
        <strong>문의 예시를 전송해 보세요.</strong>
        <p>‘주말’과 ‘운영 시간’이 들어간 댓글은 운영 시간 규정과 연결됩니다.</p>
        </div>
        <div class="examples"><strong>다른 예시 질문</strong>
        <ul><li>노트북을 빌리려면 뭐가 필요한가요?</li>
        <li>스터디룸을 예약하려면 어떻게 하나요?</li></ul></div>""")


def footer():
    st.html('<div class="foot"><b>실습노트</b><span>실습용 공개 데모</span>'
            '<span>실제 개인정보나 비공개 문서를 사용하지 마세요.</span></div>')
