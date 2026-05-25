pipeline {
    agent any
    stages {
        stage('Download') {
            steps {
                build job: 'download'
            }
        }
        stage('Train') {
            steps {
                script {
                    dir('/var/lib/jenkins/workspace/download') {
                        build job: 'train_model'
                    }
                }
            }
        }
        stage('Deploy') {
            steps {
                build job: 'deploy'
            }
        }
        stage('Health Check') {
            steps {
                build job: 'healthy'
            }
        }
    }
}
