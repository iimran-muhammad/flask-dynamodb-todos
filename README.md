# Flask + DynamoDB: Minimal Todo App

This is a tiny Flask web app that uses **Amazon DynamoDB** to store simple todo items.

## Features
- Create, list, toggle (done/pending), and delete todos
- DynamoDB table with a single **partition key**: `id` (string)
- Minimal UI using [Pico.css](https://picocss.com/)

---

## Prereqs
- Python 3.10+
- AWS credentials configured (via IAM role, `~/.aws/credentials`, or environment variables)
- An AWS Region (default: `us-east-1`)

> **Optional:** You can run against **DynamoDB Local**. See below.

---

## Setup

```bash
cd flask-dynamodb-todos
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Set environment (or copy .env.example to .env and export manually)
export AWS_REGION=us-east-1
export DDB_TABLE=Todos
export FLASK_SECRET_KEY=change-me
```

Create the DynamoDB table:
```bash
python create_table.py
```

Run the app:
```bash
python app.py
# Open http://127.0.0.1:5000
```

---

## Using DynamoDB Local (Optional)

Start a local DynamoDB in Docker:
```bash
docker run -p 8000:8000 amazon/dynamodb-local
```

Then point the app to it by setting a custom endpoint URL before running either script:

```python
# Add this snippet near where boto3.resource/client is created if you want to use local:
# dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION, endpoint_url="http://localhost:8000")
# client   = boto3.client("dynamodb", region_name=AWS_REGION, endpoint_url="http://localhost:8000")
```

Or override with environment variables using AWS SDK support:
```bash
export AWS_ACCESS_KEY_ID=dummy
export AWS_SECRET_ACCESS_KEY=dummy
export AWS_REGION=us-east-1
```

Recreate the table on local:
```bash
python create_table.py
```

---

## Table Schema

- **Table name:** `Todos` (configurable via `DDB_TABLE`)
- **Primary key:** `id` (string)

Each item looks like:
```json
{
  "id": "uuid",
  "title": "Prepare Docker lab",
  "done": false,
  "created_at": "2025-10-01T12:00:00Z",
  "updated_at": "2025-10-01T12:05:00Z"
}
```

---

## Notes
- In production, use IAM roles (on EC2/ECS/Lambda) or AWS SSO for credentials and set a strong `FLASK_SECRET_KEY`.
- To deploy in a container, bind to `0.0.0.0` and expose port `5000` (already configured).
```bash
# Example Dockerfile (not included by default):
# FROM python:3.12-slim
# WORKDIR /app
# COPY requirements.txt .
# RUN pip install -r requirements.txt
# COPY . .
# ENV PORT=5000
# CMD ["python", "app.py"]
```
