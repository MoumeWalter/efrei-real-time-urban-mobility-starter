pipeline {
    agent any

    environment {
        DOCKERHUB_CREDENTIALS = credentials('dockerhub-credentials')
        SONAR_TOKEN = credentials('sonar-token')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install dependencies') {
            steps {
                sh 'python -m pip install --upgrade pip'
                sh 'pip install -r requirements.txt'
                sh 'pip install pytest pytest-cov'
            }
        }

        stage('Run tests') {
            steps {
                sh 'python -m pytest tests -q --cov=data_pipeline --cov=backend --cov-report=xml --cov-report=term-missing'
            }
        }

        stage('SonarQube analysis') {
            steps {
                sh """
                    sonar-scanner \
                      -Dsonar.projectKey=urban-mobility \
                      -Dsonar.host.url=\${SONAR_HOST_URL} \
                      -Dsonar.token=\${SONAR_TOKEN}
                """
            }
        }

        stage('Build Docker images') {
            steps {
                sh 'docker build -f backend/Dockerfile -t ${DOCKERHUB_USER}/urban-mobility-backend:latest .'
                sh 'docker build -f frontend/Dockerfile -t ${DOCKERHUB_USER}/urban-mobility-frontend:latest .'
            }
        }

        stage('Push Docker Hub') {
            steps {
                sh 'echo ${DOCKERHUB_CREDENTIALS_PSW} | docker login -u ${DOCKERHUB_CREDENTIALS_USR} --password-stdin'
                sh 'docker push ${DOCKERHUB_USER}/urban-mobility-backend:latest'
                sh 'docker push ${DOCKERHUB_USER}/urban-mobility-frontend:latest'
            }
        }
    }

    post {
        always {
            cleanWs()
        }
    }
}
