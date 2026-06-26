FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    strace \
    net-tools \
    iproute2 \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN groupadd -r sandbox && useradd -r -g sandbox -d /app -s /bin/false sandbox

# Set working directory
WORKDIR /app

# Copy application files
COPY . .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Create necessary directories with proper permissions
RUN mkdir -p /tmp /var/tmp /var/log/sandbox && \
    chown -R sandbox:sandbox /app /tmp /var/tmp /var/log/sandbox

# Switch to non-root user
USER sandbox

# Default command
CMD ["python", "run_agent.py"]