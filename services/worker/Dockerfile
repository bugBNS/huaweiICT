FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

WORKDIR /app
COPY services/api/requirements.txt /tmp/api-requirements.txt
RUN pip install --no-cache-dir -r /tmp/api-requirements.txt

COPY schemas /app/schemas
COPY ml /app/ml
COPY samples /app/samples
COPY configs /app/configs
COPY reports /app/reports
COPY services /app/services

CMD ["python", "-m", "services.worker.main"]
