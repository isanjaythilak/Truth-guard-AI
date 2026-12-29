FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN python model.py --train

EXPOSE 5050

CMD ["python", "app.py"]
