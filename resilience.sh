set -eu
cd ~/evidence
url=http://$(minikube ip):30800/
probe(){
 while ! test -f finish; do
    printf '%s ' "$(date -u +%T.%3N)"
    curl -sS -m 4 -o /dev/null -w '%{http_code}\n' "$url" || true
    sleep .35
 done
}
rm -f finish
probe > recovery-http.txt &
p=$!
trap 'touch finish' EXIT
kubectl get pod -l app=store -o wide
victim=$(kubectl get po -l app=store -o jsonpath='{.items[0].metadata.name}')
date -u
kubectl delete pod "$victim" --grace-period=0 --force
sleep 2
kubectl get pods -l app=store
kubectl wait --for=condition=Ready pod -l app=store --timeout=90s
date -u
kubectl get pod -l app=store
curl -fsS "$url" | tail -1
touch finish
wait $p
rm -f finish
probe > rolling-http.txt &
p=$!
kubectl set image deployment/store store=ahmadhanifdhub/field336-store:v2
kubectl rollout status deploy/store --timeout=180s
kubectl get pods -l app=store -o custom-columns=NAME:.metadata.name,IMAGE:.spec.containers[0].image
curl -fsS "$url" | tail -1
touch finish
wait $p
