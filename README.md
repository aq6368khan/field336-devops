# Field Supply • CSC336
Three Python services run as separate Gunicorn processes. Store reads Catalog and Orders, and Orders checks Catalog prices before committing to PostgreSQL. No client-supplied price is accepted.

## Reproduce locally
Use a dedicated Docker project with Compose v2. In a Bash shell with Python, Chrome and Docker:

```bash
export POSTGRES_PASSWORD=$(openssl rand -hex 20)
export GRAFANA_PASSWORD=$(openssl rand -hex 20)
docker compose -f compose.yaml -f monitor.yaml up -d --build
python3 -m venv .venv
source .venv/bin/activate
pip install selenium pytest locust
curl --retry 10 --retry-all-errors -fsS http://127.0.0.1:18336/
python -m pytest test_ui.py --junitxml=ui.xml
python load.py
python -m pytest test_monitor.py
```

Open http://127.0.0.1:13000/d/field336/field for the dashboard. Local Compose exposes service panels only. Pod panels require the Kubernetes installation. Use Docker Compose down with the same two files and -v to discard disposable test data.

## Jenkins and Minikube
Use an isolated Linux host with Docker, Java 21, Python, Chrome, kubectl, Helm 3 and Minikube. Run Jenkins as the lab user with the virtual environment on PATH and Docker access. Install Pipeline, Git, GitHub, Docker Pipeline, JUnit, Credentials Binding, Timestamper and Pipeline Stage View. Select Pipeline from SCM, main, Jenkinsfile. Configure a GitHub JSON push webhook terminating at the Jenkins /github-webhook/ endpoint through a signature-checking relay. Restrict access to GitHub webhook senders. Keep Jenkins private.

```bash
minikube start --driver=docker --cpus=2 --memory=4600 --addons=metrics-server
```

The SSH_PUBLISH branch uses publisher.ps1 on the Docker Desktop machine. From its parent directory use work/host, work/known and work/labkey for the instance address, pinned host file and temporary SSH key. Run publisher.ps1 with the trusted short commit ID when Jenkins creates ready. It checks the archive hash, pushes all images and acknowledges the revision. For unattended publishing use SSH_PUBLISH=false with a dedicated Jenkins username/token credential named dockerhub. Update HUB and kubernetes.yaml together if using another registry account.

For a longer experiment set CLEANUP=false. On the host use the field336 namespace, save the evidence before teardown and run the experiments in this order:

```bash
kubectl config set-context --current --namespace=field336
mkdir -p ~/evidence
# Experiment scripts expect this repository at ~/shop and Locust in ~/venv.
bash experiment.sh > ~/evidence/scaling.log
bash resilience.sh > ~/evidence/recovery.log
bash persist.sh > ~/evidence/persistence.log
```

The resilience script forces deletion of one lab storefront pod and rolls the store to v2. The persistence script restarts only the lab database. Run only on a disposable cluster. After collecting results, bash cleanup.sh removes this dedicated namespace, volume and test data. Delete the dedicated Minikube profile and terminate the lab instance separately.

## Recorded releases
- v1 is the original per-request database implementation. v2 adds reuse.
- f27e714 is the Jenkins release for all three services.
- b47812f is the separately tested orders fix for transient database connection failures.
- The Grafana dashboard uses data source UID field. The Helm values and Prometheus scrape configuration are included.

