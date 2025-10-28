# Use Python 3.11 slim image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements and install dependencies
COPY patient-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY patient-service/ .

# Copy shared configuration
COPY shared/ ./shared/

# Create directory for SQLite database
RUN mkdir -p /app/data

# Expose port
EXPOSE 8001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8001/health || exit 1

# Run the application
CMD ["python", "main.py"]