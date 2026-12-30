# ---------- Base Image ----------
FROM python:3.13-slim

# ---------- Install uv ----------
RUN pip install --no-cache-dir uv

# ---------- Create non-root user ----------
RUN useradd --create-home --shell /usr/sbin/nologin appuser

# ---------- Set working directory ----------
WORKDIR /app

# ---------- Copy dependency files (cache layer) ----------
COPY pyproject.toml uv.lock ./

# ---------- Install dependencies ----------
RUN uv sync --frozen --no-dev

# ---------- Copy application code ----------
COPY main.py update_manifest.json ./
COPY src/ ./src/
RUN chown -R appuser:appuser /app

USER appuser

# ---------- Expose port ----------
ENV PORT=8000
EXPOSE 8000

# ---------- Run FastAPI ----------
CMD ["sh", "-c", "exec uv run --no-sync uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
