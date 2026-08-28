# Docker Basics — Hands-On Lab Solution

This document provides a complete step-by-step solution for the **Docker Basics — Hands-On Exercise Sheet** using **WSL 2 (Ubuntu) inside VS Code**.

Repository:

```text
https://github.com/cloud-engineering-bootcamp/ce-dockers-extra.git
```

The repository contains:

```text
.dockerignore
docker-compose.yml
Dockerfile
app.py
README.md
requirements.txt
```

The application is a small Flask web application. It reads a `GREETING_NAME` environment variable and uses Redis to store a visit counter.

---

## 0. Environment Setup — WSL Ubuntu + VS Code + Docker Desktop

### 0.1 Prerequisites

You should have:

- Windows with WSL 2 enabled
- Ubuntu installed under WSL
- Docker Desktop installed on Windows
- Docker Desktop WSL integration enabled for Ubuntu
- VS Code installed
- VS Code **WSL** extension installed
- Git available inside Ubuntu

In Docker Desktop, verify:

```text
Settings → Resources → WSL Integration
```

Enable integration for your Ubuntu distribution.

### 0.2 Open the WSL terminal

Open Ubuntu directly, or open a VS Code terminal connected to WSL.

The prompt should look similar to:

```text
username@computer:~$
```

Do not run the Docker lab from PowerShell if the goal is to practise inside WSL.

### 0.3 Verify Docker

Run:

```bash
docker --version
```

Example:

```text
Docker version 27.x.x, build ...
```

Then verify that the Docker engine is reachable:

```bash
docker info
```

Also verify Compose:

```bash
docker compose version
```

If `docker --version` works but `docker info` cannot connect to the daemon, start Docker Desktop and verify that WSL integration is enabled.

### 0.4 Clone the repository

For good WSL performance, keep the project in the Linux filesystem, for example under your home directory:

```bash
cd ~
git clone https://github.com/cloud-engineering-bootcamp/ce-dockers-extra.git
cd ce-dockers-extra
```

Confirm the files:

```bash
ls -la
```

Expected files include:

```text
.dockerignore
Dockerfile
README.md
app.py
docker-compose.yml
requirements.txt
```

### 0.5 Open the project in VS Code

From the WSL terminal:

```bash
code .
```

VS Code should indicate that the folder is opened in WSL/Ubuntu.

---

# Exercise 1 — Run Someone Else's Image

## 1.1 Run `hello-world`

Execute:

```bash
docker run hello-world
```

### What Docker does

Docker roughly performs the following sequence:

```text
Docker CLI
   ↓
Docker Engine
   ↓
Looks for hello-world locally
   ↓
Image not found locally
   ↓
Pulls image from registry
   ↓
Creates a container from the image
   ↓
Runs the container
   ↓
Container prints its message and exits
```

Check the container afterward:

```bash
docker ps
```

It will normally not appear because it has already exited.

Now run:

```bash
docker ps -a
```

The stopped `hello-world` container should appear.

---

## 1.2 Run an interactive Ubuntu container

Execute:

```bash
docker run -it ubuntu bash
```

Options:

- `-i` = keep standard input open
- `-t` = allocate a terminal
- `ubuntu` = image name
- `bash` = process to start inside the container

You are now inside the container.

Run:

```bash
ls
```

Then:

```bash
whoami
```

Expected result:

```text
root
```

Then:

```bash
cat /etc/os-release
```

This confirms that the filesystem/user space inside the container is Ubuntu.

Create a temporary file to demonstrate container-local state:

```bash
echo "created inside first container" > /test-file.txt
cat /test-file.txt
```

Leave the container:

```bash
exit
```

Start another new Ubuntu container:

```bash
docker run -it ubuntu bash
```

Check for the previous file:

```bash
cat /test-file.txt
```

Expected:

```text
cat: /test-file.txt: No such file or directory
```

