FROM python:3.12-slim

# Install ffmpeg for frame extraction
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Vertex AI authentication: mount service account key or use workload identity
# Set GOOGLE_APPLICATION_CREDENTIALS if using a service account key file
# Set VERTEX_PROJECT and VERTEX_LOCATION for the target GCP project
ENV VERTEX_LOCATION=us-central1

EXPOSE 8080

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]
