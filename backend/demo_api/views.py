"""DEMO endpoints only. No real payments, personal accounts or production permissions."""
import json, re, uuid, datetime
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .db import connect, fetch_all, fetch_one

def reply(data,status=200): return JsonResponse(data,safe=not isinstance(data,list),status=status)
def error(message,status=400,code=None): return reply({'error':{'code':code or 'demo_invalid','message':message}},status)
def payload(request):
    try:return json.loads(request.body or b'{}')
    except (ValueError,UnicodeDecodeError):return {}
def method(request,allowed): return request.method in allowed

def health(request): return reply({'status':'ok','mode':'client_demo','backend':'Django','payments':'simulated'})
def categories(request): return reply({'items':['Rings','Earrings','Necklaces','Bracelets','Men’s jewellery','KISS Collection']})
def currencies(request):return reply({'base':'GBP','rates':{'GBP':1,'EUR':1.17,'USD':1.31,'NOK':13.7},'updated':'Illustrative rates only — not live'})
def offers(request):return reply({'stacking_mode':'best_of','demo_offer':{'code':'WELCOME10','percent':10},'other_offers_disabled':True})
def products(request):
    sql='SELECT * FROM products WHERE 1=1'; params=[]
    q=request.GET.get('q','').strip()[:60]
    cat=request.GET.get('category','').strip()
    if q:sql+=' AND (LOWER(name) LIKE ? OR LOWER(description) LIKE ?)';params.extend(['%'+q.lower()+'%']*2)
    if cat and cat.lower() not in ('all jewellery','all'):
        if cat.lower()=='kiss collection':sql+=' AND LOWER(collection_name)=?';params.append(cat.lower())
        else:sql+=' AND LOWER(category)=?';params.append(cat.lower())
    sort=request.GET.get('sort','featured')
    sql+=' ORDER BY '+{'price_low':'price_gbp ASC','price_high':'price_gbp DESC','name':'name ASC','newest':'id DESC'}.get(sort,'featured DESC,id ASC')
    rows=fetch_all(sql,params)
    for p in rows:p['allow_mto']=bool(p['allow_mto']);p['featured']=bool(p['featured'])
    return reply({'items':rows,'count':len(rows),'mode':'demo'})
def product(request,slug):
    row=fetch_one('SELECT * FROM products WHERE slug=?',(slug,))
    return reply(row) if row else error('Product not found',404,'not_found')
def pricing(lines,code=''):
    subtotal=0; normalized=[]
    with connect() as db:
        for item in lines:
            p=db.execute('SELECT * FROM products WHERE id=?',(item.get('product_id'),)).fetchone()
            if not p: raise ValueError('A selected product was not found')
            qty=max(1,min(5,int(item.get('qty',1))))
            subtotal+=p['price_gbp']*qty
            normalized.append(dict(product_id=p['id'],name=p['name'],qty=qty,unit_gbp=p['price_gbp'],metal=str(item.get('metal',p['metal']))[:80],ring_size=str(item.get('ring_size',''))[:20],diamond_origin=str(item.get('diamond_origin','Lab-grown'))[:40],stock=p['stock'],allow_mto=bool(p['allow_mto'])))
    # best_of only, and no stacking; published GBP variant prices are authoritative.
    discount=round(subtotal*.1) if code.strip().upper()=='WELCOME10' else 0
    return {'items':normalized,'subtotal_gbp':subtotal,'discount_gbp':discount,'vat_gbp':0,'total_gbp':subtotal-discount,'currency':'GBP','vat_label':'','code_applied':'WELCOME10' if discount else ''}
@csrf_exempt
def quote(request):
    if not method(request,['POST']):return error('POST required',405)
    data=payload(request)
    try:return reply(pricing(data.get('items',[]),data.get('promo_code','')))
    except (ValueError,TypeError) as e:return error(str(e))