Why? The second `docker run` created a **new container** from the Ubuntu image. It did not reopen the previous container.

Exit:

```bash
exit
```

---

## 1.3 Run Nginx in detached mode

Run:

```bash
docker run -d -p 8080:80 --name my-nginx nginx
```

Meaning:

- `docker run` = create and start a new container
- `-d` = detached/background mode
- `-p 8080:80` = map host port `8080` to container port `80`
- `--name my-nginx` = give the container a readable name
- `nginx` = use the Nginx image

Verify:

```bash
docker ps
```

You should see something similar to:

```text
CONTAINER ID   IMAGE   COMMAND   STATUS   PORTS                  NAMES
...            nginx   ...       Up ...   0.0.0.0:8080->80/tcp   my-nginx
```

Open the following URL from Windows:

```text
http://localhost:8080
```

The default Nginx welcome page should appear.

You can also test it from WSL:

```bash
curl http://localhost:8080
```

---

## Exercise 1 Checkpoint

### What is an image?

A Docker **image** is an immutable/read-only template containing an application's filesystem, runtime, libraries, dependencies, and default startup configuration.

### What is a container?

A Docker **container** is a runnable instance created from an image. It adds a writable container layer and has its own process/runtime state.

A useful mental model is:

```text
Image = class/template
Container = running instance
```

One image can be used to create many independent containers.

---

# Exercise 2 — Common Docker Commands

Keep `my-nginx` running initially.

## 2.1 List running containers

```bash
docker ps
```

This displays only currently running containers.

---

## 2.2 List all containers

```bash
docker ps -a
```

This displays running and stopped containers.

---

## 2.3 View container logs

```bash
docker logs my-nginx
```

After visiting `http://localhost:8080`, Nginx access log entries should appear.

Follow logs continuously with:

```bash
docker logs -f my-nginx
```

Press `Ctrl+C` to stop following the logs. This does not stop the container.

---

## 2.4 Open a shell inside the running container

The lab gives:

```bash
docker exec -it my-nginx bash
```

If `bash` is not available in a particular image, use the more portable shell:

```bash
docker exec -it my-nginx sh
```

Inside the container, try:

```bash
whoami
pwd
ls
```

Exit:

```bash
exit
```

`docker exec` is different from `docker run`:

```text
docker run  → creates a new container
docker exec → runs another command inside an existing running container
```

---

## 2.5 Stop the Nginx container

```bash
docker stop my-nginx
```

Verify:

```bash
docker ps
```

It should no longer be listed as running.

Check all containers:

```bash
docker ps -a
```

`my-nginx` should now have an `Exited` status.

---

## 2.6 Start the same container again

```bash
docker start my-nginx
```

Verify:

```bash
docker ps
```

Important distinction:

- `docker start my-nginx` starts the **existing** container.
- `docker run nginx` creates a **new** container.

---

## 2.7 Remove the container

```bash
docker rm -f my-nginx
```

`-f` forces Docker to stop it first if it is running.

Verify:

```bash
docker ps -a
```

`my-nginx` should be gone.

---

## 2.8 List local images

```bash
docker images
```

You should see images such as:

```text
hello-world
ubuntu
nginx
```

---

## 2.9 Optional image cleanup

Remove the Nginx image:

```bash
docker rmi nginx
```

If Docker says the image is being used by a container, remove the relevant container first.

The image can always be pulled again later.

---

## Exercise 2 Checkpoint

Before Exercise 3, make sure the Exercise 1 containers are not running.

Check:

```bash
docker ps
```

If necessary, inspect all containers:

```bash
docker ps -a
```

Remove an unwanted container with:

```bash
docker rm -f <container_name_or_id>
```

---

# Exercise 3 — Build Your Own Image

