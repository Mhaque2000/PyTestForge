# Docker — Complete Study Notes

## 1. What is Docker?

Docker is a platform used to package and run applications inside containers.

A container includes the application and the dependencies needed to run it.

Docker helps applications run consistently across different environments.

**Example:**

Your FastAPI application runs on Windows, but Docker allows you to package it into a container using a Python Linux environment.

## 2. Why do we use Docker?

Without Docker:
- Developers may have different Python versions.
- Dependencies may differ between machines.
- Applications may work on one machine but fail on another.
- Environment configuration can become difficult.

With Docker:
- Application dependencies are packaged.
- Runtime configuration is repeatable.
- Applications can run consistently across supported environments.
- Deployment becomes easier to standardize.

## 3. Important Docker concepts

| Concept | Meaning |
|---|---|
| Dockerfile | Instructions for building an image |
| Image | Packaged application blueprint |
| Container | Running or stopped instance of an image |
| Docker Engine | Technology that builds and runs containers |
| Docker Desktop | Desktop application for managing Docker on Windows and Mac |
| Volume | Storage that can survive container removal |
| Port mapping | Connects a host port to a container port |
| Docker Compose | Tool for defining and managing application services |
| Registry | Storage and distribution system for Docker images |

## 4. Docker architecture

Remember this flow:

```text
Dockerfile
    |
    | docker build
    v
Docker Image
    |
    | docker run
    v
Container
    |
    v
Running Application
```

Explanation:

1. Dockerfile contains build instructions.
2. Docker builds an image from the Dockerfile.
3. Docker creates a container from the image.
4. The container runs the application.

## 5. What is a Dockerfile?

A Dockerfile is a text file containing instructions used to build a Docker image.

Your PyTestForge Dockerfile:

```dockerfile
FROM python:3.14-slim

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock README.md ./

COPY src ./src

RUN uv sync --locked --no-dev

EXPOSE 8000

CMD [
  "uv",
  "run",
  "--no-sync",
  "uvicorn",
  "fastapi_sqlite_integration_testing.app.main:app",
  "--host",
  "0.0.0.0",
  "--port",
  "8000"
]
```

## 6. Understanding Dockerfile instructions

### FROM

```dockerfile
FROM python:3.14-slim
```

Selects the base image.

Here, the image provides a Python 3.14 runtime using a slim Linux distribution.

### WORKDIR

```dockerfile
WORKDIR /app
```

Sets the working directory inside the image.

Subsequent relative commands use this directory.

### RUN

```dockerfile
RUN pip install --no-cache-dir uv
```

Executes a command during image building.

Another example:

```dockerfile
RUN uv sync --locked --no-dev
```

Installs the project's production dependencies.

### COPY

```dockerfile
COPY pyproject.toml uv.lock README.md ./
COPY src ./src
```

Copies files from the Docker build context into the image.

### EXPOSE

```dockerfile
EXPOSE 8000
```

Documents that the application listens on port 8000.

Important: EXPOSE alone does not publish the port to your Windows host.

### CMD

```dockerfile
CMD ["uv", "run", "--no-sync", "uvicorn",
     "fastapi_sqlite_integration_testing.app.main:app",
     "--host", "0.0.0.0", "--port", "8000"]
```

Defines the default command executed when the container starts.

## 7. Why use 0.0.0.0?

Your Uvicorn command uses:

```text
--host 0.0.0.0
```

This makes the application listen on all available network interfaces inside the container.

If it listens only on `127.0.0.1`, connections from outside the container may not reach it through Docker's port mapping.

## 8. Build a Docker image

Command:

```powershell
docker build -t pytestforge .
```

Explanation:

| Part | Meaning |
|---|---|
| `docker build` | Build an image |
| `-t` | Assign an image name/tag |
| `pytestforge` | Image name |
| `.` | Current directory is the build context |

After building, check images:

```powershell
docker images
```

## 9. Run a Docker container

```powershell
docker run -d --name pytestforge-api -p 8000:8000 pytestforge
```

Explanation:

| Option | Meaning |
|---|---|
| `docker run` | Create and start a container |
| `-d` | Run in detached/background mode |
| `--name` | Assign a container name |
| `-p` | Publish/map a port |
| `8000:8000` | Host port : container port |
| `pytestforge` | Image used to create the container |

### Understanding port mapping

```text
-p 8000:8000
```

First 8000 = Windows host port.

Second 8000 = container port.

You can access the application at:

```text
http://localhost:8000
```

If you use:

```text
-p 9000:8000
```

The application is accessible at:

```text
http://localhost:9000
```

The container still listens on port 8000.

## 10. Important Docker commands

### List running containers

```powershell
docker ps
```

### List all containers

```powershell
docker ps -a
```

### View container logs

```powershell
docker logs pytestforge-api
```

### Follow logs continuously

```powershell
docker logs -f pytestforge-api
```

### Stop a container

```powershell
docker stop pytestforge-api
```

### Start an existing stopped container

```powershell
docker start pytestforge-api
```

### Restart a container

```powershell
docker restart pytestforge-api
```

### Remove a container

```powershell
docker rm pytestforge-api
```

The container must be stopped first unless you use the force option.

### List images

```powershell
docker images
```

### Remove an image

```powershell
docker rmi pytestforge
```

An image cannot normally be removed while a container still uses it.

## 11. What is a Docker build context?

The build context is the set of files Docker can access during an image build.

In:

