# Use official slim Python image
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Copy dependency list first (leverages Docker layer cache)
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy source, config, and dataset
COPY run.py .
COPY config.yaml .
COPY data.csv .

# Run the batch job; output files land in /app
CMD ["python", "run.py", \
     "--input",    "data.csv", \
     "--config",   "config.yaml", \
     "--output",   "metrics.json", \
     "--log-file", "run.log"]
