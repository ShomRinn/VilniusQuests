# Use Python 3.11 slim image with explicit registry
FROM docker.io/library/python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create directories for image uploads and temporary files
RUN mkdir -p /app/uploads/stage_images /app/temp/imports /app/logs

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash app && \
    chown -R app:app /app && \
    chmod -R 755 /app/uploads /app/temp /app/logs
USER app

# Expose port (not needed for Telegram bot, but good practice)
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('https://api.telegram.org/bot' + open('.env').read().split('BOT_TOKEN=')[1].split('\n')[0] + '/getMe')" || exit 1

# Run the bot
CMD ["python", "run_bot.py"]
