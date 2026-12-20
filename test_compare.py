import io
import unittest
from pathlib import Path

from compare import Costs, HEADER, money, read_costs


class CompareTests(unittest.TestCase):
    def test_example(self):
        with Path(__file__).with_name("example.csv").open(newline="") as stream:
            costs = read_costs(stream)
        self.assertEqual(costs.totals(12, 1), (14400000, 13200000))
        self.assertEqual(costs.break_even(1), 9)
        self.assertEqual(costs.break_even(0), 6)

    def test_more_on_call_work(self):
        costs = Costs(1200000, 1000000, 2400000)
        self.assertEqual(costs.totals(12, 1), (14400000, 15600000))
        self.assertEqual(costs.break_even(1), 18)

    def test_old_service_only_charged_inside_period(self):
        self.assertEqual(Costs(100, 50, 25).totals(2, 4), (200, 325))

    def test_rounding_and_ties(self):
        self.assertEqual(Costs(5, 2, 7).break_even(0), 3)
        self.assertEqual(Costs(5, 0, 0).break_even(3), 1)
        self.assertEqual(Costs(5, 5, 0).break_even(0), 1)
        self.assertIsNone(Costs(5, 5, 1).break_even(0))
        self.assertIsNone(Costs(5, 6, 0).break_even(0))

    def test_ore(self):
        stream = io.StringIO(",".join(HEADER) + '\n"VM, Linux",0.01,2.1,1000\n')
        self.assertEqual(read_costs(stream), (1, 210, 100000))
        self.assertEqual(money(-1), "-0.01")

    def test_reject_incomplete_or_ambiguous_data(self):
        for rows in ("", "VM,,9,0", "VM,-1,9,0", "VM,1.005,9,0", "VM,NaN,9,0",
                     "VM,1,000,9,0", "VM,1,9,0\nvm,1,9,0", ",1,9,0"):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                read_costs(io.StringIO(",".join(HEADER) + "\n" + rows))


if __name__ == "__main__":
    unittest.main()