The repository's `Dockerfile` contains the following logical stages:

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
RUN useradd -m appuser
USER appuser
CMD ["python", "app.py"]
```

## 3.1 Understand the Dockerfile instructions

### `FROM`

```dockerfile
FROM python:3.12-slim
```

Defines the base image. This image already contains Python 3.12 while being smaller than the full Python image.

### `WORKDIR`

```dockerfile
WORKDIR /app
```

Sets `/app` as the working directory for subsequent instructions and for the default running process.

### First `COPY`

```dockerfile
COPY requirements.txt .
```

Copies only the dependency file first. This is important for Docker build caching.

### `RUN`

```dockerfile
RUN pip install --no-cache-dir -r requirements.txt
```

Runs during **image build time** and installs:

```text
Flask 3.0.3
Redis Python client 5.0.4
```

### Second `COPY`

```dockerfile
COPY . .
```

Copies the application files into `/app` in the image.

### `EXPOSE`

```dockerfile
EXPOSE 5000
```

Documents that the application listens on TCP port 5000.

Important: `EXPOSE` does **not** publish the port to your host. `-p` or Compose `ports:` performs the actual host-to-container mapping.

### Non-root user

```dockerfile
RUN useradd -m appuser
USER appuser
```

Creates a less-privileged user and runs the application as that user instead of root.

### `CMD`

```dockerfile
CMD ["python", "app.py"]
```

Defines the default process when a container starts from the image.

---

## 3.2 Build the image

Make sure you are in the repository root:

```bash
pwd
ls
```

The current directory must contain the `Dockerfile`.

Build:

```bash
docker build -t docker-bootcamp-app .
```

Meaning:

- `docker build` = build an image
- `-t docker-bootcamp-app` = assign a name/tag
- `.` = send the current directory as the build context

After the build completes, verify:

```bash
docker images
```

Expected image name:

```text
docker-bootcamp-app
```

---

## 3.3 Run the Flask application without Redis

Run:

```bash
docker run -p 3000:5000 docker-bootcamp-app
```

Port mapping:

```text
WSL/host port 3000
        ↓
container port 5000
        ↓
Flask application
```

Open:

```text
http://localhost:3000
```

Because Redis is not running and there is no Docker network service named `redis`, the expected page is similar to:

```text
Hello, World! (Redis not reachable yet - visit count unavailable)
```

This is expected behavior, not a failure of the Flask container.

The application catches the Redis connection error and continues serving the greeting.

Stop the foreground container with:

```text
Ctrl+C
```

---

## Exercise 3 Checkpoint

Run:

```bash
docker images
```

Confirm that `docker-bootcamp-app` exists.

Optional:

```bash
docker image inspect docker-bootcamp-app
```

This displays detailed image metadata.

---

# Exercise 4 — Environment Variables

The application reads:

```python
name = os.environ.get("GREETING_NAME", "World")
```

Therefore:

- if `GREETING_NAME` is absent, the value is `World`
- if it is provided, the supplied value is used

Run:

```bash
docker run -p 3000:5000 -e GREETING_NAME=Cohort42 docker-bootcamp-app
```

Open:

```text
http://localhost:3000
```

Expected greeting:

```text
Hello, Cohort42! (Redis not reachable yet - visit count unavailable)
```

The image was not rebuilt.

This demonstrates a core container principle:

```text
Build once
   ↓
Configure at runtime
   ↓
