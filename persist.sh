set -eu
cd ~/evidence
url=http://$(minikube ip):30800/
date -u
curl -fsS "$url" | tail -1
echo
kubectl get po -l app=db
kubectl rollout restart deploy/db
kubectl rollout status deploy/db --timeout=100s
kubectl get po -l app=db
kubectl get pvc orders-data
for i in $(seq 1 12); do
  curl -sS -w ' HTTP=%{http_code}\n' "$url" | tail -1
done
date -u
