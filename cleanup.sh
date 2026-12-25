set -eu
test "$(kubectl config current-context)" = minikube
kubectl delete prometheus field-kube-prometheus-stac-prometheus -n field336 --ignore-not-found --timeout=90s
helm uninstall field -n field336 --ignore-not-found
kubectl delete namespace field336 --ignore-not-found
kubectl delete pv field336-data --ignore-not-found
minikube ssh -- 'sudo rm -rf /data/field336'
