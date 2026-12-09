# Docker Volumes — Complete Study Notes

## PART 1: WHY DOCKER VOLUMES ARE NEEDED

### 1. The container data problem

A Docker container has its own writable filesystem.

When you create data inside a container, that data normally belongs to that container's writable layer.

Example:

1. Start a container.
2. Your FastAPI application creates a SQLite database.
3. Users are saved in that database.
4. Stop and remove the container.
5. Create a new container.

The new container does not automatically contain the old container's writable-layer data.

**Problem:** Your application data can be lost when the container is removed.

### 2. What is a Docker volume?

A Docker volume is a storage mechanism that exists independently of a container.

It allows data to survive container replacement.

```text
Container 1
    |
    | Mount
    v
Docker Volume
    |
    | Contains
    v
user.db

Container 1 removed

Container 2
    |
    | Mount same volume
    v
Docker Volume
    |
    v
Same user.db
```

### 3. Why use volumes?

- Preserve database files.
- Persist application data.
- Share data between containers when appropriate.
- Separate application lifecycle from data lifecycle.
- Avoid losing data when replacing containers.

## PART 2: TYPES OF DOCKER STORAGE

### 4. Container writable layer

Every container has a writable layer.

Data stored only in this layer is tied to that container's lifecycle.

Example:

```bash
docker run -d --name my-api pytestforge
```

If the application writes `user.db` inside the container and you remove the container, that database is removed with it unless stored elsewhere.

### 5. Named volumes

A named volume has a human-readable name.

Example:

```bash
docker volume create pytestforge-data
```

Mount it:

```bash
docker run -d \
  --name pytestforge-api \
  -v pytestforge-data:/app/data \
  pytestforge
```

The volume name is `pytestforge-data`.

The application directory inside the container is `/app/data`.

### 6. Anonymous volumes

Anonymous volumes are created without a user-specified name.

Example:

```bash
docker run -v /app/data pytestforge
```

Docker assigns the volume an identifier.

They can persist beyond the container, but are harder to identify and manage than named volumes.

For important application data, named volumes are generally easier to manage.

### 7. Bind mounts

A bind mount maps a specific host-machine directory to a container directory.

Example:

```bash
docker run -v ./data:/app/data pytestforge
```

Here:
- `./data` is a directory on the host.
- `/app/data` is a directory inside the container.

Typical uses:
- Local development.
- Sharing source code.
- Accessing generated files directly from the host.

### 8. Named volume vs bind mount

| Feature | Named volume | Bind mount |
|---|---|---|
| Managed by | Docker | Host filesystem |
| Host path | Docker-managed | Explicit host path |
| Main use | Persistent application data | Development and file sharing |
| Portability | Docker-managed storage | Depends on host directory |
| Easy to inspect on host | Less direct | Yes |

### 9. tmpfs mount

A tmpfs mount stores data in memory rather than persistent disk storage.

It is temporary and disappears when the container stops.

Typical uses include temporary files or data that should not be persisted.

## PART 3: WORKING WITH NAMED VOLUMES

### 10. Create a volume

```bash
docker volume create pytestforge-data
```

### 11. List volumes

```bash
docker volume ls
```

### 12. Inspect a volume

```bash
docker volume inspect pytestforge-data
```

This displays information such as:
- Volume name.
- Driver.
- Mountpoint.
- Labels.

### 13. Remove a volume

```bash
docker volume rm pytestforge-data
```

Docker generally refuses to remove a volume that is still attached to a container.

**Warning:** Removing a volume can permanently delete its stored data.

### 14. Remove unused volumes

```bash
docker volume prune
```

This removes unused local volumes.

Use this command carefully. An unused volume may still contain important data that you intend to reuse later.

## PART 4: MOUNTING A VOLUME

### 15. Using the -v option

```bash
docker run -d \
  --name pytestforge-api \
  -p 8000:8000 \
  -e DB_PATH=/app/data/user.db \
  -v pytestforge-data:/app/data \
  pytestforge
```

Explanation:

| Option | Purpose |
|---|---|
| `-d` | Run in background |
| `--name` | Assign container name |
| `-p` | Publish container port |
| `-e` | Set environment variable |
| `-v` | Mount volume |

### 16. Using --mount

The more explicit alternative:

```bash
docker run -d \
  --name pytestforge-api \
  -p 8000:8000 \
  --mount type=volume,source=pytestforge-data,target=/app/data \
  -e DB_PATH=/app/data/user.db \
  pytestforge
```

Both commands mount the named volume at `/app/data`.

### 17. What happens if the volume doesn't exist?

With the `-v` syntax, Docker automatically creates a named volume if it doesn't already exist.

However, explicitly creating it first makes the storage setup easier to understand and manage:

```bash
docker volume create pytestforge-data
```

## PART 5: PYTESTFORGE SQLITE PERSISTENCE

### 18. Why configure DB_PATH?

Our FastAPI application originally used:

```python
DB_PATH = "user.db"
```

This made the database location fixed.

We changed it to:

```python
import os

DB_PATH = os.getenv("DB_PATH", "user.db")
```

Now the database location can be configured when starting the container.

### 19. Create the database directory

