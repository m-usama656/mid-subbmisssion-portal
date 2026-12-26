pipeline {
    agent any

    environment {
        IMAGE_NAME = 'mid-submission-portal'
        COMPOSE_PROJECT_NAME = 'csc418-portal'
    }

    stages {
        stage('Build') {
            steps {
                sh "docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} -t ${IMAGE_NAME}:latest ."
            }
        }

        stage('Test with Docker') {
            steps {
                sh "docker run --rm -e DATA_DIR=/tmp/pytest_data ${IMAGE_NAME}:${BUILD_NUMBER} pytest -v"
            }
        }

        stage('Test with Compose') {
            steps {
                sh "docker compose -p ${COMPOSE_PROJECT_NAME} run --rm --no-deps -e DATA_DIR=/tmp/compose_pytest ${IMAGE_NAME} pytest -v || docker compose -p ${COMPOSE_PROJECT_NAME} --profile test run --rm test"
            }
        }

        stage('Deploy') {
            steps {
                sh "docker compose -p ${COMPOSE_PROJECT_NAME} up -d --build portal"
            }
        }
    }

    post {
        always {
            sh "docker compose -p ${COMPOSE_PROJECT_NAME} down --remove-orphans || true"
        }
    }
}