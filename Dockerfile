# Use Python 3.14 as the base image
FROM python:3.14-slim

# Set the working directory inside the container
WORKDIR /app

# Install uv
RUN pip install --no-cache-dir uv

# Copy dependency configuration files
COPY pyproject.toml uv.lock README.md ./

# Copy application source code
COPY src ./src

# Install locked production dependencies and the project
RUN uv sync --locked --no-dev

# Document the port used by the application
EXPOSE 8000

# Start the FastAPI application
CMD ["uv", "run", "--no-sync", "uvicorn", "fastapi_sqlite_integration_testing.app.main:app", "--host", "0.0.0.0", "--port", "8000"]