# Stage "dev": for docker compose and CI. The source is mounted and Poetry is
# available. Build it with: docker build --target dev .
FROM python:3.12-slim AS dev

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN pip install --no-cache-dir poetry

# Configure Poetry
RUN poetry config virtualenvs.create false

# Set working directory
WORKDIR /app

# Copy dependency files
COPY pyproject.toml poetry.lock* ./

# Install dependencies
RUN poetry install --no-interaction --no-root

# Copy application code
COPY . .

# Install application
RUN poetry install --no-interaction

# Set entry point
CMD ["poetry", "run", "python", "-m", "mcp_server.main"]


# Stage "build": installs the locked main dependencies and the server into a
# virtualenv. Development tools and Poetry stay out of the hosted image.
FROM python:3.12-slim AS build

RUN pip install --no-cache-dir poetry poetry-plugin-export

WORKDIR /build

COPY pyproject.toml poetry.lock ./
RUN poetry export --only main --without-hashes -f requirements.txt -o requirements.txt \
    && python -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

COPY README.md ./
COPY src ./src
RUN /opt/venv/bin/pip install --no-cache-dir --no-deps .


# Stage "runtime": the hosted image, and the default target of docker build.
# It serves Streamable HTTP on port 8080 as a user without privileges and
# writes nothing to disk, so it can run with a read-only root filesystem.
FROM python:3.12-slim AS runtime

RUN useradd --system --uid 10001 --no-create-home --shell /usr/sbin/nologin mcp

COPY --from=build /opt/venv /opt/venv

ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    KANOPARTY_TRANSPORT=http \
    KANOPARTY_ENVIRONMENT=production \
    KANOPARTY_LOG_FORMAT=json

USER 10001

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=3)"]

CMD ["python", "-m", "mcp_server.main"]
