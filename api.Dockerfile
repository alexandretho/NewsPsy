FROM python:3.11-slim
WORKDIR /app

# libs for lxml/readability
RUN apt-get update && apt-get install -y --no-install-recommends     libxml2 libxslt1.1 libffi8 ca-certificates  && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY api ./api
COPY etl ./etl
ENV PYTHONPATH=/app
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
