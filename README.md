# Student Registration System

A Flask-based web application to manage student records using MongoDB. Users can add, view, update, and delete student information.

This project is also being configured as part of a CI/CD assignment using Docker, GitHub Actions, AWS ECR, and Amazon EC2.

---

## Features

- List all students on the home page.
- Add new student records.
- Update existing student details.
- Delete student records.
- MongoDB database integration.
- Health check endpoint to verify application and database connectivity.
- Docker containerization.

---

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
| Cloud Deployment | AWS ECR and Amazon EC2 |

---

## Prerequisites

- Python 3.12 or later
- MongoDB
- Git
- Docker Desktop (for containerized execution)

---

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

Open:

http://localhost:5000/

---

## Health Check

The application provides a health endpoint:

```http
GET /health
```

It checks MongoDB connectivity by executing a MongoDB ping command.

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

Test the endpoint:

```bash
curl http://localhost:5000/health
```

---

## Running Tests

Run the test suite using:

```bash
python -m pytest -v
```

The tests cover:

- Home page
- Adding a student
- Updating a student
- Deleting a student
- MongoDB health check

---

## Docker Setup

### 1. Build the Docker image

```bash
docker build -t flask-student-app:v1 .
```

### 2. Create a Docker network

```bash
docker network create student-network
```

### 3. Start MongoDB container

```bash
docker run -d --name student-mongo --network student-network -e MONGO_INITDB_DATABASE=student_db -v student-mongo-data:/data/db mongo:8
```

### 4. Start Flask application container

```bash
docker run -d --name student-web --network student-network -p 5000:5000 --restart unless-stopped -e MONGO_URI=mongodb://student-mongo:27017/student_db -e SECRET_KEY=docker-dev-secret-key flask-student-app:v1
```

### 5. Verify running containers

```bash
docker ps
```

### 6. Verify application health

Open:

http://localhost:5000/health

Expected response:

```json
{
  "status": "healthy",
  "mongodb": "connected"
}
```

---

## CI/CD Pipeline

The project uses GitHub Actions to automate testing, Docker image creation, and deployment to AWS.

### Pipeline stages

1. **Trigger:** Runs on pushes to `main` or manual workflow dispatch.
2. **Checkout:** Retrieves source code from GitHub.
3. **Test environment:** Sets up Python 3.12 and MongoDB 8.
4. **Dependencies:** Installs packages from `requirements.txt`.
5. **Automated testing:** Runs `pytest`.
6. **AWS authentication:** Uses GitHub Actions OIDC to assume an IAM role without long-lived AWS access keys.
7. **Build and push:** Builds the Docker image and pushes it to Amazon ECR, tagged with the Git commit SHA.
8. **Deployment:** Uses AWS Systems Manager (SSM) to deploy the image to EC2.
9. **Health verification:** Checks the `/health` endpoint and MongoDB connectivity.
10. **Notifications:** Sends email notifications for pipeline success or failure.

### AWS deployment architecture

- **Amazon ECR:** Stores versioned Docker images.
- **Amazon EC2:** Hosts the Flask application and MongoDB containers.
- **AWS Systems Manager:** Executes deployment commands remotely.
- **IAM and OIDC:** Provide role-based authentication between GitHub Actions and AWS.
- **Docker Network:** Enables communication between Flask and MongoDB.
- **MongoDB Volume:** Provides persistent database storage.

The Flask application is mapped to `127.0.0.1:5000` on the EC2 host and is not directly exposed on a public network port.

---

## Security

- GitHub Actions authenticates with AWS using OIDC instead of long-lived AWS access keys.
- AWS access is controlled through IAM roles and permissions.
- Sensitive configuration and SMTP credentials are stored in GitHub Actions Secrets.
- Do not commit `.env`, private keys, passwords, or other sensitive files to Git.
- MongoDB is accessed through the internal Docker network and is not publicly exposed.
- The application is bound to localhost on the EC2 host.
- AWS Systems Manager is used for remote deployment and administration.

---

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
## Screenshots

**Home Page**

Lists all students with Edit/Delete actions.

<img width="1902" height="607" alt="Home Page" src="https://github.com/user-attachments/assets/a58a6a6d-4978-4769-8074-232e4d31e69d" />

**Add Student**

Form to add a new student.

<img width="1897" height="801" alt="Add Student" src="https://github.com/user-attachments/assets/d65d25c3-ebb5-410a-adb1-e130ad7c5878" />

**Update Student**

Form pre-filled with existing student details.

<img width="1905" height="897" alt="Update Student" src="https://github.com/user-attachments/assets/04febf01-879f-431f-ab07-abcfb993acf1" />

---

## License

MIT License