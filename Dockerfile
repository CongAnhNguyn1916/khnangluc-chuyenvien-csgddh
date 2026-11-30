FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY src/ ./src/
COPY configs/ ./configs/
COPY models/ ./models/
COPY web_prototype/ ./web_prototype/

RUN mkdir -p /app/storage

ENV PORT=8080
EXPOSE 8080

CMD ["python3", "app/server.py"]