Our connection code also creates the parent directory:

```python
database_directory = os.path.dirname(DB_PATH)

if database_directory:
    os.makedirs(database_directory, exist_ok=True)

connection = sqlite3.connect(DB_PATH)
connection.row_factory = sqlite3.Row
```

Why?

Because `/app/data` might not exist before the volume is mounted or the application starts.

### 20. Start the application with persistent storage

Create the volume:

```bash
docker volume create pytestforge-data
```

Run the container:

```bash
docker run -d \
  --name pytestforge-api \
  -p 8000:8000 \
  -e DB_PATH=/app/data/user.db \
  -v pytestforge-data:/app/data \
  pytestforge
```

### 21. Verify persistence

Create a user through the API.

Example:

```json
{
  "name": "Docker Persistence Tester",
  "email": "persistence.tester@example.com"
}
```

Then:

1. Verify that the user was created.
2. Stop the container.
3. Remove the container.
4. Create a replacement container using the same volume.
5. Retrieve the user again.

The record should still exist.

**PyTestForge milestone:** You successfully performed this test. Your record remained available after replacing the container.

## PART 6: DOCKER COMPOSE AND VOLUMES

### 22. Define a named volume in Compose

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

volumes:
  pytestforge-data:
```

Compose can create and manage this named volume.

### 23. What is an external volume?

Our PyTestForge Compose configuration uses:

```yaml
volumes:
  pytestforge-data:
    external: true
    name: pytestforge-data
```

`external: true` tells Compose that the volume is managed outside this Compose project.

Compose expects the volume to exist already.

Create it first:

```bash
docker volume create pytestforge-data
```

### 24. docker compose down vs down -v

Normal shutdown:

```bash
docker compose down
```

This removes the Compose containers and network, but preserves named volumes.

Remove Compose-managed named volumes too:

```bash
docker compose down -v
```

Important exception:

An external volume is not removed by `docker compose down -v`.

That is why our external `pytestforge-data` volume remains available.

## PART 7: VOLUME BACKUP AND DATA SAFETY

### 25. Are Docker volumes backups?

No.

A Docker volume provides persistence across container replacement, but it is not a complete backup strategy.

If the volume is accidentally deleted, its data may be lost.

For important data:
- Take regular backups.
- Store backups separately.
- Test restoration.
- Restrict access to stored data.

### 26. Backup concept

A backup can be created by mounting the volume into a temporary container and archiving its contents.

For example, on a Linux shell:

```bash
docker run --rm \
  -v pytestforge-data:/data \
  -v "$PWD":/backup \
  alpine \
  tar -czf /backup/pytestforge-backup.tar.gz -C /data .
```

This creates an archive in the current host directory.

The command uses Alpine as a temporary utility container.

For Windows PowerShell, host-path syntax may differ; use an absolute Windows path for the backup directory when adapting this command.

### 27. Important SQLite consideration

SQLite is a file-based database.

For our learning project, one API container uses one SQLite database file.

Avoid having multiple independent application containers write to the same SQLite file without understanding SQLite locking and concurrency behavior.

For larger multi-instance applications, a database server such as PostgreSQL is usually a better fit.

## PART 8: INTERVIEW QUESTIONS

**Q1. What is a Docker volume?**

A Docker-managed storage mechanism used to persist data independently of a container.

**Q2. Why are volumes needed?**

Container writable-layer data is tied to the container. Volumes preserve data when containers are replaced.

**Q3. What is a named volume?**

A volume identified by a human-readable name, such as `pytestforge-data`.

**Q4. What is an anonymous volume?**

A volume created without a user-specified name.

**Q5. What is a bind mount?**

A mount that maps a specific host filesystem path into a container.

**Q6. What is the difference between a volume and a bind mount?**

Docker manages named volumes, whereas bind mounts use explicit host filesystem paths.

**Q7. Does docker compose down delete named volumes?**

No. Normal `docker compose down` preserves named volumes.

**Q8. What does external: true mean?**

Compose expects the volume to exist independently and does not manage its creation or deletion.

**Q9. Does docker compose down -v remove external volumes?**

No. External volumes are not removed by that command.

**Q10. Is a Docker volume a backup?**

No. It provides persistent storage, but separate backups are still necessary.

**Q11. What happens if a container is removed?**

Its writable layer is removed, but a separately mounted named volume can remain.

**Q12. How did you implement SQLite persistence in PyTestForge?**

I configured the SQLite database path using an environment variable and mounted a Docker named volume at `/app/data`. The application stores its database at `/app/data/user.db`, so the data survives container replacement.

## FINAL REVISION CHECKLIST

- [ ] Explain container writable-layer storage.
- [ ] Explain named and anonymous volumes.
- [ ] Explain bind mounts and tmpfs.
- [ ] Create, list and inspect Docker volumes.
- [ ] Mount a volume using `-v`.
- [ ] Mount a volume using `--mount`.
- [ ] Configure application storage using environment variables.
- [ ] Verify persistence after container replacement.
- [ ] Explain Compose external volumes.
- [ ] Explain `docker compose down` vs `down -v`.
- [ ] Explain why volumes are not backups.