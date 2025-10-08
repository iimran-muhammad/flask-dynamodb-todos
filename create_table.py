import os
import boto3

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
DDB_TABLE = os.getenv("DDB_TABLE", "Todos")

dynamodb = boto3.client("dynamodb", region_name=AWS_REGION)

def ensure_table():
    existing = dynamodb.list_tables()["TableNames"]
    if DDB_TABLE in existing:
        print(f"Table '{DDB_TABLE}' already exists.")
        return
    print(f"Creating table '{DDB_TABLE}'...")
    dynamodb.create_table(
        TableName=DDB_TABLE,
        KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST",
    )
    waiter = dynamodb.get_waiter("table_exists")
    waiter.wait(TableName=DDB_TABLE)
    print("Done.")

if __name__ == "__main__":
    ensure_table()
