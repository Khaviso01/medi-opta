from inventory import defaults
from optimisation import optimise
from decimal import Decimal

def test_default():
 r=optimise(defaults()); assert r['cost']==1700 and r['unmet']==0

def test_budget():
 p=defaults();p.budget=Decimal('200');r=optimise(p);assert r['cost']==200 and r['items'][1]['transfer']==200

def test_zero():
 p=defaults();p.budget=Decimal('0');assert optimise(p)['unmet']==500

def test_late():
 p=defaults();p.items[0].transfer_days=30;p.items[0].supplier_days=30;assert optimise(p)['items'][0]['unmet']==300

def test_order():
 p=defaults();p.budget=Decimal('200');a=optimise(p);p.items.reverse();b=optimise(p);assert a['unmet']==b['unmet'] and a['cost']==b['cost']
