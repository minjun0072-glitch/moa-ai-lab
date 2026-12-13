FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY backend/vision.py backend/vision.py
RUN python -m backend.vision
COPY . .
RUN useradd --create-home --uid 10001 moa && mkdir -p runtime && chown moa:moa runtime
USER moa
EXPOSE 8000 8501
CMD ["python","serve.py"]
