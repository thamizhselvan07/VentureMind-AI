FROM python:3.12-slim
WORKDIR /app
ENV HOST=0.0.0.0 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY app.py ./
COPY dashboard/server.py dashboard/reporting.py dashboard/
COPY dashboard/static/index.html dashboard/static/dashboard.css dashboard/static/dashboard.js dashboard/static/
COPY evaluation/evaluate.py evaluation/
COPY research/evidence_catalog.json research/
USER 65534:65534
CMD ["python", "-m", "dashboard.server"]
