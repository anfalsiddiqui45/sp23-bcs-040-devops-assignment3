pipeline {
    agent { label 'sp23-bcs-040-linux' }
    triggers { pollSCM('H/2 * * * *') }
    options { timestamps() }
    stages {
        stage('Checkout') {
            steps { checkout scm }
        }
        stage('Environment Check') {
            steps {
                echo "Job: ${env.JOB_NAME}"
                echo "Build: ${env.BUILD_NUMBER}"
                echo "Agent: ${env.NODE_NAME}"
            }
        }
        stage('Install Dependencies') {
            steps {
                sh 'python3 -m venv .venv && .venv/bin/pip install -r requirements.txt'
            }
        }
        stage('Test') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh 'mkdir -p reports && .venv/bin/pytest -q --junitxml=reports/junit.xml'
                }
            }
        }
        stage('Generate Report') {
            steps {
                sh '.venv/bin/python generate_report.py reports/junit.xml reports/test-report.json'
            }
        }
        stage('Archive Artifacts') {
            steps { archiveArtifacts artifacts: 'reports/*', fingerprint: true }
        }
        stage('Send Report') {
            steps {
                sh '.venv/bin/python -c "import json,urllib.request; data=open(\'reports/test-report.json\',\'rb\').read(); req=urllib.request.Request(\'http://host.docker.internal:5001/report\', data=data, headers={\'Content-Type\':\'application/json\'}, method=\'POST\'); print(urllib.request.urlopen(req, timeout=10).read().decode())"'
            }
        }
    }
}
