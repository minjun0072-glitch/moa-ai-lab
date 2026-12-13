"""FastAPI controller. Both the local and hosted UI call these HTTP routes."""
from typing import Annotated,Literal
from pathlib import Path
from secrets import compare_digest
import os, logging, json
from functools import lru_cache
from dotenv import load_dotenv
from fastapi import (FastAPI, BackgroundTasks, HTTPException, Header, File, UploadFile,
                     Form, Depends, Query)
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.concurrency import run_in_threadpool

load_dotenv()
from . import ml
from .agent import generate
from .generation import MODEL,GenerationError
from .storage import Store
from .schemas import Comment,Preferences,Passenger,Engine

app=FastAPI(title='Moa Lab API',version='1.0')
store=Store()
logger=logging.getLogger('moa')
Session=Annotated[str,Header(alias='X-Moa-Session',pattern=r'^[A-Za-z0-9_-]{12,70}$')]
Gemini=Annotated[str,Header(alias='X-Gemini-Key',max_length=300)]
DEFAULT='local-demo-001'

@app.exception_handler(RequestValidationError)
async def validation(request,exc):
    fields=['.'.join(str(a) for a in e['loc']) for e in exc.errors()[:5]]
    return JSONResponse(status_code=422,content={'detail':'입력값을 확인하세요. '+', '.join(fields)})

def authorize(x_moa_secret:str=Header(default='')):
    expected=os.getenv('MOA_WEBHOOK_SECRET','')
    if expected and not compare_digest(expected.encode(),x_moa_secret.encode()):
        raise HTTPException(401,'웹훅 인증을 확인하세요.')

@app.get('/health')
def health():
    return dict(ok=True,model=MODEL,server_key=bool(os.getenv('GEMINI_API_KEY')))

def process(sid,cid,key):
    if not store.state(sid,cid,'pending','processing'):return
    try:
        r=store.get(sid,cid)
        out=generate(r['content'],r['tone'],r['engine'],key)
        store.state(sid,cid,'processing','completed',**{k:out[k] for k in ('answer','tool','evidence','intent')})
    except GenerationError as e:
        store.state(sid,cid,'processing','failed',error=str(e))
    except Exception as e:
        logger.warning('Comment processing error (%s)',type(e).__name__)
        store.state(sid,cid,'processing','failed',error='도구 또는 답변 처리에 실패했습니다. 다시 시도하세요.')

@app.post('/webhook/comment',status_code=202,dependencies=[Depends(authorize)])
def receive(body:Comment,tasks:BackgroundTasks,sid:Session=DEFAULT,key:Gemini=''):
    created,row=store.put(sid,body)
    if created and row['status']=='pending':tasks.add_task(process,sid,body.comment_id,key)
    return dict(accepted=True,comment_id=body.comment_id,status=row['status'],duplicate=not created)

@app.get('/api/comments')
def history(sid:Session=DEFAULT):return store.get(sid)

@app.get('/api/comments/{cid}')
def detail(cid:str,sid:Session=DEFAULT):
    row=store.get(sid,cid)
    if row is None:raise HTTPException(404,'해당 댓글이 없습니다.')
    return row

@app.post('/api/comments/{cid}/retry',status_code=202,dependencies=[Depends(authorize)])
def retry(cid:str,tasks:BackgroundTasks,sid:Session=DEFAULT,key:Gemini=''):
    row=detail(cid,sid)
    if not store.settings(sid)['enabled']:raise HTTPException(409,'먼저 자동 답변을 켜세요.')
    if row['status'] not in ('failed','paused') or not store.state(sid,cid,row['status'],'pending',error=''):
        raise HTTPException(409,'실패 또는 보류한 댓글만 다시 처리할 수 있습니다.')
    tasks.add_task(process,sid,cid,key)
    return dict(accepted=True,comment_id=cid,status='pending')

@app.get('/api/settings')
def read_settings(sid:Session=DEFAULT):return store.settings(sid)
@app.patch('/api/settings')
def write_settings(body:Preferences,sid:Session=DEFAULT):
    return store.settings(sid,body.model_dump(exclude_none=True))

@app.get('/api/ml/report')
def results():return ml.report()
@app.get('/api/ml/eda')
@lru_cache(maxsize=1)
def eda():return json.loads((ml.DATA/'eda.json').read_text(encoding='utf-8'))
@app.post('/api/ml/predict')
def predict(body:Passenger):return ml.predict(body.model_dump())

async def limited(upload,limit):
    body=await upload.read(limit+1)
    if len(body)>limit:raise HTTPException(413,'파일 크기 제한을 초과했습니다.')
    if not body:raise HTTPException(422,'빈 파일입니다.')
    return body

def infer(body,mode,threshold):
    from . import vision
    try:
        im=vision.read_image(body)
        return vision.classify(im) if mode=='classify' else vision.detect(im,threshold)
    except ValueError as e:raise HTTPException(422,str(e)) from None
    except Exception as e:
        logger.warning('Vision inference error (%s)',type(e).__name__)
        raise HTTPException(503,'모델을 준비하지 못했습니다. 인터넷 연결 및 모델 파일을 확인하세요.') from None

@app.post('/api/vision/{mode}')
async def image(mode:Literal['classify','detect'],file:UploadFile=File(...),
                threshold:float=Query(.35,ge=.1,le=.95)):
    return await run_in_threadpool(infer,await limited(file,8*1024*1024),mode,threshold)

@app.post('/api/rag')
async def query(file:UploadFile=File(...),question:str=Form(...,min_length=2,max_length=600),
                engine:Engine=Form('local'),key:Gemini=''):
    from .rag import ask
    kind=Path(file.filename or '').suffix.lower().lstrip('.')
    if kind not in ('pdf','txt','md'):raise HTTPException(415,'PDF, TXT, MD 문서를 선택하세요.')
    if len(question.strip())<2:raise HTTPException(422,'질문을 입력하세요.')
    body=await limited(file,4*1024*1024)
    try:return await run_in_threadpool(ask,body,kind,question.strip(),engine,key)
    except GenerationError as e:raise HTTPException(502,str(e)) from None
    except ValueError as e:raise HTTPException(422,str(e)) from None
