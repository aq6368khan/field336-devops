import unittest,os
from app import app,quantity,total,summary
class Tests(unittest.TestCase):
    def test_service(self):
        c=app.test_client()
        self.assertEqual(c.get('/health').data,b'ok')
        role=os.environ['ROLE']
        if role=='catalog': self.assertEqual(c.get('/product').json['price'],350)
        if role=='store': self.assertEqual(c.post('/',data={'qty':0}).status_code,400)
        if role=='orders': self.assertEqual(c.post('/orders',json={'qty':11}).status_code,400)
    def test_bounds(self):
        self.assertEqual([quantity(i) for i in [0,1,10,11,True]],[False,True,True,False,False])
    def test_price(self): self.assertEqual(total(3,350),1050)
    def test_summary(self): self.assertEqual(summary(3),'3 orders recorded')
if __name__=='__main__': unittest.main(verbosity=2)
