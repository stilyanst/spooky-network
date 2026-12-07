FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

# Use the no cache flag to spare some space on the image
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
