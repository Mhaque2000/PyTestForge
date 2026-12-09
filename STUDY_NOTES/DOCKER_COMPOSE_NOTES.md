# Docker Compose — Complete Study Notes

## PART 1: DOCKER COMPOSE FUNDAMENTALS

### 1. What is Docker Compose?

Docker Compose is a tool for defining and running multi-container Docker applications.

Instead of starting multiple containers using separate `docker run` commands, you define the configuration in a YAML file.

The file is commonly named:

```text
compose.yaml
```

Example application:

```text
PyTestForge
    |
    ├── API container
    |
    ├── Database storage volume
    |
    └── Automated test container
```

Docker Compose helps manage these components together.

### 2. Why use Docker Compose?

Without Compose, you might need separate commands to:

- Build images.
- Create containers.
- Configure ports.
- Set environment variables.
- Mount volumes.
- Connect containers.

With Compose, you define these settings in one configuration file.

Benefits:
- Repeatable environment setup.
- Easier multi-container management.
- Shared configuration.
- Service networking.
- Volume management.
- Easier CI integration.

### 3. Docker vs Docker Compose

| Docker | Docker Compose |
|---|---|
| Container platform and CLI | Tool for defining and managing multi-container applications |
| Runs individual containers | Starts services defined in a Compose file |
| Uses `docker run` | Uses `docker compose up` |
| Uses `docker build` | Can build services from a Compose file |
| Manages images and containers | Coordinates application services |

## PART 2: COMPOSE YAML STRUCTURE

### 4. Basic Compose file

```yaml
services:
  api:
    build: .
    image: pytestforge
    ports:
      - "8000:8000"
```

Explanation:

- `services`: Defines application services.
- `api`: Name of the service.
- `build: .`: Builds an image using the current directory.
- `image`: Assigns an image name.
- `ports`: Publishes container ports to the host.

### 5. What is a service?

A service describes how a container should be created and run.

Example:

```yaml
services:
  api:
    image: pytestforge

  database:
    image: postgres:17
```

Here, `api` and `database` are two separate services.

A service can have one or more container instances, depending on its configuration and deployment approach.

### 6. Important Compose properties

| Property | Purpose |
|---|---|
| `build` | Defines how to build an image |
| `image` | Image name |
| `container_name` | Explicit container name |
| `ports` | Publishes ports |
| `environment` | Sets environment variables |
| `volumes` | Mounts storage |
| `depends_on` | Defines service startup dependencies |
| `command` | Overrides the container command |
| `restart` | Defines restart behavior |
| `healthcheck` | Defines container health checks |
| `networks` | Connects services to networks |

## PART 3: PYTESTFORGE COMPOSE CONFIGURATION

### 7. Our current Compose file

```yaml
services:
  api:
    build: .
    image: pytestforge
    container_name: pytestforge-api

    ports:
      - "8000:8000"

    environment:
      DB_PATH: /app/data/user.db

    volumes:
      - pytestforge-data:/app/data

    restart: unless-stopped

volumes:
  pytestforge-data:
    external: true
    name: pytestforge-data
```

### 8. Explanation of our configuration

**build: .**

Docker uses the Dockerfile in the current directory.

**image: pytestforge**

The built image is named `pytestforge`.

**container_name: pytestforge-api**

Assigns a specific container name.

**ports:**

```yaml
ports:
  - "8000:8000"
```

The format is:

```text
HOST_PORT:CONTAINER_PORT
```

Port 8000 on your computer forwards traffic to port 8000 inside the container.

**environment:**

```yaml
environment:
  DB_PATH: /app/data/user.db
```

Sets the database path used by the FastAPI application.

**volumes:**

```yaml
volumes:
  - pytestforge-data:/app/data
```

Mounts the named volume into the container.

**restart: unless-stopped**

Docker attempts to restart the container after certain failures or Docker daemon restarts, unless it has been explicitly stopped.

### 9. What does external: true mean?

```yaml
volumes:
  pytestforge-data:
    external: true
```

It means the volume must already exist outside the Compose project.

Create it first:

```powershell
docker volume create pytestforge-data
```

Compose will reuse it rather than creating a project-managed volume.

## PART 4: DOCKER COMPOSE COMMANDS

### 10. Validate configuration

```powershell
docker compose config
```

Displays the resolved Compose configuration.

Useful for checking YAML structure and configuration errors.

### 11. Build and start services

```powershell
docker compose up --build -d
```

