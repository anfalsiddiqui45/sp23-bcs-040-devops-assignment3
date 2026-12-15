# Assignment Submission Portal

Small Flask submission portal with automated tests and a Jenkins controller/agent CI setup.

## Run the portal and tests

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open `http://localhost:5000`. Run tests with `pytest`.

## Jenkins setup

1. Copy `.env.example` to `.env`. It is already set to `sp23-bcs-040`.
2. Start the local report receiver on the host: `python report_receiver.py` (it binds to `0.0.0.0:5001`).
3. Start the controller: `docker compose up -d controller`. Complete Jenkins's initial setup at `http://localhost:8080`.
4. Confirm **Manage Jenkins → Nodes** shows zero controller executors. The initialization script also sets this to zero.
5. Add an inbound agent named `sp23-bcs-040-linux`, with label `sp23-bcs-040-linux` and remote root `/home/jenkins/agent`. Put its secret in `.env` as `JENKINS_AGENT_SECRET`.
6. Create a Pipeline job named `sp23-bcs-040-assignment-pipeline`, point it at your GitHub repository, and use `Jenkinsfile`. Polling is configured in the Jenkinsfile and checks every two minutes.
7. Start the agent with `docker compose up -d --build agent`. The pipeline runs on this agent. Reports are archived in Jenkins and posted to `http://host.docker.internal:5001/report`; the receiver saves the latest at `received-reports/latest-report.json`.

The Compose file gives the containers separate CPU and memory limits, a persistent controller home, and a persistent agent workspace. Use `docker compose stop agent` to test queueing while the controller stays up, then `docker compose start agent`. Monitor resource use with `docker stats`.

## Build reports

The pipeline records pytest's JUnit XML, converts its actual test cases to `reports/test-report.json`, archives both files, and sends the JSON report even if tests fail. A failed test marks the Jenkins build failed after report generation and delivery.
