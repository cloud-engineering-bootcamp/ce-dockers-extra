# Docker Basics — Hands-On Exercise Sheet

A companion project for learning Docker fundamentals. This is a ste-by-step to learning: concepts first, then running containers, then
building your own, then multi-container apps with Compose.

**Files in this folder:**
- `app.py` — a tiny Flask app with a Redis-backed visit counter
- `requirements.txt` — its Python dependencies
- `Dockerfile` — builds the app into an image
- `docker-compose.yml` — runs the app together with a Redis container
- `.dockerignore` — keeps junk out of the build

Prerequisite: Docker Desktop installed and running (`docker --version` should print a version).

---

## Exercise 1 — Run someone else's image

Before building anything, get comfortable running containers other people
already published.

```bash
docker run hello-world
```

Then run something interactive:

```bash
docker run -it ubuntu bash
```

You're now inside a container's shell. Try `ls`, `whoami`, `cat /etc/os-release`,
then `exit` to leave. Notice: when you run it again, it's a **fresh** container —
anything you changed is gone. That's the point of images being read-only templates.

Now run a real web server in the background:

```bash
docker run -d -p 8080:80 --name my-nginx nginx
```

Open `http://localhost:8080` in a browser. `-d` means detached (runs in the
background), `-p 8080:80` maps your machine's port 8080 to the container's port 80.

**Checkpoint:** you should be able to explain, in your own words, the
difference between an image and a container.

---

## Exercise 2 — The commands you'll use constantly

With `my-nginx` still running from Exercise 1:

```bash
docker ps                      # list running containers
docker ps -a                   # include stopped ones
docker logs my-nginx           # see its output
docker exec -it my-nginx bash  # get a shell inside the running container
docker stop my-nginx           # stop it
docker start my-nginx          # start it again
docker rm -f my-nginx          # stop (if needed) and remove it
docker images                  # list images you have locally
docker rmi nginx               # remove the image (optional cleanup)
```

**Checkpoint:** stop and remove every container from Exercise 1 before continuing.

---

## Exercise 3 — Build your own image

This is where this folder's files come in. Look at `Dockerfile` and read the
numbered comments — each one maps to a real instruction:

- `FROM` — the base image everything else builds on top of
- `WORKDIR` — sets the current directory inside the container
- `COPY` — copies files from your machine into the image
- `RUN` — executes a command at **build** time (e.g. installing packages)
- `EXPOSE` — documents which port the app uses
- `CMD` — the command that runs when a container **starts**

Build it:

```bash
docker build -t docker-bootcamp-app .
```

Watch the output — each instruction becomes a "layer." Now run it standalone
(without Redis yet, so the visit counter will report it can't connect — that's expected):

```bash
docker run -p 3000:5000 docker-bootcamp-app
```

Visit `http://localhost:3000`. You built and ran your own container image.

**Checkpoint:** run `docker images` and find `docker-bootcamp-app` in the list.

---

## Exercise 4 — Environment variables

Stop the previous container, then run it again passing a different value for
the `GREETING_NAME` variable the app reads (see `app.py`):

```bash
docker run -p 3000:5000 -e GREETING_NAME=Cohort42 docker-bootcamp-app
```

Refresh the page — the greeting changed, without touching any code or
rebuilding the image. This is how real apps get configured differently across
environments (dev/staging/prod) from the *same* image.

---

## Exercise 5 — Volumes and why containers shouldn't hold state

Run two containers from the same image and compare:

```bash
docker run -it --rm alpine sh -c "echo hello > /data.txt; cat /data.txt"
```

Run it again — the file is gone, because it never existed outside that one
container's writable layer. Now mount a local folder instead:

```bash
mkdir -p /tmp/demo-data
docker run -it --rm -v /tmp/demo-data:/data alpine sh -c "echo hello > /data/file.txt"
cat /tmp/demo-data/file.txt
```

That file now exists on your machine, independent of any container. This is
the idea behind the `volumes:` section in `docker-compose.yml`.

**Checkpoint:** be able to answer: "if I delete a container, what data survives, and why?"

---

## Exercise 6 — Layer caching (why file order in a Dockerfile matters)

Look again at the Dockerfile: `requirements.txt` is copied and installed
*before* the rest of the app code is copied. Try this experiment:

1. `docker build -t docker-bootcamp-app .` (again — should be instant, "cached")
2. Edit something in `app.py` only (not `requirements.txt`)
3. Rebuild: `docker build -t docker-bootcamp-app .`

Notice the `pip install` step is still cached and skipped — only the `COPY . .`
step and after re-run. Now try changing `requirements.txt` instead, and rebuild
again: this time the install step re-runs. Ordering instructions from
"changes rarely" to "changes often" is a core Docker performance habit.

---

## Exercise 7 — Multiple containers with Docker Compose

Running one app plus one database by hand means juggling two `docker run`
commands, a shared network, and matching env vars. `docker-compose.yml` does
this declaratively instead. Read through it, then:

```bash
docker compose up
```

This builds the `web` image from the local `Dockerfile` and starts the
official `redis` image alongside it, on a shared network where `web` can
reach `redis` just by the hostname `redis` (see `app.py`, `host="redis"`).

Visit `http://localhost:3000` a few times and watch the visit counter go up —
this time it works, because Redis is present.

```bash
docker compose ps       # see both services
docker compose logs -f  # follow logs from both
docker compose down     # stop and remove everything Compose created
```

**Checkpoint:** run `docker compose down`, then `docker compose up` again —
the visit counter should have reset to 1 for a normal `down`, but stay
persistent if you run `docker compose down` without `-v` and the volume
survives. Try `docker compose down -v` and compare — that removes the named
volume too, so the count really resets.

---

## Exercise 8 — Live-editing without rebuilding

With `docker compose up` still running, edit the greeting text or a string in
`app.py`, save, and refresh `http://localhost:3000`. Because `docker-compose.yml`
mounts the project folder into the container (`volumes: - .:/app`), the change
appears without a rebuild — useful for development, but notice this is the
opposite of Exercise 5's lesson: here we *want* the container reading live
local files.

---

## Exercise 9 — Debugging a container that won't behave

Deliberately break something — e.g. rename `app.py` to `app_broken.py`
temporarily — then:

```bash
docker compose up --build
```

Read the error in the terminal. Then:

```bash
docker compose logs web
docker exec -it <container_name_or_id> sh   # or bash, depending on the image
```

Get comfortable using `docker ps`, `logs`, and `exec` together to figure out
*why* something isn't working — this is the debugging loop you'll use for
real projects. Undo the rename when done.

---

## Exercise 10 — Good habits checklist

Go back through the Dockerfile and Compose file and identify where each of
these already applies, then discuss why it matters:

- Small base image (`python:3.12-slim`, not a full `python:3.12` or Ubuntu image)
- Not running as root inside the container (`USER appuser`)
- `.dockerignore` keeping unnecessary files out of the build context
- Config passed via environment variables, not hardcoded
- State (Redis data) kept in a named volume, not the container's own filesystem

**Final checkpoint / mini project:** pick a small app you've already written
(any language), write a `Dockerfile` for it from scratch without copying this
one, and get it running with `docker build` + `docker run`. If it needs a
database, add a `docker-compose.yml` modeled on this one.