Use the same image in dev/staging/production
```

Stop the container with:

```text
Ctrl+C
```

### Checkpoint answer

Environment variables separate **configuration** from application code. They allow one immutable image to behave differently in different environments.

---

# Exercise 5 — Volumes and Container State

## 5.1 Demonstrate ephemeral container-local storage

Run:

```bash
docker run -it --rm alpine sh -c "echo hello > /data.txt; cat /data.txt"
```

Expected output:

```text
hello
```

Explanation:

- Docker creates a new Alpine container.
- The command writes `/data.txt` into that container's writable layer.
- The command prints the file.
- The process exits.
- `--rm` tells Docker to delete the container automatically.

Run exactly the same command again:

```bash
docker run -it --rm alpine sh -c "echo hello > /data.txt; cat /data.txt"
```

This is another new container. It creates another new `/data.txt`.

To make the disappearance more obvious, run:

```bash
docker run -it --rm alpine sh -c "ls -l /data.txt || echo 'file does not exist in this new container'"
```

The file is not present because it belonged to the deleted container's writable layer.

---

## 5.2 Use a bind mount

Create a directory in WSL:

```bash
mkdir -p /tmp/demo-data
```

Mount it into an Alpine container:

```bash
docker run -it --rm -v /tmp/demo-data:/data alpine sh -c "echo hello > /data/file.txt"
```

Now inspect the host directory:

```bash
cat /tmp/demo-data/file.txt
```

Expected:

```text
hello
```

The container no longer exists, but the host file still exists.

Why?

```text
Container /data
      │
      │ bind mount
      ↓
WSL host /tmp/demo-data
```

The actual file is stored outside the container writable layer.

---

## Exercise 5 Checkpoint

### If a container is deleted, what data survives?

Data survives if it is stored outside the container's own writable layer, for example in:

1. a **bind mount**, where a host path is mounted into the container; or
2. a **Docker named volume**, which is managed separately from the container.

Data stored only inside the container's writable layer is removed when that container is removed.

Important nuance: stopping and restarting the **same** container does not delete its writable layer. Removing the container does.

---

# Exercise 6 — Docker Layer Caching

The relevant Dockerfile order is:

```dockerfile
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
```

This is intentional.

## 6.1 Rebuild without changing anything

Run:

```bash
docker build -t docker-bootcamp-app .
```

Because the inputs have not changed, many build steps should show caching, such as:

```text
CACHED
```

or equivalent BuildKit output.

---

## 6.2 Modify only `app.py`

A safe test is to add a harmless comment to the end of `app.py`:

```python
# cache-test
```

Save the file.

Rebuild:

```bash
docker build -t docker-bootcamp-app .
```

Expected behavior:

- the `COPY requirements.txt .` layer remains cached
- the `pip install` layer remains cached
- `COPY . .` is invalidated because application files changed
- subsequent dependent layers may execute again

The expensive dependency installation does not have to run again.

---

## 6.3 Modify `requirements.txt`

A safe way to change the file without changing dependencies is to temporarily add a comment:

```text
# cache-test
```

For example:

```text
flask==3.0.3
redis==5.0.4
# cache-test
```

Rebuild:

```bash
docker build -t docker-bootcamp-app .
```

Now the checksum of `requirements.txt` changed, so:

```dockerfile
COPY requirements.txt .
```

is invalidated and therefore:

```dockerfile
RUN pip install --no-cache-dir -r requirements.txt
```

runs again.

After the experiment, remove the temporary comments if desired.

---

## Exercise 6 Checkpoint

Good Dockerfile ordering generally follows this principle:

```text
Instructions/files that change rarely
              ↓
Instructions/files that change more frequently
```

For Python applications, dependency files are therefore commonly copied and installed before copying the complete source tree.

This improves build speed without changing application behavior.

---

# Exercise 7 — Multiple Containers with Docker Compose

The repository's `docker-compose.yml` defines two services:

```yaml
services:
  web:
    build: .
    ports:
      - "3000:5000"
    environment:
      - GREETING_NAME=Bootcamp
    volumes:
      - .:/app
    depends_on:
      - redis

  redis:
    image: redis:7-alpine
    volumes:
      - redis-data:/data

volumes:
  redis-data:
```

## 7.1 Understand the architecture

```text
Browser
  │
  │ localhost:3000
  ↓
web container
Flask :5000
  │
  │ hostname: redis
  │ port: 6379
  ↓
redis container
  │
  ↓
