"""One loopback API per process in Community Cloud. Docker starts a separate API process."""
import os,secrets,socket,threading,time
from urllib.parse import urlparse
from dotenv import load_dotenv
import requests
import streamlit as st
import uvicorn

load_dotenv()
class ServiceError(Exception): pass

@st.cache_resource(show_spinner=False)
def api_server():
    separate=os.getenv('MOA_API_URL','').rstrip('/')
    if separate:
        if urlparse(separate).hostname not in ('127.0.0.1','localhost','::1'):
            raise ServiceError('내부 API는 로컬 주소만 허용합니다.')
        return separate
    sock=socket.socket()
    sock.bind(('127.0.0.1',0))
    port=sock.getsockname()[1]
    conf=uvicorn.Config('backend.main:app',host='127.0.0.1',port=port,access_log=False,
                        log_level='warning',log_config=None,loop='asyncio')
    server=uvicorn.Server(conf)
    worker=threading.Thread(target=server.run,kwargs={'sockets':[sock]},daemon=True)
    worker.start()
    for _ in range(450):
        if server.started:return f'http://127.0.0.1:{port}'
        if not worker.is_alive():break
        time.sleep(.1)
    raise ServiceError('FastAPI 시작에 실패했습니다. 설치 패키지와 서버 로그를 확인하세요.')

def call(path,method='GET',*,use_key=False,**kwargs):
    headers={'X-Moa-Session': st.session_state.setdefault('sid',secrets.token_hex(18))}
    if os.getenv('MOA_WEBHOOK_SECRET'):headers['X-Moa-Secret']=os.environ['MOA_WEBHOOK_SECRET']
    if use_key and st.session_state.get('gemini_key','').strip():
        key=st.session_state.gemini_key.strip()
        if not key.isascii() or any(x.isspace() for x in key) or len(key)>300:
            raise ServiceError('키 입력 형식을 확인하세요.')
        headers['X-Gemini-Key']=key
    try:
        with requests.Session() as client:
            client.trust_env=False
            resp=client.request(method,api_server()+path,headers=headers,timeout=(4,120),
                                allow_redirects=False,**kwargs)
        if not resp.ok:
            if resp.status_code in [401,404,409,413,415,422,502,503]:
                raise ServiceError(resp.json().get('detail','요청을 확인하세요.'))
            raise ServiceError(f'서버가 요청을 처리하지 못했습니다. HTTP {resp.status_code}')
        return resp.json()
    except (requests.RequestException,ValueError):
        raise ServiceError('FastAPI에 연결하지 못했습니다. 잠시 후 새로고침해 주세요.') from None
