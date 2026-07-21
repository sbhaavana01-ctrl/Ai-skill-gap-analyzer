# Use the official lightweight Python 3.12 image
FROM python:3.12-slim

# Set system-wide environment variables to optimize Python performance inside Docker
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=5000

# Set the active working directory inside the container
WORKDIR /app

# Install system dependencies if any are needed (minimal image tools)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy the requirements file first to optimize builder caching
COPY requirements.txt .

# Install dependencies (disable pip warnings about cache)
RUN pip install --no-cache-dir -r requirements.txt

# Copy all application source code into the container
COPY . .

# Expose the port configured for the web server
EXPOSE 5000

# Run gunicorn server bound to 0.0.0.0 for external network routing
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