redis-data named volume
```

Compose automatically creates a project network. Services can resolve one another by service name.

That is why this application code works under Compose:

```python
redis.Redis(host="redis", port=6379, db=0)
```

`redis` is not `localhost`. It is the Compose service hostname.

Inside the `web` container:

```text
localhost = web container itself
redis     = Redis service/container on the Compose network
```

---

## 7.2 Start the application stack

Run from the repository root:

```bash
docker compose up
```

Compose should:

1. build the local `web` image if needed
2. pull `redis:7-alpine` if needed
3. create the Compose network
4. create the named `redis-data` volume if needed
5. start Redis
6. start the web application

Open:

```text
http://localhost:3000
```

Expected first request:

```text
Hello, Bootcamp! This page has been visited 1 times.
```

Refresh several times:

```text
... visited 2 times.
... visited 3 times.
... visited 4 times.
```

The exact number depends on how many requests you make.

---

## 7.3 Inspect Compose services

Open another WSL terminal in the same project directory and run:

```bash
docker compose ps
```

You should see both `web` and `redis` services.

You can also run:

```bash
docker ps
```

---

## 7.4 View logs

Follow all Compose logs:

```bash
docker compose logs -f
```

Press:

```text
Ctrl+C
```

to stop following logs.

View only the Flask service logs:

```bash
docker compose logs web
```

View Redis logs:

```bash
docker compose logs redis
```

---

## 7.5 Stop and remove Compose containers

If `docker compose up` is running in the foreground, press:

```text
Ctrl+C
```

Then run:

```bash
docker compose down
```

This normally removes:

- Compose service containers
- Compose network

It **does not remove named volumes by default**.

Confirm the Redis volume still exists:

```bash
docker volume ls
```

You should see a project-prefixed volume whose name ends in something like:

```text
redis-data
```

---

## 7.6 Verify persistence across normal `down`

Start the stack again:

```bash
docker compose up
```

Refresh:

```text
http://localhost:3000
```

The counter should continue from its previous value because Redis data is stored in the named volume.

### Important correction to the original lab wording

A normal:

```bash
docker compose down
```

**preserves named volumes** unless `-v`/`--volumes` is supplied. Therefore the Redis count should normally survive a regular `down` followed by `up`.

---

## 7.7 Remove the named volume

Stop the foreground Compose process with `Ctrl+C`, then run:

```bash
docker compose down -v
```

The `-v` option removes named volumes declared by the Compose project.

Verify:

```bash
docker volume ls
```

Start again:

```bash
docker compose up
```

Open:

```text
http://localhost:3000
```

The visit counter should start from `1` again because the previous Redis data volume was deleted.

---

## Exercise 7 Checkpoint

### Why use Compose?

Without Compose, we would need to manually coordinate:

- application container
- Redis container
- Docker network
- environment variables
- host port mapping
- persistent storage
- startup commands

Compose expresses the desired multi-container application in one YAML file and manages the stack as one project.

### Difference between `down` and `down -v`

```text
docker compose down
    → removes containers/network
    → keeps named volume data


docker compose down -v
    → removes containers/network
    → also removes named volumes
    → Redis data resets
```

---

# Exercise 8 — Live Editing Without Rebuilding

The `web` service contains:

```yaml
volumes:
  - .:/app
```

This bind-mounts the repository directory from WSL into `/app` inside the running web container.

## 8.1 Verify the bind mount

Start the stack if it is not already running:

```bash
docker compose up
```

In another terminal:

```bash
docker compose exec web sh
```

Then inside the container:

```bash
pwd
ls -la
```

Expected working directory:

```text
/app
```

Exit:

```bash
exit
```

---

## 8.2 Edit the source file

In VS Code, change a response string in `app.py`.

For example, change:

```python
return f"Hello, {name}! This page has been visited {count} times.\n"
```

to something temporary such as:

```python
return f"Hello from Docker, {name}! This page has been visited {count} times.\n"
```

Save the file.

### Important behavior of this repository

The bind mount makes the modified file immediately visible **inside the container**, but the current repository starts Flask using:

```text
python app.py
```

and `app.py` does not enable Flask's debug/reloader mode.

Therefore the already-running Python process may continue using the previously loaded code until the web service restarts.

You can verify that the file itself changed inside the container:

```bash
docker compose exec web grep "Hello" app.py
```

Restart only the web service:

```bash
docker compose restart web
```

Then refresh:

```text
http://localhost:3000
```

The change should now appear.

The important point is that **no image rebuild was required**.

After the test, restore the original application string if needed and run:

```bash
docker compose restart web
```

---

## Exercise 8 Checkpoint

The same Docker storage mechanism can be used for different purposes:

```text
Bind mount for source code
→ intentionally exposes changing host files to a development container

