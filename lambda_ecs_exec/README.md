### 📌 Overview

This AWS Lambda function allows you to **execute a command inside one running ECS task per service**.
It supports **multiple comma-separated ECS services** and automatically selects a **valid container** (excluding `datadog-agent`).

Useful for:

* Running **diagnostic commands** on ECS Fargate tasks
* Triggering **debug SSH-like exec sessions**
* Automated admin/debug workflows

---

### 🛠 How It Works

1. Lambda reads environment variables:

   * `ECS_CLUSTER` → ECS cluster name
   * `ECS_SERVICE` → One or multiple services (comma-separated)
   * `EXEC_COMMAND` → Command to execute inside the container
2. For each service:
   ✅ Fetches running tasks
   ✅ Selects first non-Datadog container
   ✅ Calls `ecs:execute-command`
3. Returns a clean JSON result indicating execution for each service

---

### 🔧 Required AWS Permissions

Attach the following IAM permissions to the Lambda execution role:

```json
{
    "Effect": "Allow",
    "Action": [
        "ecs:ListTasks",
        "ecs:DescribeTasks",
        "ecs:ExecuteCommand"
    ],
    "Resource": "*"
},
{
    "Effect": "Allow",
    "Action": [
        "ssm:StartSession",
        "ssm:DescribeSessions",
        "ssm:GetConnectionStatus"
    ],
    "Resource": "*"
},
{
    "Effect": "Allow",
    "Action": [
        "kms:Decrypt"
    ],
    "Resource": "*"
}
```

Make sure ECS Service has **Execute Command Enabled** ✅

---

### 🌍 Environment Variables

| Variable       | Description                       | Example               |
| -------------- | --------------------------------- | --------------------- |
| `ECS_CLUSTER`  | ECS Cluster name                  | `ecs-fargate-cluster` |
| `ECS_SERVICE`  | Service list (comma separated)    | `svc-a, svc-b`        |
| `EXEC_COMMAND` | Command executed in the container | `pwd`                 |

Example:

```
ECS_CLUSTER=ecs-prod
ECS_SERVICE=orders-api, billing-api
EXEC_COMMAND=ls -al
```

---

### ▶️ Sample Lambda Request Output

```json
{
  "cluster": "ecs-prod",
  "command": "pwd",
  "results": [
    {
      "service": "orders-api",
      "task": "arn:aws:ecs:us-east-1:123456789012:task/xyz123",
      "container": "app",
      "status": "execution started"
    },
    {
      "service": "billing-api",
      "status": "failed",
      "reason": "No running tasks"
    }
  ]
}
```

---

### ✅ Requirements

| Component       | Requirement                                     |
| --------------- | ----------------------------------------------- |
| ECS Launch Type | **Fargate or EC2** with execute command enabled |
| VPC Networking  | Lambda must access ECS + SSM endpoints          |
| AWS CLI Agent   | AWS ECS Exec Session Manager supported          |


---

### 🧩 Troubleshooting

| Issue                  | Fix                                             |
| ---------------------- | ----------------------------------------------- |
| `ECS Exec not enabled` | Enable in service: **Configuration → ECS Exec** |
| `No running tasks`     | Service must have at least 1 healthy task       |
| Session start fails    | Ensure SSM agent enabled on tasks               |
