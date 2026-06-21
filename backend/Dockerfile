FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir uv && uv pip install --system -r requirements.txt

COPY app ./app
COPY alembic ./alembic
COPY alembic.ini ./
COPY pyproject.toml README.md ./

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
