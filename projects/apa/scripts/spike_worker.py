"""Spike C (ADR-012): serve one task from the cloud state machine, then exit.

The worker only dials out: it long-polls the Activity and reports back.
Run from projects/apa:  APA_SPIKE_ACTIVITY_ARN=... uv run python -m scripts.spike_worker
"""

import json
import os
import socket

import boto3
from botocore.config import Config

ACTIVITY_ARN = os.environ["APA_SPIKE_ACTIVITY_ARN"]

# GetActivityTask holds the connection open for up to 60 s, so wait longer than that.
sfn = boto3.client("stepfunctions", config=Config(read_timeout=70))

while True:
    print("polling", ACTIVITY_ARN)
    task = sfn.get_activity_task(activityArn=ACTIVITY_ARN, workerName=socket.gethostname())
    if not task.get("taskToken"):  # 60 s passed with no work: poll again
        continue
    print("got task, input:", task["input"])
    output = {"message": "hello from the Mac", "input": json.loads(task["input"])}
    sfn.send_task_success(taskToken=task["taskToken"], output=json.dumps(output))
    print("sent SendTaskSuccess")
    break
