pipeline {
    agent none
    options { skipDefaultCheckout(true) }
    stages {
        stage('Java and Gradle') {
            agent { label 'gradle' }
            steps {
                sh '''
                    set -eu
                    test -n "$LAB_TEAM"
                    CHECK_JOB_ENV=true gradle --offline --no-daemon -p /opt/sample test --rerun-tasks
                '''
            }
        }
        stage('Python') {
            agent { label 'python' }
            steps {
                sh '''python3 -c 'import os; print(os.environ["LAB_STAGE"])' '''
            }
        }
    }
}
