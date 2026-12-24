"""Save the model and the prediction in a private S3 bucket."""
import sys

import boto3

bucket = sys.argv[1]
s3 = boto3.client("s3")
for name in ["model.joblib", "prediction.json"]:
    s3.upload_file(f"out/{name}", bucket, f"ozone/{name}")
    print(f"Uploaded s3://{bucket}/ozone/{name}")
