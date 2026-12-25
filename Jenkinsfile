pipeline {
  agent any
  options { disableConcurrentBuilds(); skipDefaultCheckout(true); timestamps() }
  triggers { githubPush() }
  environment {
    HUB = 'ahmadhanifdhub'
    POSTGRES_PASSWORD = credentials('field-db')
    KUBECONFIG = '/home/ubuntu/.kube/config'
  }
  stages {
    stage('Fetch') {
      steps {
        checkout scm
        sh 'git remote -v; git status -sb; git log -1 --oneline'
        script { env.VERSION = sh(script:'git rev-parse --short HEAD',returnStdout:true).trim() }
      }
    }
    stage('Build') {
      agent { docker { image 'python:3.12-alpine'; reuseNode true } }
      steps { sh 'pip install --target .deps -r requirements.txt pytest && python -m compileall -q app.py' }
    }
    stage('Unit tests') {
      agent { docker { image 'python:3.12-alpine'; reuseNode true } }
      steps { sh 'for s in catalog orders store; do ROLE=$s PYTHONPATH=.deps python -m pytest test_unit.py --junitxml=$s.xml || exit 1; done' }
      post { always { junit '*.xml' } }
    }
    stage('Publish images') {
      steps {
        script {
          docker.withRegistry('https://index.docker.io/v1/', 'dockerhub') {
            for (s in ['catalog','orders','store']) {
              docker.build("$HUB/field336-$s:$VERSION", "-f Dockerfile.$s .").push()
            }
          }
        }
      }
    }
    stage('Selenium') {
      steps {
        sh '''
          docker compose up --build -d
          curl --retry 30 --retry-all-errors -fsS http://127.0.0.1:18336/ >/dev/null
          python3 -m venv .venv
          .venv/bin/pip install selenium pytest
          .venv/bin/python -m pytest test_ui.py --junitxml=ui.xml
        '''
      }
      post { always { junit allowEmptyResults:true, testResults:'ui.xml'; archiveArtifacts artifacts:'*.png', allowEmptyArchive:true } }
    }
    stage('Minikube') {
      steps { sh '''
        kubectl create namespace field336 --dry-run=client -o yaml | kubectl apply -f -
        set +x
        kubectl -n field336 create secret generic field-db --from-literal=POSTGRES_PASSWORD="$POSTGRES_PASSWORD" --dry-run=client -o yaml | kubectl apply -f -
        set -x
        sed "s/:v1$/:$VERSION/" kubernetes.yaml | kubectl -n field336 apply -f -
        for s in db orders catalog store; do kubectl -n field336 rollout status deploy/$s --timeout=180s; done
      ''' }
    }
    stage('Observe') {
      steps { sh 'bash observe.sh' }
    }
    stage('Review') { steps { sleep time: 10, unit: 'MINUTES' } }
  }
  post {
    always {
      sh '''
        docker compose down -v --rmi local
        for s in store orders catalog; do docker image rm "$HUB/field336-$s:$VERSION" || true; done
        if kubectl get ns field336 >/dev/null 2>&1; then
          helm uninstall field -n field336 --ignore-not-found
          kubectl delete ns field336
          kubectl delete pv field336-data --ignore-not-found
        fi
      '''
      deleteDir()
    }
  }
}
