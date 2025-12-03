# --- Stage 1: Builder ---
FROM python:3.11-slim as builder

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# --- Stage 2: Runtime ---
FROM python:3.11-slim

# 1. Install System Dependencies (Cron & Timezone tools)
RUN apt-get update && apt-get install -y \
    cron \
    tzdata \
    && rm -rf /var/lib/apt/lists/*

# 2. Set Timezone to UTC (Critical for TOTP)
ENV TZ=UTC
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# 3. Setup Environment
WORKDIR /app
ENV PATH=/root/.local/bin:$PATH

# 4. Copy Dependencies from Builder
COPY --from=builder /root/.local /root/.local

# 5. Copy Application Code
COPY app/ ./app/
COPY scripts/ ./scripts/
COPY cron/ ./cron/
# We copy the keys so the container can use them (REQUIRED by prompt)
COPY student_private.pem .
COPY student_public.pem .

# 6. Setup Cron
# Move the cron file to the system location and set permissions
COPY cron/2fa-cron /etc/cron.d/2fa-cron
RUN chmod 0644 /etc/cron.d/2fa-cron
RUN crontab /etc/cron.d/2fa-cron
RUN touch /var/log/cron.log

# 7. Create Directories for Volumes
# These are mount points for persistence
RUN mkdir -p /data /cron
RUN chmod 755 /data /cron

# 8. Expose API Port
EXPOSE 8080

# 9. Start Command (Run BOTH Cron and API)
# We use a shell command to start cron in background and then run uvicorn
CMD cron && uvicorn app.main:app --host 0.0.0.0 --port 8080