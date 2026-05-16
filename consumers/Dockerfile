FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY consumer.py payment_consumer.py notification_consumer.py common.py ./

CMD ["python", "consumer.py"]
