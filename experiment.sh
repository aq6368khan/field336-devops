set -eu
cd ~/evidence
export SHOP_URL=http://192.168.49.2:30800
function sample {
 date -u
 kubectl get hpa store
 kubectl top pods -l app=store
 kubectl get pods -l app=store
}
function trial {
 ~/venv/bin/locust -f ~/shop/locustfile.py --headless --host "$SHOP_URL" -u "$2" -r 2 -t "$3" --csv "$1" --only-summary > "$1.log" 2>&1 &
 pid=$!
 while kill -0 $pid 2>/dev/null; do sample || true; sleep 10; done
 wait $pid || true
}
trial normal 1 30s
trial peak 12 120s
trial scaled 12 35s
sample
