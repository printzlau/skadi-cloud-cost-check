import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from compare import Costs, HEADER, main, money, read_costs


EXAMPLE = Path(__file__).with_name("example.csv")


class CompareTests(unittest.TestCase):
    def test_example(self):
        with EXAMPLE.open(newline="") as stream:
            costs = read_costs(stream)
        self.assertEqual(costs.totals(12, 1), (14400000, 13200000))
        self.assertEqual(costs.break_even(1), 9)
        self.assertEqual(costs.break_even(0), 6)

    def test_on_call_scenarios(self):
        base = Costs(1200000, 800000, 2400000)
        for hours, balance, month in [(0, 1200000, 9), (2, 0, 12),
                                      (4, -1200000, 18), (8, -3600000, None)]:
            with self.subTest(hours=hours):
                costs = base.with_extra_work(50000, hours * 100)
                self.assertEqual(costs.balance(12, 1), balance)
                self.assertEqual(costs.break_even(1), month)
        self.assertEqual(base.affordable_hours(12, 1, 50000), 200)
        self.assertEqual(base.affordable_hours(24, 1, 50000), 500)
        self.assertEqual(base.affordable_hours(12, 2, 50000), 0)
        self.assertIsNone(base.affordable_hours(12, 3, 50000))

    def test_rate_rounding_cannot_overstate_budget(self):
        base = Costs(2, 0, 1)
        # 0.01 h at DKK 1.50 rounds to 2 øre monthly, exceeding 3 øre over 2 months.
        self.assertEqual(base.with_extra_work(150, 1).candidate, 2)
        self.assertEqual(base.with_extra_work(149, 1).candidate, 1)
        self.assertEqual(base.affordable_hours(2, 0, 150), 0)
        self.assertEqual(base.affordable_hours(2, 0, 149), 1)
        # A rounded charge of zero cannot create an allowance from a zero balance.
        self.assertEqual(Costs(2, 2, 0).affordable_hours(12, 0, 1), 0)

    def test_break_even_beyond_chosen_period(self):
        costs = Costs(10001, 10000, 9000000)
        month = costs.break_even(2)
        self.assertEqual(month, 9020002)
        self.assertEqual(costs.balance(month - 1, 2), -1)
        self.assertEqual(costs.balance(month, 2), 0)
        self.assertIsNone(Costs(100, 101, 0).break_even(0))

    def test_cli_sensitivity(self):
        out = io.StringIO()
        with redirect_stdout(out):
            main([str(EXAMPLE), "--overlap", "1", "--months", "24",
                  "--hourly-rate", "500.00", "--extra-hours", "2.50"])
        text = out.getvalue()
        self.assertIn("2.50 h/month × 500.00 DKK/h", text)
        self.assertRegex(text, r"12 +12,000\.00 +-3,000\.00 +2\.00")
        self.assertRegex(text, r"24 +60,000\.00 +30,000\.00 +5\.00")
        self.assertRegex(text, r"First break-even month +14")

    def test_cli_rate_without_hours(self):
        out = io.StringIO()
        with redirect_stdout(out):
            main([str(EXAMPLE), "--overlap", "1", "--hourly-rate", "500"])
        self.assertRegex(out.getvalue(), r"12 +12,000\.00 +12,000\.00 +2\.00")

    def test_cli_rejects_missing_or_unsuitable_rate_and_hours(self):
        for args in (["--extra-hours", "1"], ["--hourly-rate", "0"],
                     ["--hourly-rate", "-1"], ["--hourly-rate", "NaN"],
                     ["--hourly-rate", "500", "--extra-hours", "1.255"],
                     ["--hourly-rate", "500", "--extra-hours", "-1"]):
            with self.subTest(args=args), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as exc:
                    main([str(EXAMPLE), "--overlap", "1", *args])
                self.assertEqual(exc.exception.code, 2)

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
