FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

COPY . .

EXPOSE 5000

# Use gunicorn instead of Flask's dev server for anything beyond local testing.
# 2 workers is plenty for a CTF challenge instance.
CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:5000", "app:app"]
