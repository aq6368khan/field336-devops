from locust import HttpUser,task,between
class Shopper(HttpUser):
    wait_time=between(.05,.15)
    @task
    def browse(self):
        with self.client.get('/',catch_response=True) as r:
            if 'Field notebook' not in r.text: r.failure('Missing product')
