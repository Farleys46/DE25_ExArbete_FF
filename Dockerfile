FROM python:3.13-slim

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

COPY transform/ ./transform/
COPY load/ ./load/
COPY sql/ ./sql/
COPY data/bronze/ ./data/bronze/
COPY run_pipeline.py ./

# Skapar silver och Gold mappen eftersom den ska köras från bronze lagret och inte köra API extract scriptet.
RUN mkdir -p data/silver data/gold

CMD ["uv", "run", "--no-sync", "python", "-m", "run_pipeline"]