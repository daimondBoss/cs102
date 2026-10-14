import unittest

from src.lab2.rsa import is_prime, gcd, multiplicative_inverse, generate_keypair

class TestRSA(unittest.TestCase):
    def test_is_prime(self):
        self.assertTrue(is_prime(2))
        self.assertTrue(is_prime(11))
        self.assertFalse(is_prime(8))
        self.assertFalse(is_prime(1))

    def test_gcd(self):
        self.assertEqual(gcd(12, 15), 3)
        self.assertEqual(gcd(3, 7), 1)

    def test_multiplicative_inverse(self):
        self.assertEqual(multiplicative_inverse(7, 40), 23)

    def test_generate_keypair(self):
        pub, priv = generate_keypair(61, 53)
        self.assertEqual(pub[1], 3233)
        
        with self.assertRaises(ValueError):
            generate_keypair(4, 6)
        with self.assertRaises(ValueError):
            generate_keypair(7, 7)

if __name__ == "__main__":
    unittest.main()