@csrf_exempt
def demo_order(request):
    if not method(request,['POST']):return error('POST required',405)
    data=payload(request);email=str(data.get('email','')).strip().lower();name=str(data.get('name','')).strip()
    if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',email):return error('Valid email required')
    if len(name)<2:return error('Full name required')
    if data.get('country','UK') not in ('UK','France','Germany','Norway','United States','Italy','Spain'):return error('Country not in demo shipping whitelist',422,'shipping_unavailable')
    try:summary=pricing(data.get('items',[]),data.get('promo_code',''))
    except (TypeError,ValueError) as e:return error(str(e))
    if not summary['items']:return error('Cart is empty')
    number='DET-DEMO-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d')+'-'+uuid.uuid4().hex[:6].upper()
    with connect() as db:
        db.execute('BEGIN IMMEDIATE')
        items=[];mto=False
        for line in summary['items']:
            p=db.execute('SELECT stock,allow_mto FROM products WHERE id=?',(line['product_id'],)).fetchone()
            if p['stock']>=line['qty']:
                line['reserved_qty']=line['qty']
                db.execute('UPDATE products SET stock=stock-? WHERE id=?',(line['qty'],line['product_id']))
            elif p['allow_mto']:
                mto=True
                line['reserved_qty']=0
            else:db.rollback();return error('Product out of stock',409,'out_of_stock')
            items.append(line)
        mode='made_to_order' if mto else 'in_stock'
        stage='Diamond sourcing' if mto else 'Final QC'
        cur=db.execute('INSERT INTO orders(order_number,customer_name,email,phone,address,city,postcode,country,subtotal_gbp,total_gbp,fulfillment_mode,stage) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',
        (number,name,email,str(data.get('phone',''))[:30],str(data.get('address',''))[:200],str(data.get('city',''))[:80],str(data.get('postcode',''))[:24],data.get('country','UK'),summary['subtotal_gbp'],summary['total_gbp'],mode,stage))
        oid=cur.lastrowid
        for item in items:db.execute('INSERT INTO order_items(order_id,product_id,name,qty,unit_gbp,metal,ring_size,diamond_origin,reserved_qty) VALUES(?,?,?,?,?,?,?,?,?)',
          (oid,item['product_id'],item['name'],item['qty'],item['unit_gbp'],item['metal'],item['ring_size'],item['diamond_origin'],item['reserved_qty']))
        db.execute('INSERT INTO activity(event,detail) VALUES(?,?)',('demo_order_created',number))
        db.commit()
    return reply({'order_id':oid,'order_number':number,'status':'confirmed','payment_status':'demo_paid','fulfillment_mode':mode,'estimated_delivery':'10 days' if mode=='in_stock' else '21–28 days','total_gbp':summary['total_gbp'],'notice':'SIMULATION: no charge was made; not a real purchase'},201)
@csrf_exempt
def bank_transfer(request):return error('Bank transfers are disabled in this demonstration',503,'bank_transfer_unavailable')
@csrf_exempt
def enquiries(request):
    if request.method=='GET':return reply({'items':fetch_all('SELECT * FROM enquiries ORDER BY id DESC')})
    data=payload(request)
    for f in ['full_name','email','message']:
        if not str(data.get(f,'')).strip():return error(f+' required')
    with connect() as db:
        cur=db.execute('INSERT INTO enquiries(type,full_name,email,message,interest) VALUES(?,?,?,?,?)',(str(data.get('type','concierge'))[:60],str(data['full_name'])[:120],str(data['email'])[:160],str(data['message'])[:2000],str(data.get('interest',''))[:120]))
        return reply({'id':cur.lastrowid,'status':'received','notice':'Demo request stored locally; no email is sent'},201)
@csrf_exempt
def newsletter(request):
    data=payload(request);email=str(data.get('email','')).strip().lower()
    if '@' not in email:return error('Email required')
    with connect() as db:db.execute('INSERT OR IGNORE INTO newsletter(email) VALUES(?)',(email,))
    return reply({'success':True,'notice':'Demo subscription saved locally'})
def order_details(row):
    row['items']=fetch_all('SELECT name,qty,unit_gbp,metal,ring_size,diamond_origin FROM order_items WHERE order_id=?',(row['id'],))
    return row
def my_orders(request):
    email=request.GET.get('email','').strip().lower()
    if not email:return reply({'items':[]})
    rows=fetch_all('SELECT * FROM orders WHERE email=? ORDER BY id DESC',(email,))
    return reply({'items':[order_details(r) for r in rows]})
@csrf_exempt
def cancel_order(request,order_id):
    if request.method!='POST':return error('POST required',405)
    email=payload(request).get('email','').strip().lower()
    with connect() as db:
        db.execute('BEGIN IMMEDIATE')
        order=db.execute('SELECT * FROM orders WHERE id=? AND email=?',(order_id,email)).fetchone()
        if not order:return error('Order not found',404,'not_found')
        if order['status']=='cancelled':return error('Already cancelled',409)
        if order['status'] in ('dispatched','delivered'):return error('Cannot cancel after dispatch',422,'cannot_cancel_after_dispatch')
        if order['fulfillment_mode']=='made_to_order' and order['stage'] in ('Casting','Finishing','Quality control','UK Hallmarking','Packaging'):
            return error('Casting started — admin review is required',422,'admin_review_required')
        db.execute("UPDATE orders SET status='cancelled',stage='Cancelled' WHERE id=?",(order_id,))
        for i in db.execute('SELECT product_id,reserved_qty FROM order_items WHERE order_id=?',(order_id,)).fetchall():
            if i['reserved_qty']:
                db.execute('UPDATE products SET stock=stock+? WHERE id=?',(i['reserved_qty'],i['product_id']))
        db.commit()
        return reply({'status':'cancelled','refund':'Simulated £0 fee; no real refund because there was no real payment'})
