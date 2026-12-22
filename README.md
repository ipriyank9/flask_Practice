# Student Registration System

A Flask-based web application to manage student records using MongoDB. Users can add, view, update, and delete student information.

This project demonstrates an end-to-end CI/CD pipeline using Docker, GitHub Actions, Amazon ECR, Amazon EC2, and AWS Systems Manager (SSM).

## Features

- List all students on the home page.
- Add, update, and delete student records.
- MongoDB database integration using Flask-PyMongo.
- Health endpoint to verify application and database connectivity.
- Docker containerization.
- Automated tests using Pytest.
- Automated build, image publishing, and EC2 deployment.
- Success and failure email notifications.

## Tech Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Database | MongoDB |
| Database Integration | Flask-PyMongo |
| Frontend | HTML, Jinja2, Bootstrap 5 |
| Testing | Pytest |
| Containerization | Docker |
| CI/CD | GitHub Actions |
| Container Registry | Amazon ECR |
| Cloud Hosting | Amazon EC2 |
| Remote Deployment | AWS Systems Manager |
| Authentication | AWS IAM and GitHub OIDC |

## Prerequisites

- Python 3.12 or later
- MongoDB
- Git
- Docker Desktop (for containerized execution)
- AWS account (for cloud deployment)

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/ipriyank9/flask_Practice.git
cd flask_Practice
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**
```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

```env
MONGO_URI=mongodb://localhost:27017/student_db
SECRET_KEY=replace-with-a-secure-secret
```

Never commit your actual `.env` file or secrets to GitHub.

### 5. Start MongoDB

Make sure MongoDB is running and accessible at the connection URI configured in `.env`.

### 6. Run the application

```bash
python app.py
```

Open http://localhost:5000/.

## Health Check

The application provides a `GET /health` endpoint. It checks MongoDB connectivity by executing a MongoDB ping command.

**Successful response (HTTP 200):**

```json
{
  "status": "healthy",
  "mongodb": "connected"
}
```

**Failure response (HTTP 503):**

```json
{
  "status": "unhealthy",
  "mongodb": "disconnected"
}
```

Test locally:

```bash
curl http://localhost:5000/health
```

## Running Tests

Run the test suite:

```bash
python -m pytest -v
```

The current test suite contains 9 tests covering:

- Home page rendering.
- Adding a student.
- Updating a student.
- Deleting a student.
- MongoDB health check.
- Invalid student ID handling for update and delete.
- Non-existent student handling for update and delete.

GitHub Actions runs the tests before Docker build and deployment. A test failure stops the pipeline before the image build, ECR push, and EC2 deployment stages.

## Docker Setup

### 1. Build the Docker image

```bash
docker build -t flask-student-app:v1 .
```

### 2. Create a Docker network

```bash
docker network create student-network
```

### 3. Start MongoDB

```bash
docker run -d --name student-mongo --network student-network -e MONGO_INITDB_DATABASE=student_db -v student-mongo-data:/data/db mongo:8
```

### 4. Start the Flask application

```bash
docker run -d --name student-web --network student-network -p 5000:5000 --restart unless-stopped -e MONGO_URI=mongodb://student-mongo:27017/student_db -e SECRET_KEY=docker-dev-secret-key flask-student-app:v1
```

The example secret above is for local development only. Use a secure secret in real deployments.

### 5. Verify containers and health

```bash
docker ps
curl http://localhost:5000/health
```

## CI/CD Pipeline

The GitHub Actions workflow is located at `.github/workflows/ci-cd.yml`.

### Triggers

- Automatically runs on pushes to the `main` branch.
- Supports manual execution through `workflow_dispatch`.

### Pipeline stages

1. **Checkout:** Retrieves source code from GitHub.
2. **Test environment:** Sets up Python 3.12 and a MongoDB 8 service container.
3. **Install dependencies:** Installs packages from `requirements.txt`.
4. **Run tests:** Executes `python -m pytest -v`.
5. **Validate AWS configuration:** Checks the configured AWS role ARN.
6. **AWS authentication:** Uses GitHub Actions OIDC to assume an IAM role without long-lived AWS access keys.
7. **ECR login:** Authenticates to Amazon ECR.
8. **Docker build:** Builds the application image and tags it with the full Git commit SHA.
9. **ECR push:** Pushes the SHA-tagged image to Amazon ECR.
10. **EC2 deployment:** Uses AWS Systems Manager Run Command to deploy the image to EC2.
11. **Health verification:** Checks the deployed application's `/health` endpoint.
12. **Email notification:** Sends a success or failure report, including the failed stage when applicable.

### AWS deployment architecture

- **Amazon ECR:** Stores versioned Docker images.
- **Amazon EC2:** Hosts the Flask application and MongoDB containers.
- **AWS Systems Manager:** Executes deployment and health-check commands remotely.
- **IAM and OIDC:** Provide role-based authentication between GitHub Actions and AWS.
- **Docker network:** Enables communication between Flask and MongoDB.
- **MongoDB volume:** Keeps database files persistent across container restarts.

The Flask application is bound to `127.0.0.1:5000` on the EC2 host. It is not directly exposed on a public network interface.

### GitHub repository configuration

Configure these **Actions secrets** in the repository:

| Secret | Purpose |
|---|---|
| `AWS_ROLE_ARN` | IAM role assumed through GitHub OIDC |
| `SMTP_SERVER` | SMTP server address |
| `SMTP_PORT` | SMTP server port |
| `SMTP_USERNAME` | SMTP account username |
| `SMTP_PASSWORD` | SMTP authentication password |
| `NOTIFICATION_EMAIL` | Email recipient for pipeline notifications |

Configure these **Actions variables**:

| Variable | Purpose |
|---|---|
| `AWS_REGION` | AWS deployment region |
| `ECR_REPOSITORY` | Amazon ECR repository name |
| `EC2_INSTANCE_ID` | Target EC2 instance ID |

Do not publish actual secret values, passwords, private keys, or `.env` files.

### Email notifications

The workflow sends an email after each pipeline execution.

**Success notification includes:**
- Pipeline status.
- Repository and branch.
- Commit SHA.
- ECR image tag.
- EC2 instance ID.
- GitHub Actions run URL.

**Failure notification includes:**
- Failure status.
- Failed pipeline stage.
- Repository and branch.
- Commit SHA.
- GitHub Actions run URL.

## Security

- GitHub Actions authenticates with AWS using OIDC instead of long-lived AWS access keys.
- AWS permissions are controlled through IAM roles.
- SMTP credentials and sensitive configuration are stored in GitHub Actions Secrets.
- Actual `.env` files, private keys, and passwords must not be committed.
- MongoDB communicates with Flask through the internal Docker network.
- The application is bound to localhost on the EC2 host.
- AWS Systems Manager is used for remote deployment and administration.

## Project Structure

```text
flask_Practice/
|
|-- .github/
|   |-- workflows/
|       |-- ci-cd.yml
|
|-- templates/
|   |-- base.html
|   |-- index.html
|   |-- add_student.html
|   |-- update_student.html
|
|-- CI-CD-Assignment-Evidence/
|   |-- 01-Successful-Pipeline/
|   |-- 02-Failed-Pipeline/
|   |-- 03-Success-Email/
|   |-- 04-Failure-Email/
|
|-- app.py
|-- test_app.py
|-- requirements.txt
|-- Dockerfile
|-- .dockerignore
|-- .env.example
|-- .gitignore
|-- start_flask.sh
|-- azure-pipelines.yml
|-- README.md
|-- LICENSE
```

## Assignment Evidence

Screenshots and supporting evidence are available in the [CI/CD Assignment Evidence folder](https://github.com/ipriyank9/flask_Practice/tree/main/CI-CD-Assignment-Evidence).

The folder contains evidence for:
- Successful GitHub Actions pipeline execution.
- EC2 deployment and application health verification.
- Failed pipeline execution.
- Success email notification.
- Failure email notification.

## Application Screenshots

**Home Page**

Lists all students with Edit/Delete actions.

<img width="1902" height="607" alt="Home Page" src="https://github.com/user-attachments/assets/a58a6a6d-4978-4769-8074-232e4d31e69d" />

**Add Student**

Form to add a new student.

<img width="1897" height="801" alt="Add Student" src="https://github.com/user-attachments/assets/d65d25c3-ebb5-410a-adb1-e130ad7c5878" />

**Update Student**

Form pre-filled with existing student details.

<img width="1905" height="897" alt="Update Student" src="https://github.com/user-attachments/assets/04febf01-879f-431f-ab07-abcfb993acf1" />

## License

MIT License
