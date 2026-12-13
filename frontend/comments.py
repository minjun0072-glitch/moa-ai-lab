import secrets,time
from datetime import datetime,timedelta,timezone
import pandas as pd
import streamlit as st
from .style import section,title,result,note
from .client import call

LABEL={'pending':'대기','processing':'처리 중','completed':'완료','failed':'실패','paused':'보류'}

def show(engine):
    title('01','COMMENT DESK','댓글 답변','가상의 학습 공간 ‘모아스터디’에 들어온 문의를 접수하고, FAQ에 근거한 답변 초안을 만듭니다.')
    prefs=call('/api/settings')
    with st.expander('자동 답변 설정  ·  '+('사용 중' if prefs['enabled'] else '꺼짐')+'  ·  '+prefs['tone']):
        a,b,c=st.columns([1.5,2,1],vertical_alignment='bottom')
        enabled=a.toggle('자동 답변',value=prefs['enabled'],key='auto_reply')
        tone=b.selectbox('답변 말투',['친절하게','간결하게'],index=int(prefs['tone']=='간결하게'),key='tone')
        if c.button('설정 저장',width='stretch'):
            call('/api/settings','PATCH',json={'enabled':enabled,'tone':tone})
            st.rerun()
        st.caption('자동 답변을 끄면 새 댓글만 저장합니다. 답변은 실제 사이트에 게시되지 않습니다.')
    left,right=st.columns([1,1.1],gap='medium')
    with left:
        with st.form('comment'):
            section('새 댓글 보내기')
            col1,col2=st.columns(2)
            author=col1.text_input('작성자',value='방문자',max_chars=40)
            post=col2.text_input('게시글 ID',value='study-01',max_chars=64)
            content=st.text_area('문의 내용',value='주말에도 문을 여나요? 평일 운영 시간도 궁금해요.',height=98,max_chars=1200)
            st.caption('개인정보를 입력하지 마세요. 전송할 때마다 새 댓글 ID를 만듭니다.')
            send=st.form_submit_button('웹훅으로 전송',type='primary',width='stretch')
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
        top,action=st.columns([3,1.3],vertical_alignment='center')
        with top:section('접수 결과와 답변 초안')
        action.button('새로고침',width='stretch')
        rows=call('/api/comments')
        if rows and rows[0]['status'] in ('processing','pending'):
            with st.spinner('근거를 찾아 답변을 준비하고 있습니다.'):
                for _ in range(14 if rows[0]['engine']=='gemini' else 4):
                    time.sleep(.4)
                    rows=call('/api/comments')
                    if rows[0]['status'] not in ('processing','pending'): break
        if not rows:
            result('시작하기','첫 문의를 보내 보세요.','왼쪽의 예시를 전송하면 접수 결과와 FAQ 근거가 여기에 표시됩니다.')
            st.markdown('**다른 예시 질문**')
            st.write('노트북은 몇 시간 빌릴 수 있나요?')
            st.write('스터디룸을 예약하려면 어떻게 하나요?')
            note('댓글 수신 → 중복 확인 → FAQ 조회 → 초안 저장')
        else:
            by_id={r['comment_id']:r for r in rows}
            selected=st.selectbox('댓글 선택',options=list(by_id),format_func=lambda c:
                       f"{by_id[c]['author']} · {c} · {LABEL[by_id[c]['status']]}",key='selected_cid')
            r=by_id[selected]
            st.text(r['content'])
            if r['status']=='completed':
                result('Gemini 생성' if r['engine']=='gemini' else '로컬 FAQ · 규칙 기반',r['intent']+' 답변',r['answer'])
                st.caption('실행 도구 · '+r['tool']+'  /  '+r['evidence'])
            elif r['status'] in ('paused','failed'):
                if r['error']: st.error(r['error'])
                else:st.info('자동 답변을 꺼서 보류했습니다. 설정에서 켠 뒤 다시 처리할 수 있습니다.')
                if st.button('다시 처리',disabled=not prefs['enabled']):
                    call(f'/api/comments/{selected}/retry','POST',use_key=r['engine']=='gemini')
                    st.rerun()
            else:st.info('답변 처리 중입니다. 잠시 후 새로고침을 누르세요.')
            with st.expander('입력값과 처리 상태 보기'):st.json(r)
    with st.container():
        cols=st.columns(4)
        for col,lab,num in zip(cols,['전체 댓글','처리 중 · 대기','완료','실패 · 보류'],
          [len(rows),sum(r['status'] in ['processing','pending'] for r in rows),
           sum(r['status']=='completed' for r in rows),sum(r['status'] in ['failed','paused'] for r in rows)]):
            col.metric(lab,f'{num}건')
        if rows:
            section('최근 댓글 내역')
            st.dataframe(pd.DataFrame([{'접수 시각':datetime.fromisoformat(r['received']).astimezone(
              timezone(timedelta(hours=9))).strftime('%H:%M:%S'),'상태':LABEL[r['status']],'작성자':r['author'],
              '댓글':r['content'],'답변 초안':r['answer'],'게시글':r['post_id']} for r in rows]),hide_index=True,width='stretch')
        st.caption('현재 연결의 최근 100건 기준입니다. 브라우저를 새로 열면 새 세션이 시작됩니다.')
