#№1. download
#!/bin/bash
python3 -m venv ./my_env
source ./my_env/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python3 download.py

#-----------------------

#№2. train_model 
#!/bin/bash
cd /var/lib/jenkins/workspace/download
source ./my_env/bin/activate
python3 train_model.py
#------------------------

#3. deploy 
#!/bin/bash
cd /var/lib/jenkins/workspace/download
source ./my_env/bin/activate
export BUILD_ID=dontKillMe
export JENKINS_NODE_COOKIE=dontKillMe
MODEL_URI=$(cat best_model.txt)
fuser -k 5003/tcp || true
nohup mlflow models serve -m $MODEL_URI --port 5003 --host 0.0.0.0 --no-conda > mlflow.log 2>&1 &е
#------------------------

#4. healthy (status service)
#!/bin/bash
sleep 5
# Пример: одна строка из df_clear.csv после кодирования (первые 8 чисел)
# Замените на свои реальные значения
curl -X POST http://127.0.0.1:5003/invocations \
  -H "Content-Type: application/json" \
  -d '{"inputs": [[0.0, 1.0, 2.0, 0.0, 1.0, 2020.0, 50000.0, 2000.0]]}'

#Pipeline - для объедения задач в последовательный конвеер
#pipeline_cars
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
