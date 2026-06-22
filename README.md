# IT Helpdesk Ticket Management System

A Flask-based IT helpdesk web application for creating, viewing, updating, and deleting support tickets.

The project is built for a university Cloud Computing assignment. It supports local testing with SQLite first, while keeping AWS DynamoDB ready for cloud deployment.

## Current Run Mode

The app is currently ready to run locally with SQLite.

```text
DATA_BACKEND=sqlite
SQLITE_DB_PATH=data/helpdesk.db
```

This means you can test the full CRUD application without creating AWS resources yet.

When you are ready for AWS, switch to:

```text
DATA_BACKEND=dynamodb
```

## Project Structure

```text
helpdesk-ticket-system/
|-- app.py
|-- config.py
|-- requirements.txt
|-- Dockerfile
|-- .dockerignore
|-- .env
|-- .env.example
|-- README.md
|
|-- data/
|   |-- helpdesk.db
|
|-- services/
|   |-- __init__.py
|   |-- ticket_service.py
|   |-- sqlite_service.py
|   |-- dynamodb_service.py
|
|-- templates/
|   |-- base.html
|   |-- dashboard.html
|   |-- create_ticket.html
|   |-- edit_ticket.html
|   |-- ticket_details.html
|   |-- error.html
|
|-- static/
|   |-- css/
|   |   |-- style.css
|   |
|   |-- js/
|       |-- main.js
|
|-- logs/
|   |-- app.log
|
|-- screenshots/
|   |-- .gitkeep
```

## Features

- Create support tickets.
- View all tickets in a responsive dashboard table.
- View complete ticket details.
- Edit ticket title, description, category, priority, and status.
- Delete tickets with a confirmation modal.
- Dashboard cards for total, open, in progress, and closed tickets.
- Local SQLite backend for testing.
- AWS DynamoDB backend for cloud deployment.
- Input validation.
- Flash messages.
- Error handling.
- Application logging to `logs/app.log`.
- Dockerfile with Gunicorn for container deployment.

## Technology Stack

- Python 3.12
- Flask
- Jinja2
- Bootstrap 5
- CSS3
- JavaScript
- SQLite for local testing
- AWS DynamoDB for cloud database
- Boto3
- Docker
- Gunicorn

## Architecture Diagram

Local testing:

```text
User Browser
|
v
Flask Application
|
v
SQLite Database
|
v
Local Ticket Data
```

AWS deployment:

```text
User Browser
|
v
AWS EC2 Docker Container
|
v
Flask Application
|
v
AWS DynamoDB
|
v
Ticket Management Data
```

## Environment Variables

For local testing, `.env` should contain:

```text
SECRET_KEY=local-development-secret-change-before-deployment
DATA_BACKEND=sqlite
SQLITE_DB_PATH=data/helpdesk.db
AWS_REGION=us-east-1
DYNAMODB_TABLE=HelpdeskTickets
```

For AWS DynamoDB deployment, use:

```text
SECRET_KEY=replace-with-a-long-random-secret
DATA_BACKEND=dynamodb
AWS_REGION=us-east-1
DYNAMODB_TABLE=HelpdeskTickets
```

If running locally with DynamoDB, also configure:

```text
AWS_ACCESS_KEY_ID=your-access-key-id
AWS_SECRET_ACCESS_KEY=your-secret-access-key
```

Do not hardcode or commit real AWS credentials. On EC2, use an IAM role instead of access keys.

## Run Locally With SQLite

Open PowerShell in the project folder:

```powershell
cd E:\helpdesk-ticket-system
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\activate
```

If dependencies are not installed yet:

```powershell
pip install -r requirements.txt
```

Start the Flask application:

```powershell
python app.py
```

Open the app:

```text
http://127.0.0.1:5000
```

The SQLite database is created automatically at:

```text
data/helpdesk.db
```

## Stop the Local App

In the terminal running Flask, press:

```text
Ctrl + C
```

If the app was started in the background, find and stop the Python process from Task Manager or run:

```powershell
Get-Process python | Stop-Process
```

## Docker Run Locally

Build the Docker image:

```powershell
docker build -t helpdesk-ticket-system .
```

Run the container:

```powershell
docker run --env-file .env -p 5000:5000 helpdesk-ticket-system
```

Open:

```text
http://127.0.0.1:5000
```

## Local Testing Checklist

