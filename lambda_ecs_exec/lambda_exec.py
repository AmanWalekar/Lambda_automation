import os
import json
import boto3

ecs = boto3.client('ecs')

def lambda_handler(event, context):
    cluster = os.getenv("ECS_CLUSTER")
    service = os.getenv("ECS_SERVICE")
    command = os.getenv("EXEC_COMMAND")

    if not cluster or not service or not command:
        return {"error": "Environment variables ECS_CLUSTER, ECS_SERVICE, EXEC_COMMAND are required"}

    try:
        # Step 1: Find running tasks in service
        task_list = ecs.list_tasks(cluster=cluster, serviceName=service, desiredStatus="RUNNING")

        if not task_list['taskArns']:
            return {"status": "failed", "reason": "No running ECS tasks for service"}

        task_arns = task_list['taskArns']

        target_task = None
        target_container = None

        # Step 2: Loop through tasks and find valid container
        for task in task_arns:
            desc = ecs.describe_tasks(cluster=cluster, tasks=[task])
            containers = desc['tasks'][0]['containers']

            for c in containers:
                if c['name'] != "datadog-agent":
                    target_task = task
                    target_container = c['name']
                    break

            if target_task:
                break

        if not target_task or not target_container:
            return {"status": "failed", "reason": "No container found excluding datadog-agent"}

        # Step 3: Execute command inside selected container
        response = ecs.execute_command(
            cluster=cluster,
            task=target_task,
            container=target_container,
            command=command,
            interactive=True
        )

        return {
            "status": "execution started",
            "cluster": cluster,
            "service": service,
            "task": target_task,
            "container": target_container,
            "command": command,
            "execCommandResponse": response
        }

    except Exception as e:
        return {"status": "error", "details": str(e)}
