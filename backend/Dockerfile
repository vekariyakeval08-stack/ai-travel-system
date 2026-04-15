FROM python:3.10

WORKDIR /app

COPY requirements.txt .

RUN RUN pip install --default-timeout=100 -i https://pypi.org/simple --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONPATH=/app

EXPOSE 8000

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]