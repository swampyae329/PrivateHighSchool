# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set environment variables:
# 1. Prevents Python from writing .pyc files
# 2. Ensures stdout and stderr are unbuffered
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set work directory
WORKDIR /app

# Install system dependencies (needed for compiling packages like psycopg2)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt /app/
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy project files
COPY . /app/

# Expose Django's default port
EXPOSE 7000

# Default command to run the server
CMD ["python", "manage.py", "runserver", "0.0.0.0:7000"]