FROM python:3.11-slim

WORKDIR /app
ENV PIP_NO_CACHE_DIR=1

# Install OS tools (curl) and clean up apt cache
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --extra-index-url https://download.pytorch.org/whl/cpu \
    "torch==2.6.0+cpu" \
    && pip install -r requirements.txt

COPY src/ ./src/

EXPOSE 8000

ENV CHROMA_HOST=chromadb \
    CHROMA_PORT=8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
