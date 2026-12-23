import unittest
from decimal import Decimal

from solana_converter import (
    format_sol,
    lamports_to_sol,
    rent_exempt_lamports,
    sol_to_lamports,
)


class ConversionTests(unittest.TestCase):
    def test_whole_and_fractional_sol(self):
        self.assertEqual(sol_to_lamports("1"), 1_000_000_000)
        self.assertEqual(sol_to_lamports("1.5"), 1_500_000_000)
        self.assertEqual(sol_to_lamports("0.000000001"), 1)
        self.assertEqual(sol_to_lamports(2), 2_000_000_000)
        self.assertEqual(sol_to_lamports(Decimal("0.29")), 290_000_000)

    def test_no_float_rounding_surprises(self):
        # 0.29 as a float is 0.28999999999999998...; the string is exact.
        self.assertEqual(sol_to_lamports("0.29"), 290_000_000)
        with self.assertRaises(ValueError):
            sol_to_lamports(0.29)

    def test_rejects_sub_lamport_precision(self):
        with self.assertRaises(ValueError):
            sol_to_lamports("0.0000000001")

    def test_rejects_negative_and_garbage(self):
        for bad in ["-1", "abc", "", "NaN", "Infinity"]:
            with self.assertRaises(ValueError):
                sol_to_lamports(bad)

    def test_lamports_to_sol_exact(self):
        self.assertEqual(lamports_to_sol(1_500_000_000), Decimal("1.5"))
        self.assertEqual(lamports_to_sol(1), Decimal("0.000000001"))
        self.assertEqual(format_sol(2_039_280), "0.00203928")
        self.assertEqual(format_sol(0), "0")
        self.assertEqual(format_sol(1_000_000_000), "1")

    def test_round_trip(self):
        for lamports in [0, 1, 890_880, 123_456_789, 10**15]:
            self.assertEqual(sol_to_lamports(format_sol(lamports)), lamports)

    def test_lamports_validation(self):
        for bad in [-1, 1.5, "100", True]:
            with self.assertRaises(ValueError):
                lamports_to_sol(bad)


class RentTests(unittest.TestCase):
    def test_known_rent_exempt_values(self):
        # Well-known on-chain values from getMinimumBalanceForRentExemption:
        # 0-byte account (e.g. a plain wallet) and 165-byte token account.
        self.assertEqual(rent_exempt_lamports(0), 890_880)
        self.assertEqual(rent_exempt_lamports(165), 2_039_280)

    def test_formula(self):
        # (128 + 100) * 3480 * 2
        self.assertEqual(rent_exempt_lamports(100), 228 * 3480 * 2)

    def test_validation(self):
        for bad in [-1, 1.5, "165"]:
            with self.assertRaises(ValueError):
                rent_exempt_lamports(bad)


if __name__ == "__main__":
    unittest.main()
