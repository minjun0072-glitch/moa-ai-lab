import re,secrets,time
from collections import Counter
from datetime import datetime,timedelta,timezone
import pandas as pd
import streamlit as st
from .style import section,title,result,workspace,empty_reply
from .charts import bars,comment_stats
from .client import call

LABEL={'pending':'대기','processing':'처리 중','completed':'완료','failed':'실패','paused':'보류'}

def show(engine):
    title('댓글 답변','댓글 속 단어로 가상 학습 공간 ‘모아스터디’의 이용 규정을 찾아 답변 초안을 만듭니다.',engine=engine)
    prefs=call('/api/settings')
    with st.expander('자동 답변 설정  ·  '+('사용 중' if prefs['enabled'] else '꺼짐')+'  ·  '+prefs['tone']):
        a,b,c=st.columns([1.5,2,1],vertical_alignment='bottom')
        enabled=a.toggle('자동 답변',value=prefs['enabled'],key='auto_reply')
        tone=b.selectbox('답변 말투',['친절하게','간결하게'],index=int(prefs['tone']=='간결하게'),key='tone')
        if c.button('설정 저장',width='stretch'):
            call('/api/settings','PATCH',json={'enabled':enabled,'tone':tone})
            st.rerun()
        st.caption('자동 답변을 끄면 새 댓글만 저장합니다. 답변은 실제 사이트에 게시되지 않습니다.')
    left,right=workspace()
    with left:
        with st.form('comment',border=False):
            section('새 댓글 보내기',1)
            col1,col2=st.columns(2)
            author=col1.text_input('작성자',value='방문자',max_chars=40)
            post=col2.text_input('게시글 ID',value='study-01',max_chars=64)
            content=st.text_area('문의 내용',value='주말에도 문을 여나요? 평일 운영 시간도 궁금해요.',height=98,max_chars=1200)
            st.caption('전송할 때마다 새 댓글로 접수됩니다. 개인정보는 입력하지 마세요.')
            send=st.form_submit_button('웹훅으로 전송',type='primary',width='stretch',icon=':material/send:')
        if send:
            cid='c-'+secrets.token_hex(4)
            reply=call('/webhook/comment','POST',json=dict(comment_id=cid,post_id=post,author=author,
                         content=content,engine=engine),use_key=engine=='gemini')
            st.session_state['latest_id']=cid
            st.session_state['selected_cid']=cid
            st.session_state['receipt']=reply
        if st.session_state.get('receipt'):
            with st.expander('FastAPI 접수 응답 · HTTP 202'):
                st.json(st.session_state['receipt'])
    with right:
        with st.container(horizontal=True,horizontal_alignment='distribute',
                          vertical_alignment='center',gap='xsmall',key='result_head'):
            section('답변 초안',2)
            st.button('새로고침',icon=':material/refresh:',type='tertiary')
        rows=call('/api/comments')
        if rows and rows[0]['status'] in ('processing','pending'):
            with st.spinner('근거를 찾아 답변을 준비하고 있습니다.'):
                for _ in range(14 if rows[0]['engine']=='gemini' else 4):
                    time.sleep(.4)
                    rows=call('/api/comments')
                    if rows[0]['status'] not in ('processing','pending'): break
        if not rows:
            if prefs['enabled']:
                empty_reply()
            else:
                st.info('자동 답변이 꺼져 있습니다. 접수한 댓글은 보류 상태로 저장됩니다.')
        else:
            by_id={r['comment_id']:r for r in rows}
            selected=st.selectbox('댓글 선택',options=list(by_id),format_func=lambda c:
                       f"{by_id[c]['author']} · {c} · {LABEL[by_id[c]['status']]}",key='selected_cid')
            r=by_id[selected]
            st.text(r['content'])
            if r['status']=='completed':
                method='Gemini' if r['engine']=='gemini' else '로컬 FAQ'
                result(method+' · '+r['intent'],r['answer'])
                topics=' · '.join(re.findall(r'^\[([^\]]+)\]',r['evidence'],re.MULTILINE))
                with st.expander(f"참고한 규정 · {topics} ({r['tool']})"):
                    st.text(r['evidence'])
            elif r['status'] in ('paused','failed'):
                if r['error']: st.error(r['error'])
                else:st.info('자동 답변을 꺼서 보류했습니다. 설정에서 켠 뒤 다시 처리할 수 있습니다.')
                if st.button('다시 처리',disabled=not prefs['enabled']):
                    call(f'/api/comments/{selected}/retry','POST',use_key=r['engine']=='gemini')
                    st.rerun()
            else:st.info('답변 처리 중입니다. 잠시 후 새로고침을 누르세요.')
            with st.expander('입력값과 처리 상태 보기'):st.json(r)
    if not rows:
        return
    with st.container(key='comment_report',gap='xsmall'):
        comment_stats(rows,LABEL)
        counts=Counter(r['intent'] for r in rows if r['status']=='completed')
        if len(counts)>1:
            n=sum(counts.values())
            bars('댓글 유형',[(name,v/n,f'{v}건　{v/n:.0%}','steel')
                             for name,v in counts.most_common()],subtitle=f'답변 완료 {n}건 기준',compact=True)
        st.dataframe(pd.DataFrame([{'접수 시각':datetime.fromisoformat(r['received']).astimezone(
          timezone(timedelta(hours=9))).strftime('%H:%M:%S'),'상태':LABEL[r['status']],'작성자':r['author'],
          '댓글':r['content'],'답변 초안':r['answer'],'게시글':r['post_id']} for r in rows]),
          hide_index=True,width='stretch',height=min(270,38+35*len(rows)))
        st.caption('현재 연결의 최근 100건 기준입니다. 브라우저를 새로 열면 새 세션이 시작됩니다.')
