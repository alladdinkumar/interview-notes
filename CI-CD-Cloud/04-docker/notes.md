---
title: Docker for testers
priority: 1
jd: Docker / containers
---
## Keywords to say
image and container · layer cache · Dockerfile · multi-stage build · volume and bind mount · network by service name · Compose · health check · Testcontainers · non-root user · exit code 137 · digest

## 30-second answer
An **image** is a read-only package of the application with all it needs. A **container** is a running process from it, isolated by kernel **namespaces** and limited by **cgroups**, so it shares the host's kernel and starts in seconds. For testing it gives three things: the same environment everywhere, dependencies such as a database on demand, and clean parallel runs. I order the Dockerfile for the cache, use health checks and not sleeps, and pin versions.

## Learn
### Container or virtual machine
| | Container | Virtual machine |
|---|---|---|
| Isolation | Processes on one shared kernel | Own kernel |
| Start | Under a second to seconds | Tens of seconds |
| Size | Megabytes | Gigabytes |
| Security border | Weaker | Stronger |

### A Dockerfile for a test suite
```dockerfile
# Exact version. A digest is even stricter.
FROM python:3.13-slim
WORKDIR /tests
# Changes seldom, so this layer stays cached.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Changes often, so it comes last.
COPY . .
RUN useradd --create-home tester
USER tester
# List form: stop signals arrive and the exit code is kept.
ENTRYPOINT ["pytest"]
CMD ["-q", "--junitxml=/tmp/result.xml"]
```
Every instruction makes a layer. If one changes, all **later** ones are built again. That is why the requirements come before the code. A comment needs its own line: after an instruction, `#` is read as part of it.

### Test environment with Compose
```yaml
services:
  db:
    image: postgres:17
    environment:
      POSTGRES_PASSWORD: test-only
    tmpfs: /var/lib/postgresql/data       # in memory: fast, and always empty at the start
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 1s
      retries: 30
  api:
    build: ./api
    environment:
      DATABASE_URL: postgresql://postgres:test-only@db:5432/postgres
    depends_on:
      db:
        condition: service_healthy        # wait until ready, not only started
  tests:
    build: ./tests
    environment:
      BASE_URL: http://api:8000           # service name, not localhost
    depends_on: [api]
```
`docker compose up --build --exit-code-from tests` gives the pipeline the result of the tests.

### Commands
| Aim | Command |
|---|---|
| Run and remove afterwards | `docker run --rm -it image sh` |
| Look inside | `docker exec -it name sh` |
| Output | `docker logs -f --tail 100 name` |
| CPU and memory | `docker stats` |
| Why did it stop? | `docker inspect -f '{{.State.ExitCode}} {{.State.OOMKilled}}' name` |
| Copy a report out | `docker cp name:/tmp/result.xml .` |
| Free space | `docker system df`, then `docker system prune` |

## Interview questions
### What is the difference between an image and a container?
Image: the read-only template, made of layers. Container: a running instance with its own thin writable layer. One image, many containers. Deleting the container deletes what was written there, unless it is on a volume.

### How do you reduce the size and build time of an image?
Small base image, order for the cache, `.dockerignore`, multi-stage build so that compilers stay out, install and clean up in the same `RUN`, and a shared cache in CI.

### `CMD` or `ENTRYPOINT`?
`ENTRYPOINT` is the program, `CMD` the default arguments. With both, `docker run image -k login` replaces only the arguments.

### `COPY` or `ADD`?
`COPY`. `ADD` can also unpack archives and load addresses, which is rarely wanted and surprising.

### How do containers talk to each other?
On a user-defined network by **service name** and the container's own port. `localhost` inside a container means the container itself. Published ports (`-p 8080:80`) are only needed from outside.

### Volume or bind mount?
A volume is managed by Docker and suits data. A bind mount shows a folder of the host, and suits source code and reports. On bind mounts I watch for file ownership problems.

### How do you use Docker in test automation?
Same test image locally and in CI, dependencies by Compose or **Testcontainers** (started from the test code, random ports, removed at the end), browsers from ready images, and one database for each parallel worker.

### A container stops immediately. How do you find out why?
`docker logs`, exit code, then start it with a shell in place of the program. Codes: 0 finished, 1 application error, 125 Docker itself, 126 not executable, 127 command not found, 137 killed (often out of memory), 143 ended by a stop request.

### Why does the test fail in Docker but not locally?
Different versions, missing fonts or system libraries, little shared memory for Chrome (`--shm-size=1g`), time zone, root rights, `localhost`, CPU limit. I read the first error and start a shell in the same image.

### Is `depends_on` enough to wait for a database?
Only with a health check and `service_healthy`. The simple form waits for the start of the container, not until the database accepts connections.

### How do you secure containers?
Not as root, small base image, scan in the pipeline (for example Trivy), no secrets in layers, since they stay visible in the history, read-only file system, only needed capabilities, and regular rebuilds for updates.

### What is the problem with the tag `latest`?
It moves. The same pipeline can use another version tomorrow. I use exact versions, and for release artifacts the digest.

### How do you limit resources, and why in tests?
`--cpus 2 --memory 1g`. Without limits, a performance comparison depends on the neighbours. With a CPU limit, watch for throttling.

### Can you run Docker inside a CI container?
Yes, by mounting the host's socket, which gives control over the whole host, or with Docker-in-Docker, which needs a privileged container. Where possible I use builders that need neither, or the runner's own Docker.

## Traps
- "A container is a light virtual machine." Say shared kernel.
- Secrets in `ENV` or `ARG`.
- `sleep 30` until the database is ready.
- Data kept in the container's writable layer.

## Lead angle
Goal for the team: a new colleague runs the whole suite with one command on the first day. Compose makes it possible, and it removes "works on my machine" from the defect discussions.
