from inventory import defaults,calculate

def test_default():
 r=calculate(defaults()); assert r['capacity']==170 and r['improved']==204; assert r['items'][0]['transfer']==300 and r['items'][0]['savings']==43500

def test_budget():
 p=defaults();p.budget=0;r=calculate(p);assert r['savings'] is None and r['items'][0]['unmet']==300

def test_excluded():
 p=defaults();assert calculate(p)['items'][1]['usable']==800

def test_donor():
 p=defaults();p.items[0].donor=700;assert calculate(p)['items'][0]['transfer']==0

def test_expensive_transfer():
 p=defaults();p.items[0].transfer_price=200;assert calculate(p)['items'][0]['purchase']==300
