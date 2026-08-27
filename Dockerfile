# --- Step-by-step, explained in EXERCISES.md ---

# 1. Start from a small official base image instead of a full OS.
FROM python:3.12-slim

# 2. Set the working directory inside the container for all following commands.
WORKDIR /app

# 3. Copy only the dependency list first (see EXERCISES.md, Exercise 6, "layer caching").
COPY requirements.txt .

# 4. Install dependencies at build time, not at container start time.
RUN pip install --no-cache-dir -r requirements.txt

# 5. Now copy the rest of the application code.
COPY . .

# 6. Document which port the app listens on (informational, doesn't publish it).
EXPOSE 5000

# 7. Run as a non-root user (good habit, see Exercise 10).
RUN useradd -m appuser
USER appuser

# 8. The command that runs when a container is started from this image.
CMD ["python", "app.py"]
