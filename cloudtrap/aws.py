import boto3


def make_client(access_key = "test", secret_key = "test"):
    return boto3.client(
        "dynamodb",
        endpoint_url = "http://localhost:4566",
        region_name = "us-east-1",
        aws_access_key_id = access_key,
        aws_secret_access_key = secret_key,
    )