# ---------- Base Image ----------
FROM python:3.13-slim

ENV API_KEY=1

# ---------- Install uv ----------
RUN pip install --no-cache-dir uv

# ---------- Set working directory ----------
WORKDIR /app

# ---------- Copy dependency files (cache layer) ----------
COPY pyproject.toml uv.lock ./

# ---------- Install dependencies ----------
RUN uv sync --frozen

# ---------- Copy application code ----------
COPY . .

# ---------- Expose port ----------
EXPOSE 8000

# ---------- Run FastAPI ----------
CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]