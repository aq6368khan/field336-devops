pipeline {
  agent any
  options { disableConcurrentBuilds(); skipDefaultCheckout(true); timestamps() }
  triggers { githubPush() }
  parameters {
    booleanParam(name:'SSH_PUBLISH',defaultValue:true,description:'Use the trusted Docker Desktop publisher')
    booleanParam(name:'CLEANUP',defaultValue:true,description:'Remove dedicated lab resources after observation')
  }
  environment { HUB = 'ahmadhanifdhub' }
  stages {
    stage('Fetch') {
      steps {
        deleteDir()
        checkout scm
        sh 'git remote -v; git status -sb; git log -1 --oneline; echo "$GIT_BRANCH"'
        script { env.VERSION = sh(script:'git rev-parse --short HEAD',returnStdout:true).trim() }
      }
    }
    stage('Build') {
      steps {
        script {
          for (s in ['catalog','orders','store']) {
            docker.build("field336-$s:latest", "-f Dockerfile.$s .")
          }
        }
      }
    }
    stage('Unit tests') {
      steps {
        sh '''
          set -eu
          for s in catalog orders store; do
            docker run --rm -v "$PWD:/tests" -w /tests -u "$(id -u):$(id -g)" -e HOME=/tmp "field336-$s" sh -ec 'pip install -q --target /tmp/deps pytest && PYTHONPATH=/tmp/deps python -m pytest test_unit.py --junitxml=$ROLE.xml'
          done
        '''
      }
      post { always { junit allowEmptyResults:true, testResults:'*.xml' } }
    }
    stage('Publish images') {
      steps {
        sh 'for s in catalog orders store; do docker tag field336-$s "$HUB/field336-$s:$VERSION"; done'
        script {
          if (params.SSH_PUBLISH) {
            timeout(time: 12, unit:'MINUTES') {
              sh '''
                set -eu
                docker save "$HUB/field336-catalog:$VERSION" "$HUB/field336-orders:$VERSION" "$HUB/field336-store:$VERSION" | gzip > release.tar.gz
                echo "$VERSION" > ready
                until test -f published; do sleep 4; done
                test "$(cat published)" = "$VERSION"
              '''
            }
          } else {
            docker.withRegistry('https://index.docker.io/v1/', 'dockerhub') {
              for (s in ['catalog','orders','store']) { docker.image("$HUB/field336-$s:$VERSION").push() }
            }
          }
        }
      }
    }
    stage('Selenium') {
      steps {
        sh '''
          set +x
          export POSTGRES_PASSWORD=$(openssl rand -hex 20)
          docker compose up --no-build -d
          curl --retry 15 --retry-all-errors --retry-max-time 60 -fsS http://127.0.0.1:18336/ >/dev/null
          python3 -m pytest test_ui.py --junitxml=ui.xml
        '''
      }
      post { always { junit allowEmptyResults:true, testResults:'ui.xml'; archiveArtifacts artifacts:'*.png', allowEmptyArchive:true } }
    }
    stage('Minikube') {
      steps { sh '''
        set -eu
        kubectl create namespace field336 --dry-run=client -o yaml | kubectl apply -f -
        set +x
        kubectl -n field336 get secret field-db >/dev/null 2>&1 || kubectl -n field336 create secret generic field-db --from-literal=POSTGRES_PASSWORD="$(openssl rand -hex 20)"
        set -x
        sed "s/:v1/:$VERSION/g" kubernetes.yaml > rendered.yaml
        test "$(grep -c "field336-.*:$VERSION" rendered.yaml)" -eq 3
        kubectl -n field336 apply -f rendered.yaml
        for s in db orders catalog store; do kubectl -n field336 rollout status deploy/$s --timeout=180s; done
        curl --retry 8 --retry-all-errors --retry-max-time 60 -fsS "http://$(minikube ip):30800/" | grep 'Field notebook'
      ''' }
    }
    stage('Monitor') {
      steps { sh 'bash observe.sh' }
    }
    stage('Review') { steps { sleep time: 5, unit: 'MINUTES' } }
  }
  post {
    always {
      sh '''
        POSTGRES_PASSWORD=unused docker compose down -v --rmi local
        for s in store orders catalog; do docker image rm "$HUB/field336-$s:$VERSION" "field336-$s:latest" || true; done
        rm -f release.tar.gz ready published
      '''
    }
    success {
      script { if (params.CLEANUP) { sh 'bash cleanup.sh' } }
    }
  }
}
