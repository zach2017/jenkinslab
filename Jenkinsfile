// network-env 1.1+ injects defaults globally. Each stage checks only what it needs.
pipeline {
    agent none
    options { skipDefaultCheckout(true) }
    stages {
        stage('Java and Gradle') {
            agent { label 'gradle' }
            steps {
                requireNetworkEnv 'LAB_TEAM, LAB_STAGE, LAB_REVISION'
                sh '''
                    set -eu
                    CHECK_JOB_ENV=true gradle --offline --no-daemon -p /opt/sample test --rerun-tasks
                '''
            }
        }
        stage('Python') {
            agent { label 'python' }
            steps {
                requireNetworkEnv 'LAB_STAGE'
                sh '''python3 -c 'import os; print(os.environ["LAB_STAGE"])' '''
            }
        }
    }
}
