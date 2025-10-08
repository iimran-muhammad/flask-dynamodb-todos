import os
import uuid
from datetime import datetime, timezone

from flask import Flask, render_template, request, redirect, url_for, flash
import boto3
from botocore.exceptions import ClientError

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
DDB_TABLE = os.getenv("DDB_TABLE", "Todos")

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key")  # replace in production

# Set up DynamoDB client/resource
dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
table = dynamodb.Table(DDB_TABLE)

def iso_now():
    return datetime.now(timezone.utc).isoformat()

@app.route("/", methods=["GET"])
def index():
    # list all todos
    try:
        resp = table.scan()
        items = sorted(resp.get("Items", []), key=lambda x: x.get("created_at",""), reverse=True)
    except ClientError as e:
        items = []
        flash(f"Error reading from DynamoDB: {e.response['Error']['Message']}", "error")
    return render_template("index.html", items=items)

@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title", "").strip()
    if not title:
        flash("Title cannot be empty.", "error")
        return redirect(url_for("index"))
    item = {
        "id": str(uuid.uuid4()),
        "title": title,
        "done": False,
        "created_at": iso_now(),
    }
    try:
        table.put_item(Item=item, ConditionExpression="attribute_not_exists(id)")
        flash("Todo added.", "success")
    except ClientError as e:
        flash(f"Error adding item: {e.response['Error']['Message']}", "error")
    return redirect(url_for("index"))

@app.route("/toggle/<id>", methods=["POST"])
def toggle(id):
    try:
        # Flip the 'done' flag using a conditional update
        # First read current value
        current = table.get_item(Key={"id": id}).get("Item")
        if not current:
            flash("Item not found.", "error")
            return redirect(url_for("index"))
        new_done = not bool(current.get("done", False))
        table.update_item(
            Key={"id": id},
            UpdateExpression="SET done = :d, updated_at = :u",
            ExpressionAttributeValues={":d": new_done, ":u": iso_now()},
        )
        flash("Todo updated.", "success")
    except ClientError as e:
        flash(f"Error updating item: {e.response['Error']['Message']}", "error")
    return redirect(url_for("index"))

@app.route("/delete/<id>", methods=["POST"])
def delete(id):
    try:
        table.delete_item(Key={"id": id})
        flash("Todo deleted.", "success")
    except ClientError as e:
        flash(f"Error deleting item: {e.response['Error']['Message']}", "error")
    return redirect(url_for("index"))

if __name__ == "__main__":
    # Bind to 0.0.0.0 for container/VM usage; default port 5000
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
