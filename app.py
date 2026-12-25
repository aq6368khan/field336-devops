import os, time, threading
local=threading.local()
from flask import Flask, request, jsonify, redirect
import requests, pg8000
from prometheus_client import Counter, Histogram, generate_latest
app=Flask(__name__)
role=os.getenv('ROLE','store')
hits=Counter('shop_http','Responses',['status'])
duration=Histogram('shop_latency_seconds','Request time')
@app.before_request
def start():
    request.started=time.monotonic()
@app.after_request
def record(r):
    if request.path not in ('/metrics','/health'):
        hits.labels(str(r.status_code)).inc()
        duration.observe(time.monotonic()-request.started)
    r.headers["X-Field-Version"]="4"
    return r
@app.get('/metrics')
def metrics(): return generate_latest(),200,{'Content-Type':'text/plain; version=0.0.4'}
@app.get('/health')
def health(): return 'ok'
def fetch(service,path,**kwargs):
    r=requests.request('POST' if kwargs else 'GET','http://'+service+':8000'+path,timeout=5,**kwargs)
    r.raise_for_status()
    return r.json()
def quantity(v):
    return isinstance(v,int) and 1<=v<=10 and not isinstance(v,bool)
def total(q,price): return q*price
def summary(n): return f'{n} orders recorded'
if role=='catalog':
    @app.get('/product')
    def product(): return dict(name='Field notebook',price=350)
elif role=='orders':
    @app.route('/orders',methods=['GET','POST'])
    def orders():
        if request.method=='POST':
            q=request.json.get('qty')
            if not quantity(q): return {'error':'Invalid quantity'},400
            amount=total(q,fetch('catalog','/product')['price'])
        db=getattr(local,'db',None)
        if db is not None:
            try:
                db.cursor().execute('SELECT 1')
            except (pg8000.InterfaceError, pg8000.DatabaseError, OSError):
                local.db=None
                try: db.close()
                except Exception: pass
                db=None
        try:
            if db is None:
                for attempt in range(5):
                    try:
                        db=pg8000.connect(host='db',user='postgres',password=os.environ['POSTGRES_PASSWORD'],timeout=1)
                        break
                    except (pg8000.InterfaceError, pg8000.DatabaseError, OSError):
                        if attempt==4: raise
                        time.sleep(0.2*(attempt+1))
                db.cursor().execute('CREATE TABLE IF NOT EXISTS orders(id serial primary key, amount int)')
                db.commit()
                local.db=db
            c=db.cursor()
            if request.method=='POST':
                c.execute('INSERT INTO orders(amount) VALUES (%s)',(amount,))
            c.execute('SELECT count(*),coalesce(sum(amount),0) FROM orders')
            n,s=c.fetchone()
            db.commit()
            return dict(count=n,sales=s)
        except Exception:
            local.db=None
            if db: db.close()
            raise
else:
    @app.route('/',methods=['GET','POST'])
    def index():
        if request.method=='POST':
            q=request.form.get('qty',type=int)
            if not quantity(q): return 'Invalid quantity',400
            fetch('orders','/orders',json={'qty':q})
            return redirect('/')
        p=fetch('catalog','/product')
        o=fetch('orders','/orders')
        return f"""<title>Field Supply</title><style>body{{background:#eeeade;color:#143c35;font:20px Arial;margin:7% auto;width:660px}}article{{background:white;padding:40px;border-radius:16px}}button,input{{font:inherit;padding:14px;border:1px solid teal;border-radius:8px}}button{{background:#125b50;color:white}}h1{{font: bold 52px Georgia}}small{{letter-spacing:3px}}</style>
        <small>FIELD SUPPLY / CAMPUS STORE</small><h1>Stationery shop</h1><article>
        <h2>{p['name']}</h2><p>PKR {p['price']} each</p>
        <form method=post>Quantity <input name=qty type=number min=1 max=10 value=1 required> <button>Place order</button></form></article>
        <p id=result>{summary(o['count'])} · PKR {o['sales']} total</p>"""

