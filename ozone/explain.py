"""Ask Claude on Amazon Bedrock to explain the prediction in plain language."""
import json
import sys

import boto3

MODEL_ID = "global.anthropic.claude-haiku-5-5"

bucket = sys.argv[1]
obj = boto3.client("s3").get_object(Bucket=bucket, Key="ozone/prediction.json")
prediction = json.loads(obj["Body"].read())

SYSTEM = """You explain air quality forecasts to people in Mexico City.
Use only the numbers in the JSON. Never invent or recalculate a value.
Write at most 4 short sentences: the forecast with its date, whether it is above
or below the usual level for that month, how uncertain it is, and what the model
looked at most. Do not say if the air is safe or unsafe: a daily average can't tell.
Say that this is a student project and not an official forecast."""

response = boto3.client("bedrock-runtime", region_name="us-east-1").converse(
    modelId=MODEL_ID,
    system=[{"text": SYSTEM}],
    messages=[{"role": "user", "content": [{"text": json.dumps(prediction)}]}],
    inferenceConfig={"maxTokens": 2000},
)

# The reply can also carry reasoning blocks, so keep only the text
for block in response["output"]["message"]["content"]:
    if "text" in block:
        print(block["text"])
print("\nTokens:", response["usage"]["inputTokens"], "in,", response["usage"]["outputTokens"], "out")
