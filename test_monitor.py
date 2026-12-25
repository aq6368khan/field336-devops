from selenium import webdriver
import time,urllib.request,json,os
def test_dashboard():
    url=os.getenv('PROM_URL','http://127.0.0.1:19090')
    data=json.load(urllib.request.urlopen(url+'/api/v1/targets'))['data']['activeTargets']
    print([(x['labels']['job'],x['health']) for x in data])
    assert all(any(x['labels']['job']==s and x['health']=='up' for x in data) for s in ('store','orders','catalog'))
    opt=webdriver.ChromeOptions()
    opt.add_argument('--headless')
    opt.add_argument('--window-size=1320,830')
    d=webdriver.Chrome(options=opt)
    try:
        d.get(os.getenv('GRAFANA_URL','http://127.0.0.1:13000')+'/d/field336/field?orgId=1&from=now-3m&to=now&kiosk')
        time.sleep(13)
        print(d.title,d.find_element('tag name','body').text[:350])
        d.save_screenshot('monitor.png')
        assert 'Store requests/s' in d.page_source
    finally: d.quit()
