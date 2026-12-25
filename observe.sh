set -eu
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts --force-update
helm upgrade --install field prometheus-community/kube-prometheus-stack -n field336 --version 96.9.5 --wait --timeout 5m -f values.yaml
kubectl -n field336 create configmap field-dashboard --from-file=dashboard.json --dry-run=client -o yaml | kubectl apply -f -
kubectl -n field336 label cm field-dashboard grafana_dashboard=1 --overwrite
kubectl -n field336 get deploy,po,hpa,pvc
