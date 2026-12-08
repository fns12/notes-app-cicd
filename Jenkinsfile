pipeline {
    agent any

    // Run the pipeline automatically when GitHub sends a push webhook
    triggers {
        githubPush()
    }

    options {
        skipDefaultCheckout()
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    environment {
        APP_IMAGE     = 'notes-app'
        TEST_IMAGE    = 'notes-selenium-tests'
        NETWORK       = 'notes-net'
        DB_CONTAINER  = 'notes-db'
        APP_CONTAINER = 'notes-app'
        DB_NAME       = 'notesdb'
        DB_USER       = 'notes'
        DB_PASSWORD   = 'notes123'
        APP_PORT      = '5000'
        EMAIL_TO      = 'fareenanoorsatti@gmail.com'
    }

    stages {

        stage('Stage 1: Code Linting') {
            steps {
                // Fetch the source code from the GitHub repository
                checkout scm
                script {
                    docker.image('python:3.12-slim').inside('-e HOME=/tmp') {
                        sh '''
                            pip install --user --quiet flake8
                            echo "===== flake8 linting results ====="
                            python -m flake8 app/ selenium-tests/ --tee --output-file=flake8-report.txt
                            echo "No linting issues found"
                        '''
                    }
                }
            }
            post {
                always {
                    archiveArtifacts artifacts: 'flake8-report.txt', allowEmptyArchive: true
                }
            }
        }

        stage('Stage 2: Code Build') {
            steps {
                script {
                    docker.image('python:3.12-slim').inside('-e HOME=/tmp') {
                        sh '''
                            python -m venv /tmp/venv
                            . /tmp/venv/bin/activate
                            pip install --quiet -r app/requirements.txt
                            python -m compileall -q app/
                            python -c "import flask, psycopg2, gunicorn; print('All dependencies resolved')"
                            echo "Build completed successfully"
                        '''
                    }
                }
            }
        }

        stage('Stage 3: Containerized Deployment') {
            steps {
                script {
                    // Create the Docker image of the web application
                    docker.build("${env.APP_IMAGE}:${env.BUILD_NUMBER}", 'app')
                }
                sh '''
                    # Remove the containers of the previous run
                    docker rm -f $APP_CONTAINER $DB_CONTAINER || true
                    docker network create $NETWORK || true

                    # Database Server in its own container
                    docker run -d --name $DB_CONTAINER --network $NETWORK \
                        -e POSTGRES_DB=$DB_NAME \
                        -e POSTGRES_USER=$DB_USER \
                        -e POSTGRES_PASSWORD=$DB_PASSWORD \
                        -v notes-db-data:/var/lib/postgresql/data \
                        postgres:16-alpine

                    # Web application in a separate container, on the same network
                    docker run -d --name $APP_CONTAINER --network $NETWORK \
                        -p $APP_PORT:5000 \
                        -e DB_HOST=$DB_CONTAINER \
                        -e DB_NAME=$DB_NAME \
                        -e DB_USER=$DB_USER \
                        -e DB_PASSWORD=$DB_PASSWORD \
                        $APP_IMAGE:$BUILD_NUMBER

                    # Verify the app is reachable on its port and connected to the database
                    for i in $(seq 1 30); do
                        if curl -fs http://localhost:$APP_PORT/health; then
                            echo ""
                            echo "Application is running on port $APP_PORT and connected to the database"
                            docker ps --filter "name=notes-"
                            exit 0
                        fi
                        echo "Waiting for the application to start ($i/30)..."
                        sleep 3
                    done
                    echo "Application did not start"
                    docker logs $APP_CONTAINER
                    exit 1
                '''
            }
        }

        stage('Stage 4: Containerized Selenium Testing') {
            steps {
                script {
                    // Separate image with the Selenium tests, Chromium and all dependencies
                    docker.build("${env.TEST_IMAGE}:${env.BUILD_NUMBER}", 'selenium-tests')
                }
                sh '''
                    rm -rf test-reports
                    mkdir -p test-reports
                    # IP address of the app container on the Docker network
                    APP_IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $APP_CONTAINER)
                    echo "Running Selenium tests against http://$APP_IP:5000"
                    docker run --rm --network $NETWORK \
                        -u $(id -u):$(id -g) \
                        -e APP_URL=http://$APP_IP:5000 \
                        -v "$WORKSPACE/test-reports:/reports" \
                        $TEST_IMAGE:$BUILD_NUMBER
                '''
            }
            post {
                always {
                    // Publish and archive the JUnit XML report
                    junit allowEmptyResults: true, testResults: 'test-reports/report.xml'
                    archiveArtifacts artifacts: 'test-reports/report.xml', allowEmptyArchive: true
                }
            }
        }
    }

    // Stage 5: Email notification, sent for both successful and failed runs
    post {
        always {
            emailext(
                to: "${env.EMAIL_TO}",
                subject: "Jenkins Build #${env.BUILD_NUMBER} - ${currentBuild.currentResult}: ${env.JOB_NAME}",
                mimeType: 'text/html',
                body: """
                    <h3>CI/CD Pipeline Completed</h3>
                    <p><b>Job:</b> ${env.JOB_NAME}</p>
                    <p><b>Build Number:</b> ${env.BUILD_NUMBER}</p>
                    <p><b>Status:</b> ${currentBuild.currentResult}</p>
                    <p><b>Build URL:</b> <a href="${env.BUILD_URL}">${env.BUILD_URL}</a></p>
                    <p>The Selenium test report (report.xml) is attached.</p>
                """,
                attachmentsPattern: 'test-reports/report.xml'
            )
        }
    }
}
