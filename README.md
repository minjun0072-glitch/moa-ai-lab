# 모아랩 | AI · 데이터 실습실

가상의 학습 공간인 모아스터디의 댓글과 문서 질문을 처리하고, 같은 웹 화면에서 표 데이터 예측과 사진 분석을 시험하는 프로젝트다. 수업에서 다룬 기능을 하나의 FastAPI 서버에 묶었다.

## 실행하기

Windows에서는 Python 3.12를 설치하고 압축을 푼 다음 start_windows.bat을 실행한다. 처음 실행할 때 패키지와 모델 다운로드에 인터넷이 필요하다. 웹 화면이 먼저 뜨면 서버가 시작된 후 새로고침한다.

```sh
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS / Linux에서는 source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
```

브라우저에서 http://localhost:8501 에 접속한다. 이 모드에서는 Streamlit이 프로세스당 한 번 FastAPI를 임의의 내부 포트에 띄운다. GitHub와 연결한 Streamlit Community Cloud도 main 브랜치의 app.py에서 같은 방식으로 시작한다. 권장 실행 환경은 Python 3.12, Linux x86_64 또는 Windows x64다.

API까지 별도 포트에 열어 테스트하려면 아래처럼 두 프로세스를 실행한다. 네트워크가 공개된 환경에서는 Docker의 루프백 바인딩 예시를 이용한다.

```sh
python serve.py
```

### Docker

