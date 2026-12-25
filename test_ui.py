import os,re
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import StaleElementReferenceException
from selenium import webdriver
from selenium.webdriver.common.by import By
def test_checkout():
    opt=webdriver.ChromeOptions()
    for a in ['--headless','--window-size=1050,820','--disable-dev-shm-usage']: opt.add_argument(a)
    d=webdriver.Chrome(options=opt)
    try:
        d.implicitly_wait(4)
        d.get(os.getenv('SHOP_URL','http://127.0.0.1:18336'))
        def state(): return list(map(int,re.findall(r'\d+',d.find_element(By.ID,'result').text)))
        n,s=state()
        assert 'Field notebook' in d.page_source
        d.save_screenshot('before.png')
        q=d.find_element(By.NAME,'qty')
        q.clear()
        q.send_keys('2')
        d.find_element(By.TAG_NAME,'button').click()
        WebDriverWait(d,12,ignored_exceptions=(StaleElementReferenceException,)).until(lambda _: state()==[n+1,s+700])
        d.refresh()
        WebDriverWait(d,12,ignored_exceptions=(StaleElementReferenceException,)).until(lambda _: state()==[n+1,s+700])
        d.save_screenshot('after.png')
    except Exception:
        d.save_screenshot('failure.png')
        raise
    finally: d.quit()
