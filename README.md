# DevOps Student Management System

A beginner-friendly Flask application for adding, listing, and deleting students. It uses SQLite for storage and demonstrates automated tests, a GitHub Actions build pipeline, Docker, Render deployment, and a health endpoint.

## Project structure

```text
devops-student-management/
├── .github/workflows/ci-cd.yml
├── static/style.css
├── templates/
├── tests/
├── app.py
├── Dockerfile
├── requirements.txt
└── README.md
```

## Run locally

Commands below use PowerShell from the project directory:

```powershell
cd D:\devops\devops-student-management
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m flask --app app run --debug
```

Open `http://127.0.0.1:5000`. The local SQLite database is created at `instance/students.db`. To check the health endpoint:

```powershell
Invoke-RestMethod http://127.0.0.1:5000/health
```

Expected response: `status: ok`.

## Run tests

From the project directory, with the virtual environment active:

```powershell
pytest -q
```

Tests use a temporary SQLite database and do not modify local application data.

## Build and run with Docker

Build the image and create a persistent named volume:

```powershell
docker build -t devops-student-management .
docker volume create student-data
docker run -d --name student-management -p 5000:10000 -v student-data:/data devops-student-management
```

Open `http://localhost:5000` or check the containerized health endpoint:

```powershell
Invoke-RestMethod http://localhost:5000/health
docker logs student-management
```

To stop and remove the container (the named volume and its SQLite data remain):

```powershell
docker stop student-management
docker rm student-management
```

To run it again, repeat the `docker run` command. To deliberately remove the stored student data too, remove the volume with `docker volume rm student-data`.

## GitHub and CI

Create an empty GitHub repository first, then replace `<your-user>` and `<your-repository>` below:

```powershell
cd D:\devops\devops-student-management
git init
git add .
git commit -m "Create DevOps student management app"
git branch -M main
git remote add origin https://github.com/<your-user>/<your-repository>.git
git push -u origin main
```

The workflow in `.github/workflows/ci-cd.yml` runs for pushes and pull requests targeting `main`. It installs Python dependencies, runs Pytest, then builds a Docker image if tests pass. It does not publish an image or deploy the application.

## Deploy on Render

1. Push this repository to GitHub.
2. In Render, choose **New → Web Service**, connect the GitHub repository, and select the `main` branch.
3. Choose **Docker** as the runtime. Render detects the `Dockerfile`; no custom build or start command is needed.
4. Create the web service. Render provides the `PORT` environment variable used by Gunicorn.
5. To retain SQLite data across deploys/restarts, add a persistent disk to the web service, mounted at `/var/data`, and set the service environment variable `STUDENT_DATABASE=/var/data/students.db`.
6. Open the Render service URL and append `/health` to verify the application responds with `{"status":"ok"}`.

SQLite is suitable for this small demonstration, but a persistent disk is required for its data to survive replacement of the service instance. Do not run multiple app instances against this SQLite file.

## Monitoring and logs

- **Health:** request `/health`; HTTP 200 with `{"status":"ok"}` means the process can query SQLite. Database failures return HTTP 503 and are logged.
- **Local logs:** the Flask development server prints startup, student add/delete, and unhandled application errors to the terminal. Stop it with `Ctrl+C`.
- **Docker logs:** use `docker logs -f student-management`; stop following with `Ctrl+C`.
- **Render logs:** open the service in the Render dashboard and select **Logs** to inspect startup and runtime errors. Render's health check can use path `/health` in the service settings.
- Application startup and process shutdown are logged. Process shutdown logging occurs when the Python process exits.

## College presentation walkthrough

1. **Git:** show the clean source tree and `.gitignore`, then run `git status`, commit a small change, and push it. Explain that Git records each version and GitHub stores the remote repository.
2. **Automated testing:** run `pytest -q`. Point out the tests for page startup, adding/displaying, deleting, input validation, and `/health`.
3. **CI with GitHub Actions:** open the **Actions** tab after pushing to `main`. Show the workflow's install → test → Docker build steps. A pull request targeting `main` also runs the checks. The workflow builds locally on the runner; it does not deploy.
4. **Docker:** show `docker build`, `docker run`, and the application in a browser. Add a student, remove the container, recreate it with the same `student-data` volume, and show that the row remains.
5. **Deployment:** connect the GitHub repository to a Render Docker web service. Show its public URL and `/health`. Render is a separate manual setup; the sample GitHub Actions workflow does not trigger a Render deployment.
6. **Monitoring:** show the `/health` JSON, `docker logs -f student-management` locally, and the Render dashboard's service logs after deployment.

Cloud deployment, GitHub actions, and a public URL only exist after you complete the corresponding account/repository setup. This project has not been pushed or deployed by these instructions.
