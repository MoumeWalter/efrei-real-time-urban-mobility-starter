pipeline {
  agent any

  options { timestamps() }

  environment {
    DOCKERHUB_USER = 'wmoume237'
    IMAGE_BACKEND  = "${DOCKERHUB_USER}/urban-mobility-backend"
    IMAGE_FRONTEND = "${DOCKERHUB_USER}/urban-mobility-frontend"
    SONAR_HOST_URL = 'http://host.docker.internal:9000'
  }

  stages {
    stage('Checkout') {
      steps {
        checkout scm
        script { env.IMAGE_TAG = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim() }
      }
    }

    stage('Tests') {
      steps {
        sh '''
          docker run --rm --volumes-from jenkins -w "$WORKSPACE" python:3.12-slim sh -c "
            pip install --quiet -r requirements.txt pytest pytest-cov &&
            python -m pytest tests -q --cov=data_pipeline --cov=backend \
              --cov-report=xml:coverage.xml --cov-report=term-missing"
        '''
      }
    }

    stage('Analyse SonarQube') {
      steps {
        withCredentials([string(credentialsId: 'sonar-token', variable: 'SONAR_TOKEN')]) {
          sh '''
            docker run --rm --volumes-from jenkins \
              -e SONAR_HOST_URL="$SONAR_HOST_URL" -e SONAR_TOKEN="$SONAR_TOKEN" \
              sonarsource/sonar-scanner-cli \
              -Dsonar.projectBaseDir="$WORKSPACE" \
              -Dsonar.projectKey=urban-mobility \
              -Dsonar.sources=backend,data_pipeline \
              -Dsonar.tests=tests \
              -Dsonar.exclusions=**/__pycache__/** \
              -Dsonar.python.coverage.reportPaths=coverage.xml \
              -Dsonar.qualitygate.wait=true
          '''
        }
      }
    }

    stage('Build Docker') {
      steps {
        sh '''
          docker build -t $IMAGE_BACKEND:$IMAGE_TAG  -t $IMAGE_BACKEND:latest  -f backend/Dockerfile .
          docker build -t $IMAGE_FRONTEND:$IMAGE_TAG -t $IMAGE_FRONTEND:latest -f frontend/Dockerfile .
        '''
      }
    }

    stage('Publication Docker Hub') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'dockerhub-credentials',
                         usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
          sh '''
            echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin
            docker push $IMAGE_BACKEND:$IMAGE_TAG
            docker push $IMAGE_BACKEND:latest
            docker push $IMAGE_FRONTEND:$IMAGE_TAG
            docker push $IMAGE_FRONTEND:latest
          '''
        }
      }
      post { always { sh 'docker logout || true' } }
    }
  }
}