Named volume for Redis
→ stores application state independently from container lifecycle
```

Development bind mounts are convenient, but production images are normally kept immutable rather than mounting a developer source tree over the application directory.

---

# Exercise 9 — Debugging a Broken Container

This exercise intentionally introduces a failure.

## 9.1 Stop the current stack

If Compose is running in the foreground:

```text
Ctrl+C
```

Then:

```bash
docker compose down
```

---

## 9.2 Rename `app.py`

From WSL:

```bash
mv app.py app_broken.py
```

Verify:

```bash
ls
```

You should now see `app_broken.py` and no `app.py`.

---

## 9.3 Build and start the broken stack

Run:

```bash
docker compose up --build
```

The image still has this startup command:

```dockerfile
CMD ["python", "app.py"]
```

But `app.py` no longer exists.

Expected failure will be similar to:

```text
python: can't open file '/app/app.py': [Errno 2] No such file or directory
```

The web container will exit.

---

## 9.4 Inspect container state

In another terminal:

```bash
docker compose ps -a
```

or:

```bash
docker ps -a
```

Look for the exited web container and its exit status.

---

## 9.5 Inspect service logs

Run:

```bash
docker compose logs web
```

This should show the actual startup error.

A very common debugging mistake is to stare only at `docker ps`. The container's logs usually explain **why** it exited.

---

## 9.6 About `docker exec` on a crashed container

The lab suggests:

```bash
docker exec -it <container_name_or_id> sh
```

This works only if the target container is **running**.

If the `web` container has already exited, Docker will return an error because there is no running process namespace into which it can execute a shell.

For this failure, a useful alternative is to start a one-off service container with a shell instead of the normal command:

```bash
docker compose run --rm --entrypoint sh web
```

Inside it:

```bash
pwd
ls -la
```

You can directly observe that `/app/app.py` is absent and `app_broken.py` exists.

Exit:

```bash
exit
```

---

## 9.7 Fix the problem

Restore the correct filename:

```bash
mv app_broken.py app.py
```

Start again:

```bash
docker compose up --build
```

Open:

```text
http://localhost:3000
```

The application should work again.

---

## Exercise 9 Checkpoint — Practical Debugging Loop

A useful Docker troubleshooting sequence is:

```text
1. docker compose ps -a / docker ps -a
              ↓
2. Is the container running or exited?
              ↓
3. docker compose logs <service>
              ↓
4. Read the first meaningful application error
              ↓
5. If container is running:
      docker compose exec <service> sh
   If it immediately crashes:
      docker compose run --rm --entrypoint sh <service>
              ↓
6. Inspect files, environment, network, ports and processes
              ↓
7. Correct the cause
              ↓