```powershell
docker build -t pytestforge .
```

The dot means the current directory.

Docker uses `.dockerignore` to exclude unnecessary files from the build context.

Your `.dockerignore`:

```text
.venv/
.git/
.github/
.pytest_cache/
__pycache__/
*.pyc
reports/
STUDY_NOTES.md
.env
*.db
*.sqlite3
```

Why exclude these?

- `.venv/`: local virtual environment is unnecessary inside the image.
- `.git/`: Git history is unnecessary for running the application.
- `.pytest_cache/`: test cache is unnecessary.
- `__pycache__/`: generated Python cache files are unnecessary.
- `.env`: may contain sensitive configuration.
- `*.db`: local database files should not be copied into the image.

Note: Your current `.dockerignore` excludes the root `STUDY_NOTES.md`, but not necessarily every file inside `STUDY_NOTES/`. You can add `STUDY_NOTES/` if you want to exclude that directory too.

## 12. Why rebuild an image after code changes?

Your Dockerfile copies application source code into the image:

```dockerfile
COPY src ./src
```

Therefore, changing `main.py` on Windows does not automatically update the source code already packaged inside an existing image.

Rebuild:

```powershell
docker build -t pytestforge .
```

Then recreate the container using the updated image.

Important distinction:

- Changing application code: normally rebuild the image and recreate the container.
- Changing only a host-side test script: no need to rebuild the application image.
- Changing only runtime environment variables: recreate the container with the updated configuration.

## 13. Docker image vs container

| Docker Image | Docker Container |
|---|---|
| Blueprint/package | Instance of an image |
| Built using Dockerfile | Created from an image |
| Does not run by itself | Can execute an application |
| Can create many containers | Uses an image as its base |

Example:

One `pytestforge` image can be used to create multiple containers.

## 14. Docker volumes

A volume stores data separately from a container.

Why?

Removing a container can remove data stored only in its writable layer.

A named volume can preserve database files across container replacement.

PyTestForge uses:

```powershell
docker volume create pytestforge-data
```

Mounting it:

```powershell
-v pytestforge-data:/app/data
```

Your SQLite database path:

```text
/app/data/user.db
```

The detailed explanation is in `DOCKER_VOLUMES_NOTES.md`.

## 15. Troubleshooting common Docker problems

### Problem 1: Port already allocated

Error: Port 8000 is already in use.

Solution:

```powershell
docker ps
```

Find and stop the container using port 8000, or use a different host port.

### Problem 2: Container exits immediately

Check:

```powershell
docker ps -a
docker logs pytestforge-api
```

Inspect the application startup error.

### Problem 3: API returns 500

Check:

```powershell
docker logs pytestforge-api
```

Possible causes:
- Database table missing.
- Incorrect database path.
- Application exception.
- Missing environment variable.

### Problem 4: Application cannot be accessed

Check:
- Container is running.
- Port mapping is correct.
- Uvicorn listens on `0.0.0.0`.
- Host port is not blocked or occupied.

### Problem 5: Database disappears after container recreation

Check whether the database directory is mounted to a persistent Docker volume.

## 16. PyTestForge practical implementation

I used Docker to:

1. Install Docker Desktop on Windows 11.
2. Configure the WSL 2 backend.
3. Install Uvicorn.
4. Create a Dockerfile.
5. Create `.dockerignore`.
6. Build the `pytestforge` image.
7. Start a FastAPI container.
8. Configure application startup using FastAPI lifespan.
9. Connect to the application through port 8000.
10. Add Docker integration tests using HTTPX.
11. Add DELETE functionality and test cleanup.
12. Configure SQLite using an environment variable.
13. Create a named volume for SQLite persistence.
14. Verify database persistence after removing and recreating the container.

## 17. Interview questions

**Q1. What is Docker?**

Docker is a platform for packaging and running applications in containers.

**Q2. What is the difference between an image and a container?**

An image is the packaged blueprint; a container is an instance created from that image.

**Q3. What is a Dockerfile?**

A text file containing instructions for building a Docker image.

**Q4. What is the purpose of WORKDIR?**

It sets the working directory inside the image.

**Q5. What is the difference between RUN and CMD?**

RUN executes during image building. CMD defines the default command when the container starts.

**Q6. What does -p 8000:8000 mean?**

It maps host port 8000 to container port 8000.

**Q7. Why do we use 0.0.0.0 in Uvicorn?**

It allows Uvicorn to listen on all network interfaces inside the container.

**Q8. What is .dockerignore?**

It excludes unnecessary files from the Docker build context.

**Q9. Why rebuild an image after changing application source code?**

The source code was copied into the image during its build, so a new image is needed to include the changes.

**Q10. What is a Docker volume?**

Persistent storage managed separately from a container.

**Q11. What is Docker Compose?**

A tool for defining and managing multi-service container applications.

**Q12. How did you verify your Docker application?**

I used HTTPX to send real HTTP requests from Windows to the running container and verified the API responses.

## 18. Quick command revision

```powershell
# Build image
docker build -t pytestforge .

# List images
docker images

# Start container
docker run -d --name pytestforge-api -p 8000:8000 pytestforge

# List running containers
docker ps

# View logs
docker logs pytestforge-api

# Stop container
docker stop pytestforge-api

# Start existing container
docker start pytestforge-api

# Remove container
docker rm pytestforge-api

# List volumes
docker volume ls
```

**Revision tip:** Understand what each command does. Do not just memorize the commands.