[Releases](https://github.com/minjun0072-glitch/moa-ai-lab/releases)에서 앱 이미지 아카이브를 받는다. Linux amd64 이미지에 두 신경망 가중치가 포함되어 있다.

```sh
docker load -i moa-lab-image.tar.gz
docker run --rm -p 127.0.0.1:8501:8501 -p 127.0.0.1:8000:8000 moa-lab:1.0
# 소스로 다시 빌드할 경우
docker build -t moa-lab:1.0 .
```

## 설정과 개인정보

- 기본 모드에서는 댓글에 FAQ 규칙으로 답하고 문서에서는 문장을 추출한다. 오른쪽 위 AI 연결 설정에서 Gemini를 선택하면 Google로 댓글 또는 질문과 관련 근거가 전송된다. 키는 비밀번호 입력칸에 입력하며 서버의 SQLite에 저장하지 않는다. 서버 운영자만 신뢰할 수 있는 환경에서 사용한다.
- 로컬 환경에서는 .env.example을 .env로 복사하고 GEMINI_API_KEY를 지정할 수 있다. GEMINI_MODEL의 기본값은 gemini-3.1-flash-lite다. Google의 OpenAI 호환 엔드포인트를 이용하므로 ChatOpenAI 클라이언트에 Gemini 키만 필요하다. 공개 서비스에는 개인 키를 공용으로 배포하지 않는다.
- MOA_WEBHOOK_SECRET을 지정하면 댓글 수신과 재처리에 X-Moa-Secret 헤더가 필요하다. 외부에 API를 노출하기 전 별도의 인증, 전송 암호화, 사용량 제한을 추가해야 한다. 공개 시연은 Streamlit 화면만 노출한다.
- 댓글 목록은 X-Moa-Session을 기준으로 분리한다. 헤더 없는 직접 API 호출은 공통 시연 세션이다. SQLite에서 최근 100건을 보여주며 시작 및 댓글 등록 시 24시간이 지난 이력을 정리한다. 원문, 개인정보, 비공개 파일을 올리지 않는다. 문서 색인은 요청 단위로 메모리에서 구성한다. 스캔 PDF는 OCR이 필요하다.

## 파일 구성과 동작

|역할|위치|처리 내용|
|---|---|---|
|View|app.py, frontend|입력, 결과 표시, HTTP 요청과 오류 안내|
|Controller|backend/main.py, schemas.py|라우팅, Pydantic 검증, 비동기 작업 접수|
|Model|backend/storage.py, agent.py, generation.py|SQLite 저장, FAQ 도구 및 생성 모델|
|Model|backend/ml.py, vision.py, rag.py|생존 예측, ONNX 추론, 문서 색인과 검색|
|재현|prepare_data.py, data|교재 원자료에서 파생 변수 및 집계표 작성|
|검증|tests, .github/workflows|단위·통합 테스트, 화면 시연, Docker 빌드와 패키징|

### 댓글 실습

1. 웹훅으로 전송을 누른다. 필수 항목은 comment_id, post_id, author, content다. 같은 세션과 댓글 ID로 다시 보내면 기존 기록을 반환한다.
2. HTTP 202는 접수 결과다. 대기 상태부터 BackgroundTasks가 실행되며 처리 중을 거쳐 완료 또는 실패가 된다.
3. LangGraph가 ToolNode에 등록한 search_faq를 호출한다. 댓글 문자열을 받아 내부 운영 시간, 대여, 예약, 요금, 인터넷 항목을 찾아 근거를 반환한다. 일치하지 않으면 확인이 필요하다고 안내한다. 도구가 실패하면 실패 상태로 기록한다.
4. 규칙 또는 Gemini가 초안을 만든다. 외부 게시 작업은 하지 않는다. 자동 답변을 끄면 보류하고 다시 켠 후 재처리할 수 있다. 화면 새로고침 버튼으로 결과를 갱신한다.

API 문서는 별도 서버 또는 Docker에서 http://localhost:8000/docs 로 확인한다. 아래 예시는 별도 서버를 실행하고 웹훅 비밀값을 설정하지 않은 경우다.

```python
import requests
base = 'http://127.0.0.1:8000'
payload = dict(comment_id='demo-1', post_id='study-01', author='visitor', content='주말에 문을 여나요?')
print(requests.post(base+'/webhook/comment', json=payload, timeout=10).json())
print(requests.get(base+'/api/comments/demo-1', timeout=10).json())
```

GET /api/comments와 GET /api/comments/{cid}로 목록과 상세를 읽는다. GET 및 PATCH /api/settings는 enabled, tone을 다룬다. POST /api/comments/{cid}/retry는 보류·실패 건을 다시 접수한다.

### 데이터 분석

- MovieLens 1M 평점 1,000,209건에서 영화별 점수 합과 건수를 구하고 장르별로 다시 합산해 가중 평균을 냈다. 한 영화가 여러 장르일 수 있다. GroupLens Research, University of Minnesota 자료를 사용하고 집계 결과만 포함한다.
- 미국 신생아 이름 자료는 1880년부터 2010년까지 각 연도와 성별의 상위 열 이름 출생 수를 해당 집단의 기록된 출생 수로 나눴다.
- Titanic train.csv 891명에서 이름의 호칭과 가족 규모를 추출하고 결측 대체, 표준화와 원핫 인코딩은 각 훈련 폴드 안에서만 학습했다. 동일한 층화 5겹 분할에서 검증 예측을 합쳤다. 임계값 0.5 기준 F1로 6개 후보 중 XGBoost를 선정했다. F1 0.7859, 재현율 0.7515, AUROC 0.8759, PR-AUC 0.8566이다. 모델 선택에도 사용한 교차검증이므로 독립 외부 평가로 볼 수 없다.
- 선택한 모델을 전체 훈련 자료로 다시 학습하고 test.csv를 예측했다. PassengerId로 공지의 genderclassmodel.csv와 연결해 비교하면 418명 중 371명이 일치한다. 기준 모델과의 비교이므로 실제 생존 기록 평가와 분리했다. data/comparison.csv에서 개별 예측을 볼 수 있다.
- 재현 명령은 python prepare_data.py 이다. 교재 ZIP 경로를 인수로 전달할 수도 있다. GET /api/ml/report, GET /api/ml/eda, POST /api/ml/predict를 사용한다.

### 사진과 문서

- POST /api/vision/classify 는 ResNet-18의 ImageNet 1,000개 확률 중 개와 집고양이 품종을 각각 합산한다. 사진 중앙을 잘라 처리하므로 주변 객체를 놓칠 수 있다.
- POST /api/vision/detect 는 YOLOv8n을 사용한다. 종횡비를 유지하며 640픽셀 정사각형에 맞추고 클래스별 중복 상자를 줄인다. 좌표를 원본 비율로 복원해 표시한다.
- POST /api/rag 는 PDF, TXT, MD를 최대 420자, 중첩 60자로 나눈다. 문자 2~4개 단위 TF-IDF 임베딩과 LangChain InMemoryVectorStore를 사용해 코사인 유사도 0.055 이상인 상위 3조각을 가져온다. 짧은 문서용 검색이므로 동의어나 간접 표현을 놓칠 수 있다. 문서와 검색 결과는 모델 학습에 사용하지 않는다.

### 검증과 출처

```sh
python -m backend.vision
python -m unittest discover -s tests -v
```

테스트에는 정상·잘못된 요청, 중복 ID, 세션 분리, 옵션과 재처리, 키 오류, 도구 실행, 예측, 실제 이미지, 근거 검색 및 보류가 포함된다. 자동화에서는 외부 유료 호출을 피하기 위해 Gemini 어댑터 응답을 모의 처리한다. 실제 생성은 자신의 키로 AI 연결 설정에서 확인한다. 화면 자동 검증은 실행 중인 앱에 대해 Playwright와 Chromium을 별도로 설치하고 python tests/walkthrough.py 로 진행한다.

- 데이터 · https://github.com/wesm/pydata-book/tree/3rd-edition/datasets
- Gemini 호환 API · https://ai.google.dev/gemini-api/docs/openai
- 모델 · https://github.com/pytorch/vision/tree/v0.22.1 및 https://github.com/ultralytics/ultralytics/tree/v8.3.205 (YOLOv8n, AGPL-3.0). 모델 변환 소스는 .github/workflows/assets.yml에 있다.
- 공개 예제 사진 · https://scikit-image.org/docs/stable/api/skimage.data.html 의 chelsea와 coffee. Stefan van der Walt와 Rachel Michetti가 각각 CC0로 제공했다.
- 수업에 첨부된 ML 및 CNN·YOLO 실습 예제와 댓글 답변 명세서를 참고했다. 코드 구성과 테스트 작성에는 생성형 AI의 도움을 받았다.
