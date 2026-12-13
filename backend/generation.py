"""Gemini is called only after explicit selection. Secrets never enter SQLite."""
import os
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

GEMINI_URL = 'https://generativelanguage.googleapis.com/v1beta/openai/'
MODEL = os.getenv('GEMINI_MODEL','gemini-3.1-flash-lite')

class GenerationError(RuntimeError):
    pass

def compose(system, payload, key):
    token = (key or os.getenv('GEMINI_API_KEY','')).strip()
    if not token:
        raise GenerationError('Gemini API 키가 필요합니다. 연결 설정을 확인하세요.')
    try:
        # ChatOpenAI는 클라이언트다. 실제 요청은 Google의 호환 API만 이용한다.
        llm = ChatOpenAI(model=MODEL, api_key=token, base_url=GEMINI_URL,
                         max_retries=1, timeout=30, temperature=0.2)
        template=ChatPromptTemplate.from_messages([('system',system),('human','{payload}')])
        output=(template | llm | StrOutputParser()).invoke({'payload':payload}).strip()
        if not output: raise GenerationError('AI가 빈 답변을 보냈습니다. 다시 시도하세요.')
        return output[:1600]
    except GenerationError: raise
    except Exception as exc:
        code=getattr(exc,'status_code',0)
        message={400:'모델 이름과 API 요청 형식을 확인하세요.',401:'Gemini 키를 확인하세요.',
            403:'Gemini 권한과 사용 가능 지역을 확인하세요.',404:'사용할 Gemini 모델을 확인하세요.',
            429:'Gemini 사용량 제한에 도달했습니다. 잠시 후 재시도하세요.'}.get(code)
        if 'timeout' in type(exc).__name__.lower(): message='답변 생성 시간이 초과됐습니다.'
        raise GenerationError(message or 'Gemini 호출에 실패했습니다. 키와 네트워크 상태를 확인하세요.') from None