- `up`: Creates and starts services.
- `--build`: Builds images before starting.
- `-d`: Runs in detached mode.

### 12. Check running services

```powershell
docker compose ps
```

Displays the containers managed by the Compose project.

### 13. View logs

```powershell
docker compose logs
```

Follow logs continuously:

```powershell
docker compose logs -f
```

View logs for one service:

```powershell
docker compose logs -f api
```

### 14. Stop services

```powershell
docker compose stop
```

Stops running containers without removing them.

### 15. Start stopped services

```powershell
docker compose start
```

Starts previously created stopped containers.

### 16. Restart services

```powershell
docker compose restart
```

Restarts services.

### 17. Remove Compose containers

```powershell
docker compose down
```

Removes containers and Compose-managed networks.

Named volumes are preserved by default.

Remove Compose-managed named volumes too:

```powershell
docker compose down -v
```

External volumes are not removed by this command.

## PART 5: SERVICE NETWORKING

### 18. How do containers communicate?

Compose creates a network for services by default.

Services can communicate using their service names as DNS hostnames.

Example:

```yaml
services:
  api:
    image: pytestforge

  tests:
    image: pytestforge-tests
```

The test service can access the API using:

```text
http://api:8000
```

Why `api`?

Because `api` is the Compose service name.

### 19. localhost vs service name

This is an important interview topic.

When your test runs on your Windows computer:

```text
http://localhost:8000
```

It reaches the published host port.

When your test runs inside another container on the same Compose network:

```text
http://api:8000
```

It reaches the API service directly.

Inside the test container, `localhost` refers to the test container itself, not the API container.

## PART 6: DEPENDS_ON AND HEALTH CHECKS

### 20. What is depends_on?

`depends_on` defines startup dependencies between services.

Example:

```yaml
services:
  tests:
    build: .
    depends_on:
      - api
```

This establishes that Compose should start `api` before starting `tests`.

**Important:** Basic `depends_on` does not guarantee that the API is ready to accept HTTP requests.

A container can be running while its application is still starting.

### 21. What is a health check?

A health check periodically verifies whether an application is healthy.

Example for FastAPI:

```yaml
services:
  api:
    build: .
    ports:
      - "8000:8000"

    healthcheck:
      test:
        [
          "CMD",
          "python",
          "-c",
          "import urllib.request; urllib.request.urlopen('http://localhost:8000/docs')"
        ]
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 10s
```

Explanation:

| Property | Meaning |
|---|---|
| `test` | Command used to check health |
| `interval` | Time between checks |
| `timeout` | Maximum time for one check |
| `retries` | Consecutive failures before unhealthy status |
| `start_period` | Startup grace period |

The health check uses Python's standard library to request the FastAPI documentation endpoint.

### 22. Wait for a healthy dependency

```yaml
services:
  tests:
    build:
      context: .
      dockerfile: Dockerfile.test

    depends_on:
      api:
        condition: service_healthy
```

This tells Compose to wait until the API health check succeeds before starting the test service.

## PART 7: RUNNING API TESTS THROUGH COMPOSE

### 23. Why run tests inside Docker?

Currently, your workflow is:

```text
Windows
   |
   | pytest
   v
Docker API container
```

The tests run on Windows and send HTTP requests to the Docker API.

A fully containerized integration-test workflow can look like this:

```text
Docker Compose
   |
   ├── API service
   |      |
   |      └── SQLite volume
   |
   └── Test service
          |
          └── HTTPX + pytest
```

Benefits:
- Reproducible test environment.
- Consistent Python dependencies.
- No requirement to install pytest on the host.
- Easier CI execution.
- Clear separation between application and test runner.

### 24. Why create a separate Dockerfile for tests?

Your existing production Dockerfile runs:

```dockerfile
RUN uv sync --locked --no-dev
```

This intentionally excludes development dependencies such as pytest.

Therefore, reusing the production image for test execution will not work unless pytest is installed in that image.

A cleaner approach is a separate test Dockerfile.

Example `Dockerfile.test`:

```dockerfile
FROM python:3.14-slim

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock README.md ./

COPY src ./src

RUN uv sync --locked --dev

CMD ["uv", "run", "--no-sync", "pytest", "-v"]
```

This image includes the project's development dependencies.

### 25. Test service configuration

Add a test service to `compose.yaml`:

```yaml
services:
  api:
    build: .
    image: pytestforge
    container_name: pytestforge-api

    ports:
      - "8000:8000"

    environment:
      DB_PATH: /app/data/user.db

    volumes:
      - pytestforge-data:/app/data

    healthcheck:
      test:
        [
          "CMD",
          "python",
          "-c",
          "import urllib.request; urllib.request.urlopen('http://localhost:8000/docs')"
        ]
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 10s

  tests:
    build:
      context: .
      dockerfile: Dockerfile.test

    depends_on:
      api:
        condition: service_healthy

    environment:
      BASE_URL: http://api:8000

volumes:
  pytestforge-data:
    external: true
    name: pytestforge-data
```

Your Docker integration tests should read the URL from an environment variable rather than hardcoding `localhost`.

Example:

```python
import os

BASE_URL = os.getenv(
    "BASE_URL",
    "http://localhost:8000"
)
```

The default supports running tests from Windows.

The Compose environment variable makes the same tests use `http://api:8000` inside Docker.

### 26. Run the test service

Build and start the API:

```powershell
docker compose up --build -d api
```

Run the test service:

```powershell
docker compose run --build --rm tests
```

The `run` command creates a one-off container for the selected service.

- `--build`: Builds the test image if necessary.
- `--rm`: Removes the one-off test container after it exits.

The test container exits with a nonzero status if pytest fails.

This is useful for CI pipelines.

**Note:** The test service should be configured with the correct test files and dependencies. If your current tests include Windows-specific assumptions or use a host-only database, adapt them before running inside Linux containers.

## PART 8: COMPOSE AND CI/CD

### 27. How Compose fits into GitHub Actions

A CI workflow can:

1. Check out the repository.
2. Install dependencies or build test images.
3. Start the API service.
4. Wait for API health.
5. Run automated tests.
6. Collect test results.
7. Stop and clean up services.

Example conceptual command sequence:

```bash
docker compose up --build -d api

docker compose run --build --rm tests

docker compose down
```

In CI, cleanup should also run after a failure, for example through an always-run cleanup step.

### 28. Why is this useful for an SDET?

You can explain that your API automation framework can run:

- Locally on Windows.
- Against a Dockerized API.
- Inside a Docker test container.
- As part of a GitHub Actions pipeline.

This demonstrates test automation, environment management, containerization and CI integration.

## PART 9: INTERVIEW QUESTIONS

**Q1. What is Docker Compose?**

A tool for defining and running multi-container Docker applications using a YAML configuration file.

**Q2. What is a service in Compose?**

A service defines how an application component's container should be built or run.

**Q3. What is compose.yaml?**

A YAML file that describes services, networks, volumes and other application configuration.

**Q4. What is the difference between docker compose up and docker compose start?**

`up` creates and starts services as needed. `start` starts existing stopped containers.

**Q5. What does docker compose down do?**

It removes Compose containers and networks, preserving named volumes by default.

**Q6. What is depends_on?**

It defines startup dependencies between services.

**Q7. Does depends_on guarantee application readiness?**

No. Use a health check and `condition: service_healthy` when readiness is required.

**Q8. How do containers communicate in Compose?**

Through the Compose network, typically using service names as DNS hostnames.

**Q9. Why use api:8000 instead of localhost:8000 inside a test container?**

Because localhost points to the test container itself. `api` resolves to the API service.

**Q10. Why create a separate Dockerfile.test?**

To install development dependencies and run pytest without adding testing tools to the production image.

**Q11. What does docker compose run --rm tests do?**

It creates and runs a one-off test service container and removes that container after it exits.

**Q12. How can Docker Compose improve CI?**

It provides a reproducible way to start dependent services and run automated tests.

## PART 10: FINAL REVISION CHECKLIST

- [ ] Explain Docker Compose.
- [ ] Explain services and Compose YAML.
- [ ] Understand ports and environment variables.
- [ ] Understand volumes in Compose.
- [ ] Run `docker compose config`.
- [ ] Run `docker compose up --build -d`.
- [ ] Inspect services and logs.
- [ ] Explain `depends_on`.
- [ ] Explain health checks.
- [ ] Understand service-name networking.
- [ ] Explain localhost vs api:8000.
- [ ] Understand separate production and test images.
- [ ] Run tests using `docker compose run`.
- [ ] Explain how Compose fits into GitHub Actions.

**Project reminder:** Understanding each configuration is more important than memorizing YAML. Be prepared to explain why each service, dependency, volume and health check exists.