# --- STAGE 1: Build and Wheel Compilation ---
FROM python:3.12-slim AS builder

WORKDIR /app

# Install native system build requirements needed for certain Python wheels
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy your dependency configurations
COPY requirements.txt .

# Build wheels into a local wheelhouse directory to avoid dirtying system paths
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt


# --- STAGE 2: Lightweight Production Deployment Runtime ---
FROM python:3.12-slim

WORKDIR /app

# Install runtime-only system dependencies (like libpq for PostgreSQL connectivity)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Grab the pre-compiled Python wheels from the builder stage
COPY --from=builder /app/wheels /app/wheels
COPY --from=builder /app/requirements.txt .

# Install the dependencies instantly from your local compiled wheels
RUN pip install --no-cache-dir /app/wheels/*

# Copy your actual application files into the production path
COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
