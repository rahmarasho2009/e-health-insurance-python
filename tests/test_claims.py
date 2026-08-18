import unittest
from models.claim import Claim

class TestClaim(unittest.TestCase):
    def test_claim_creation(self):
        claim = Claim('C001', 'P001', '2025-11-02', 500.0, 'pending')
        self.assertEqual(claim.claim_id, 'C001')
        self.assertEqual(claim.amount, 500.0)
        self.assertEqual(claim.status, 'pending')

if __name__ == "__main__":
    unittest.main()
