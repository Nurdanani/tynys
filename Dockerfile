FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY service/requirements.txt service/requirements.txt
RUN pip install -r service/requirements.txt
COPY service/app service/app
COPY models models
COPY data/interim/stations_selected.csv data/interim/stations_selected.csv
COPY data/demo/pm25_recent.csv data/demo/pm25_recent.csv
COPY data/raw/weather_hourly.csv data/raw/weather_hourly.csv
ENV TYNYS_DATA_MODE=replay
WORKDIR /app/service
EXPOSE 8000
HEALTHCHECK --interval=60s --timeout=10s --start-period=60s \
 CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=8)" || exit 1
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
