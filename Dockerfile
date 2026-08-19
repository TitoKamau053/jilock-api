FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Expose the new dedicated port
EXPOSE 3320

# Start the API using Uvicorn on port 3320
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "3320"]