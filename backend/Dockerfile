# ABOUTME: Container image for the API process. Works on Fly, Railway or Cloud Run.
# ABOUTME: Never Lambda-style - a turn holds a connection across a multi-second model call.

FROM python:3.14-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .
COPY mani/ mani/
# Seed input, not runtime code - the service reads prompts and frameworks from the database,
# never from disk. Both directories ship so `scripts/seed.py` can populate a fresh database
# from inside the image. `frameworks/` was missing here, which would have failed the seed on
# first deploy with every framework absent.
COPY content/ content/
COPY scripts/ scripts/

# Runs unprivileged. The image holds no secrets; configuration arrives as environment.
RUN useradd --create-home --uid 10001 mani
USER mani

EXPOSE 8000

# The platform's health check should hit /health/ready, which reports the database and the seeded prompts.
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
