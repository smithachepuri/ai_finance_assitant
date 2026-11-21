# Optional: Docker image for AI Finance Assistant (Streamlit app)
# Build: docker build -t ai-finance-assistant .
# Run:   docker run -p 8501:8501 --env-file .env ai-finance-assistant

FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .
ENV PYTHONPATH=/app

# Streamlit default port
EXPOSE 8501

# Run Streamlit (override with CMD if needed)
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
