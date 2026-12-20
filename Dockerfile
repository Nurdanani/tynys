FROM python:3.11-slim

WORKDIR /app

COPY service/requirements.txt service/requirements.txt
RUN pip install --no-cache-dir -r service/requirements.txt

COPY service/ service/
COPY models/ models/
COPY data/ data/

WORKDIR /app/service
ENV TYNYS_DATA_MODE=live
EXPOSE 8000
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}