8. Rebuild only if the image itself changed
```

Useful commands:

```bash
docker ps
docker ps -a
docker compose ps -a
docker compose logs web
docker compose logs redis
docker inspect <container>
docker compose exec web sh
docker compose run --rm --entrypoint sh web
```

---

# Exercise 10 — Good Docker Habits

## 10.1 Small base image

Repository:

```dockerfile
FROM python:3.12-slim
```

Why it matters:

- smaller download size
- smaller storage footprint
- fewer unnecessary packages
- smaller potential attack surface than a full general-purpose OS image

`slim` is not automatically the smallest possible image, but it is a sensible balance for this educational Python application.

---

## 10.2 Do not run the application as root

Repository:

```dockerfile
RUN useradd -m appuser
USER appuser
```

Why it matters:

If an application is compromised, running as a non-root user reduces what the compromised process can do inside the container.

Containers are an isolation mechanism, but they should not be treated as a reason to ignore normal least-privilege security practices.

Verify at runtime:

```bash
docker compose exec web whoami
```

Expected:

```text
appuser
```

---

## 10.3 Use `.dockerignore`

The repository ignores:

```text
__pycache__
*.pyc
.git
.env
```

Why it matters:

The build context is the set of files Docker receives for the build.

Excluding unnecessary or sensitive files can:

- reduce build-context size
- improve build speed
- avoid accidentally copying local development artifacts
- help prevent secrets such as `.env` files from entering the image

Important: `.dockerignore` is useful, but it should not be the only secret-management control.

---

## 10.4 Configuration through environment variables

Application:

```python
name = os.environ.get("GREETING_NAME", "World")
```

Compose:

```yaml
environment:
  - GREETING_NAME=Bootcamp
```

Why it matters:

The image does not need to be rebuilt just because deployment configuration changes.

---

## 10.5 Keep state outside disposable containers

Compose:

```yaml
redis:
  volumes:
    - redis-data:/data
```

and:

```yaml
volumes:
  redis-data:
```

Why it matters:

Containers can be destroyed and recreated while persistent data remains separately managed.

The application container should be treated as replaceable infrastructure.

---

# Final Checkpoint Answers

## 1. Image vs container

An **image** is the immutable template. A **container** is an instance created from that image with runtime state and a writable layer.

## 2. `docker run` vs `docker start`

```text
docker run   → creates a new container and starts it
docker start → starts an existing stopped container
```

## 3. `docker run` vs `docker exec`

```text
docker run  → creates a new container
docker exec → runs a command in an existing running container
```

## 4. `EXPOSE` vs `-p`

```text
EXPOSE 5000
```

is image metadata/documentation.

```bash
-p 3000:5000
```

actually publishes/maps host port 3000 to container port 5000.

## 5. Why does standalone Flask fail to count visits?

`app.py` connects to Redis using hostname:

```text
redis
```

When the Flask container is run by itself, there is no Redis service with that hostname on its container network, so the connection fails. The application is intentionally written to catch that error.

## 6. Why does it work with Compose?

Compose starts both services and creates a shared Docker network. The `web` service can resolve the Redis service using the DNS name `redis`.

## 7. Why does `docker compose down` not normally delete the counter?

The counter is stored in the `redis-data` named volume. Regular `docker compose down` removes service containers and the Compose network but does not remove declared named volumes by default.

## 8. What resets Redis data?

```bash
docker compose down -v
```

removes the named volume along with the Compose resources.

## 9. Why is Dockerfile instruction order important?

Docker reuses cached layers while the inputs to those layers remain unchanged. Copying dependency manifests before frequently changing source code allows dependency-install layers to remain cached across most source-code edits.

## 10. Why use a non-root user?

It follows least privilege and reduces the impact of an application compromise.

---

# Final Mini Project — Example Solution

The exercise asks for a small application containerized from scratch. A minimal Python example is shown below.

## Project structure

```text
mini-app/
├── app.py
├── requirements.txt
├── Dockerfile
└── .dockerignore
```

## `app.py`

```python
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "My Docker mini project is working!\n"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
```

## `requirements.txt`

```text
flask==3.0.3
```

## `.dockerignore`

```text
__pycache__
*.pyc
.git
.env
```

## `Dockerfile`

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN useradd -m appuser
USER appuser

EXPOSE 5000

CMD ["python", "app.py"]
```

Build:

```bash
docker build -t my-mini-app .
```

Run:

```bash
docker run --rm -p 3000:5000 my-mini-app
```

Visit:

```text
http://localhost:3000
```

Expected:

```text
My Docker mini project is working!
```

This satisfies the mini-project requirement for a simple application that does not need a database.

---

# Useful Cleanup Commands After the Lab

Stop and remove this Compose stack plus its volume:

```bash
docker compose down -v
```

List containers:

```bash
docker ps -a
```

List images:

```bash
docker images
```

List volumes:

```bash
docker volume ls
```

Remove the bootcamp image if no longer needed:

```bash
docker rmi docker-bootcamp-app
```

Remove dangling build cache if you deliberately want to clean unused cache:

```bash
docker builder prune
```

Do not use aggressive cleanup commands blindly on a machine that contains other Docker projects.

---

# WSL/Docker Troubleshooting

## Error: Cannot connect to the Docker daemon

Example:

```text
Cannot connect to the Docker daemon ...
```

Check:

1. Docker Desktop is running.
2. WSL integration is enabled for Ubuntu.
3. Restart the WSL terminal after changing Docker Desktop integration settings.

Then:

```bash
docker info
```

---

## Error: Port is already allocated

Example:

```text
Bind for 0.0.0.0:3000 failed: port is already allocated
```

Find running Docker containers:

```bash
docker ps
```

Stop the container using that port, or choose a different host port, for example:

```bash
docker run -p 3001:5000 docker-bootcamp-app
```

Then browse to:

```text
http://localhost:3001
```

---

## Error: Container name is already in use

Example:

```text
The container name "/my-nginx" is already in use
```

Check:

```bash
docker ps -a
```

Remove the old container:

```bash
docker rm -f my-nginx
```

Then run the command again.

---

## Error: `docker exec` says the container is not running

Check:

```bash
docker ps -a
```

Then inspect logs:

```bash
docker logs <container_name_or_id>
```

For Compose:

```bash
docker compose logs web
```

Remember: `docker exec` requires a running container.

---

## Browser does not show a code edit from Exercise 8

The source file is bind-mounted, but the current Flask process does not automatically reload Python code.

Run:

```bash
docker compose restart web
```

Then refresh the browser.

No image rebuild is needed.

---

# Lab Completion Checklist

- [ ] Docker works from WSL Ubuntu.
- [ ] `hello-world` ran successfully.
- [ ] An interactive Ubuntu container was used.
- [ ] Nginx was published on `localhost:8080`.
- [ ] `docker ps`, `logs`, `exec`, `stop`, `start`, `rm`, `images` were practised.
- [ ] `docker-bootcamp-app` was built successfully.
- [ ] Flask was reached through `localhost:3000`.
- [ ] `GREETING_NAME` was changed using an environment variable.
- [ ] Ephemeral container storage was demonstrated.
- [ ] A bind mount was demonstrated.
- [ ] Docker layer caching was tested.
- [ ] Flask and Redis were run together using Compose.
- [ ] Redis persistence was verified after normal `docker compose down`.
- [ ] Redis reset was verified using `docker compose down -v`.
- [ ] Bind-mounted source code was edited without rebuilding the image.
- [ ] A broken container was diagnosed using status and logs.
- [ ] Non-root user, slim base image, `.dockerignore`, environment configuration, and named volumes were identified.
- [ ] A small final application was containerized from scratch.

---

# Core Mental Model

If only a few concepts are remembered from this lab, remember these:

```text
Dockerfile
   ↓ docker build
Image
   ↓ docker run
Container
```

```text
Container filesystem only
→ disposable with the container

Volume / bind mount
→ lives outside the container writable layer
```

```text
One service
→ docker run can be enough

Several cooperating services
→ Docker Compose is usually easier
```

```text
Image
→ package application + dependencies

Environment variables
→ runtime configuration

Volumes
→ persistent data

Networks
→ service-to-service communication
```

That separation is the foundation of the entire lab.
