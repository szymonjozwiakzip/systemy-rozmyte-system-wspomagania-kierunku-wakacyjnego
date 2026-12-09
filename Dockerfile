FROM python:3.12

WORKDIR /app

COPY requirements.txt ./

RUN pip install --no-cache-dir -r requirements.txt

COPY start.sh ./start.sh
RUN chmod +x start.sh

COPY app ./app
COPY data ./data

ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

CMD ["./start.sh"]
