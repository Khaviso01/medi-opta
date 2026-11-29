import unittest
from main import Scenario,analyse,benchmark
class EngineTests(unittest.TestCase):
 def test_demo(self):
  r=analyse(Scenario()); self.assertEqual((r['capacity'],r['improved'],r['need'],r['transfer'],r['purchase'],r['savings']),(170,204,300,300,0,43500))
 def test_no_transfer(self): self.assertEqual(analyse(Scenario(redistribute=False))['purchase'],300)
 def test_budget(self): self.assertIsNone(analyse(Scenario(budget=0))['savings'])
 def test_stock(self): self.assertEqual(analyse(Scenario(stock=1000))['need'],0)
 def test_late(self): self.assertGreater(analyse(Scenario(transfer_days=29))['early_unmet'],0)
 def test_benchmark(self): self.assertTrue(benchmark()['rows'])
