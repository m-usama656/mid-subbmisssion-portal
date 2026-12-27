pipeline {
    agent any

    triggers { githubPush() }

    options { disableConcurrentBuilds() }

    environment {
        PORTAL_IMAGE = "portal:${env.BUILD_NUMBER}"
    }

    stages {
        stage('Docker versions') {
            steps {
                sh 'docker version'
                sh 'docker compose version'
            }
        }

        stage('Build') {
            steps {
                sh 'rm -f results-*.xml'
                sh 'docker build -t $PORTAL_IMAGE .'
            }
        }

        stage('Test with Docker') {
            steps {
                sh '''
                    rc=0
                    docker run --name test-docker-$BUILD_NUMBER $PORTAL_IMAGE python -m pytest -v --junitxml=/tmp/results.xml || rc=$?
                    docker cp test-docker-$BUILD_NUMBER:/tmp/results.xml results-docker.xml || true
                    exit $rc
                '''
            }
        }

        stage('Test with Compose') {
            steps {
                sh '''
                    rc=0
                    docker compose run --name test-compose-$BUILD_NUMBER tests python -m pytest -v --junitxml=/tmp/results.xml || rc=$?
                    docker cp test-compose-$BUILD_NUMBER:/tmp/results.xml results-compose.xml || true
                    exit $rc
                '''
            }
        }

        stage('Deploy') {
            steps {
                sh 'docker compose up -d --no-build portal'
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub', usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
                    sh '''
                        echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin
                        docker tag $PORTAL_IMAGE $DH_USER/portal:$GIT_COMMIT
                        docker push $DH_USER/portal:$GIT_COMMIT || docker push $DH_USER/portal:$GIT_COMMIT || docker push $DH_USER/portal:$GIT_COMMIT || echo PUSH-FAILED
                        docker logout
                    '''
                }
            }
        }

        stage('Health check') {
            steps {
                sh '''
                    id=$(docker compose ps -q portal)
                    for i in $(seq 1 30); do
                        status=$(docker inspect -f '{{.State.Health.Status}}' $id)
                        if [ "$status" = "healthy" ]; then
                            docker compose exec -T portal python -c "import urllib.request; print(urllib.request.urlopen('http://localhost:5000/').status)"
                            exit 0
                        fi
                        sleep 2
                    done
                    echo "Portal did not become healthy"
                    exit 1
                '''
            }
        }
    }

    post {
        always {
            sh 'docker rm -f test-docker-$BUILD_NUMBER test-compose-$BUILD_NUMBER || true'
            junit testResults: 'results-*.xml', allowEmptyResults: true
        }
    }
}
