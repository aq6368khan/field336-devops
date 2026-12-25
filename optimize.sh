cd ~/evidence
export SHOP_URL=http://192.168.49.2:30800
~/venv/bin/locust -f ~/shop/locustfile.py --headless --host "$SHOP_URL" -u 12 -r 2 -t 35s --csv optimized --only-summary >optimized.log 2>&1 &
pid=$!
while kill -0 $pid 2>/dev/null; do date -u; kubectl get hpa store; kubectl top pod -l app=store; sleep 8; done
wait $pid
curl -i -s "$SHOP_URL" | grep -iE 'X-Field|result'