@csrf_exempt
def support(request):
    d=payload(request)
    if not d.get('email') or not d.get('subject'):return error('Email and subject are required')
    with connect() as db:
        c=db.execute('INSERT INTO support_tickets(order_id,email,subject,message) VALUES(?,?,?,?)',(d.get('order_id'),d['email'],str(d['subject'])[:180],str(d.get('message',''))[:2000]))
        return reply({'id':c.lastrowid,'status':'open'},201)
# Admin demo: intentionally no production-grade authentication. Only use with SAMPLE DATA on localhost.
def admin_summary(request):
    return reply({'products':fetch_one('SELECT COUNT(*) n FROM products')['n'],'orders':fetch_one('SELECT COUNT(*) n FROM orders')['n'],'revenue_gbp':fetch_one("SELECT COALESCE(SUM(total_gbp),0) n FROM orders WHERE status!='cancelled'")['n'],'production':fetch_one("SELECT COUNT(*) n FROM orders WHERE status IN ('in_production','confirmed')")['n'],'inquiries':fetch_one('SELECT COUNT(*) n FROM enquiries')['n'],'customers':fetch_one('SELECT COUNT(DISTINCT email) n FROM orders')['n'],'mode':'DEMO ONLY'})
def admin_orders(request):return reply({'items':[order_details(r) for r in fetch_all('SELECT * FROM orders ORDER BY id DESC')]})
@csrf_exempt
def admin_order(request,order_id):
    if request.method=='GET':
        o=fetch_one('SELECT * FROM orders WHERE id=?',(order_id,));return reply(order_details(o)) if o else error('Not found',404)
    if request.method!='PATCH':return error('PATCH required',405)
    d=payload(request);stages=['Diamond sourcing','CAD','Casting','Finishing','Quality control','UK Hallmarking','Packaging','Dispatch','Delivered','Final QC']
    stage=d.get('stage')
    if stage not in stages:return error('Unsupported production stage')
    new_status='delivered' if stage=='Delivered' else 'dispatched' if stage=='Dispatch' else 'in_production'
    with connect() as db:
        db.execute('UPDATE orders SET stage=?,status=? WHERE id=?',(stage,new_status,order_id))
        db.execute('INSERT INTO activity(event,detail) VALUES(?,?)',('demo_production_update',f'{order_id} → {stage}'))
    return reply({'id':int(order_id),'stage':stage,'status':new_status,'notice':'Demo status changed'})
@csrf_exempt
def admin_products(request):
    if request.method=='GET':return products(request)
    if request.method!='POST':return error('POST required',405)
    d=payload(request)
    required=['name','slug','category','price_gbp']
    if not all(d.get(k) for k in required):return error('Name, slug, category and price required')
    if not re.fullmatch('[a-z0-9-]{3,80}',d['slug']):return error('Invalid slug')
    with connect() as db:
        try:
            c=db.execute('INSERT INTO products(slug,name,category,collection_name,price_gbp,description,kind,image,stock,allow_mto,diamond,metal,badge,featured) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
             (d['slug'],d['name'],d['category'],d.get('collection','Signature'),int(d['price_gbp']),d.get('description',''),d.get('kind','ring'),d.get('image','/images/kiss-oval-ring.svg'),int(d.get('stock',0)),int(d.get('allow_mto',True)),d.get('diamond','Lab-grown diamond'),d.get('metal','14K yellow gold'),d.get('badge','NEW'),0))
        except Exception as e:return error('Product could not be created: '+str(e))
    return reply({'id':c.lastrowid,'created':True},201)
@csrf_exempt
def admin_product(request,product_id):
    if request.method!='PATCH':return error('PATCH required',405)
    d=payload(request);allowed=['name','price_gbp','stock','description','badge','category','metal']
    edits={k:d[k] for k in allowed if k in d}
    if not edits:return error('No editable fields')
    for k in ['price_gbp','stock']:
        if k in edits:
            try:edits[k]=int(edits[k]);assert edits[k]>=0
            except (ValueError,TypeError,AssertionError):return error(k+' must be nonnegative integer')
    with connect() as db:db.execute('UPDATE products SET '+','.join(k+'=?' for k in edits)+' WHERE id=?',list(edits.values())+[product_id])
    return reply({'id':int(product_id),'updated':True})
def admin_enquiries(request):return reply({'items':fetch_all('SELECT * FROM enquiries ORDER BY id DESC')})
def admin_events(request):return reply({'items':fetch_all('SELECT * FROM activity ORDER BY id DESC LIMIT 50')})