1. Set `DATA_BACKEND=sqlite` in `.env`.
2. Start the app with `python app.py`.
3. Open `http://127.0.0.1:5000`.
4. Create a ticket.
5. View the ticket on the dashboard.
6. Open the ticket details page.
7. Edit the ticket status.
8. Delete the ticket.
9. Check logs in `logs/app.log`.

## Switch From SQLite to DynamoDB

After local testing is complete, update `.env`:

```text
DATA_BACKEND=dynamodb
AWS_REGION=us-east-1
DYNAMODB_TABLE=HelpdeskTickets
```

Then create the DynamoDB table before starting the app.

## AWS DynamoDB Setup

Create the DynamoDB table:

```bash
aws dynamodb create-table \
  --table-name HelpdeskTickets \
  --attribute-definitions AttributeName=ticket_id,AttributeType=S \
  --key-schema AttributeName=ticket_id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --region us-east-1
```

Check table status:

```bash
aws dynamodb describe-table \
  --table-name HelpdeskTickets \
  --region us-east-1 \
  --query "Table.TableStatus"
```

Required DynamoDB design:

- Table name: `HelpdeskTickets`
- Partition key: `ticket_id`
- Partition key type: String
- Billing mode: On-demand

Stored ticket attributes:

- `ticket_id`
- `title`
- `description`
- `category`
- `priority`
- `status`
- `requester_name`
- `requester_email`
- `created_at`
- `updated_at`

## AWS IAM Security

Use least-privilege permissions for DynamoDB.

Example IAM policy:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:PutItem",
        "dynamodb:GetItem",
        "dynamodb:UpdateItem",
        "dynamodb:DeleteItem",
        "dynamodb:Scan"
      ],
      "Resource": "arn:aws:dynamodb:us-east-1:ACCOUNT_ID:table/HelpdeskTickets"
    }
  ]
}
```

Replace `ACCOUNT_ID` with your AWS account ID.

## AWS EC2 Deployment Steps

1. Launch an EC2 instance.
   - Recommended AMI: Amazon Linux 2023 or Ubuntu Server LTS.
   - Recommended size: `t2.micro` or `t3.micro` for demo use.

2. Configure the EC2 security group.
   - Allow SSH port `22` only from your IP.
   - Allow app port `5000` from your IP for testing.
   - For production, use HTTPS port `443` behind a reverse proxy or load balancer.

3. Attach an IAM role to EC2.
   - Grant DynamoDB permissions only for the `HelpdeskTickets` table.
   - Do not store AWS keys on EC2.

4. Install Docker on Amazon Linux 2023:

```bash
sudo dnf update -y
sudo dnf install docker -y
sudo systemctl enable docker
sudo systemctl start docker
sudo usermod -aG docker ec2-user
```

Log out and back in after adding the Docker group.

5. Copy or clone the project to EC2.

6. Create `.env` on EC2:

```bash
cat > .env <<EOF
SECRET_KEY=replace-with-a-long-random-secret
DATA_BACKEND=dynamodb
AWS_REGION=us-east-1
DYNAMODB_TABLE=HelpdeskTickets
EOF
```

7. Build and run the container:

```bash
docker build -t helpdesk-ticket-system .
docker run -d \
  --name helpdesk-ticket-system \
  --env-file .env \
  -p 5000:5000 \
  --restart unless-stopped \
  helpdesk-ticket-system
```

8. View container logs:

```bash
docker logs -f helpdesk-ticket-system
```

## Monitoring and Logging

Application logs are written to:

```text
logs/app.log
```

The app logs:

- Application startup
- Ticket creation
- Ticket updates
- Ticket deletion
- Errors and exceptions

Docker and Gunicorn logs can be viewed with:

```bash
docker logs helpdesk-ticket-system
```

For AWS monitoring:

- Use EC2 metrics in Amazon CloudWatch.
- Use DynamoDB table metrics in CloudWatch.
- Optionally ship Docker logs to CloudWatch Logs.

## Security Notes

- AWS credentials are not hardcoded.
- Environment variables are used for configuration.
- EC2 deployment should use an IAM role.
- IAM permissions should follow least privilege.
- Jinja2 autoescaping helps protect against basic XSS.
- Server-side form validation is implemented.
- EC2 security groups should restrict inbound traffic.
- Use a strong `SECRET_KEY` before deployment.

