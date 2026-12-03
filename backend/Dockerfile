# GreenMTM engine, for running 24/7 (docker compose up -d from the repo root).
# Python 3.12 + the locked dependencies (TA-Lib ships as a wheel); data in the /data volume.
FROM python:3.12-slim

RUN pip install --no-cache-dir uv==0.11.32

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project
COPY src ./src
RUN uv sync --frozen --no-dev

RUN useradd --uid 10001 --create-home greenmtm && mkdir /data && chown greenmtm /data
USER greenmtm
ENV PATH=/app/.venv/bin:$PATH GREENMTM_HOST=0.0.0.0 GREENMTM_DB=/data/greenmtm.sqlite3
VOLUME /data
EXPOSE 8000
HEALTHCHECK --interval=60s --timeout=10s --start-period=60s \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/api/v1/health', timeout=5)"
CMD ["greenmtm", "serve"]
