import unittest
from app import response

class TestReadiness(unittest.TestCase):
    def test_alive_without_dependency(self): self.assertEqual(response('/health',False)[0],200)
    def test_readiness_blocks(self): self.assertEqual(response('/ready',False)[0],503)
    def test_readiness_recovers(self): self.assertEqual(response('/ready',True)[0],200)
    def test_transaction_fails_until_ready(self): self.assertEqual(response('/transaction',False)[0],503)
    def test_transaction_payload(self): self.assertEqual(response('/transaction',True)[1]['transaction'],'synthetic-read')
    def test_unknown_route(self): self.assertEqual(response('/bad',True)[0],404)

if __name__=='__main__': unittest.main()
