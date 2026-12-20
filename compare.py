"""Compare two hosting scenarios locally. All calculations use integer øre."""

import argparse
import csv
import re
from pathlib import Path
from typing import NamedTuple


HEADER = ["item", "current_dkk_month", "candidate_dkk_month", "move_dkk_once"]


class Costs(NamedTuple):
    current: int
    candidate: int
    once: int

    def totals(self, months, overlap):
        """Bill both services from month one until the old service ends."""
        stay = self.current * months
        move = self.candidate * months + self.once + self.current * min(months, overlap)
        return stay, move

    def balance(self, months, overlap):
        stay, move = self.totals(months, overlap)
        return stay - move

    def with_extra_work(self, hourly_rate, hours):
        """Charge recurring work in hundredths of an hour, rounded half up to øre."""
        extra = (hourly_rate * hours + 50) // 100
        return self._replace(candidate=self.candidate + extra)

    def affordable_hours(self, months, overlap, hourly_rate):
        """Conservative monthly budget in hundredths of an hour before extra work."""
        budget = self.balance(months, overlap)
        if budget < 0:
            return None
        # Respect both the unrounded estimate and the monthly bill rounded to øre.
        # A fraction of at most 49/100 øre still rounds down to the monthly limit.
        estimated = budget * 100 // (months * hourly_rate)
        billed = ((budget // months) * 100 + 49) // hourly_rate
        return min(estimated, billed)

    def break_even(self, overlap):
        """First month in which moving costs at most as much cumulatively."""
        saving = self.current - self.candidate
        upfront = self.once + overlap * self.current
        stay, move = self.totals(1, overlap)
        if stay >= move:
            return 1
        if saving <= 0:
            return None
        return (upfront + saving - 1) // saving


def parse_amount(value, unit="DKK"):
    if not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,2})?", value):
        raise ValueError(f"enter nonnegative {unit} like 125.50 or 0, with no separators")
    kroner, _, fraction = value.partition(".")
    return 100 * int(kroner) + int(fraction.ljust(2, "0"))


def read_costs(stream):
    rows = csv.reader(stream, strict=True)
    if next(rows, None) != HEADER:
        raise ValueError("expected CSV header " + ",".join(HEADER))
    seen = set()
    totals = [0, 0, 0]
    for row in rows:
        if len(row) != len(HEADER):
            raise ValueError(f"line {rows.line_num} needs four columns")
        name = row[0].strip().casefold()
        if not name or name in seen:
            raise ValueError(f"line {rows.line_num} needs a unique item name")
        seen.add(name)
        for i, value in enumerate(row[1:]):
            try:
                totals[i] += parse_amount(value.strip())
            except ValueError as exc:
                raise ValueError(f"line {rows.line_num}, {HEADER[i+1]} — {exc}") from exc
    if not seen:
        raise ValueError("add at least one cost item")
    return Costs(*totals)


def money(ore):
    sign = "-" if ore < 0 else ""
    return f"{sign}{abs(ore) // 100:,}.{abs(ore) % 100:02d}"


def show_sensitivity(base, adjusted, months, overlap, rate):
    print("\nStay minus move in DKK excluding VAT")
    print(f"{'Months':>6} {'Before extra work':>20} {'After extra work':>20}  Hours budget/month")
    for period in sorted({12, months}):
        before = money(base.balance(period, overlap))
        after = money(adjusted.balance(period, overlap))
        limit = base.affordable_hours(period, overlap, rate)
        budget = "None (base loss)" if limit is None else money(limit)
        print(f"{period:>6} {before:>20} {after:>20}  {budget}")
    print("Compare your extra hours with the total monthly budget. A tie uses all savings.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="UTF-8 CSV using the example.csv header")
    parser.add_argument("--months", type=int, default=12, help="comparison period (default 12)")
    parser.add_argument("--overlap", type=int, required=True,
                        help="full months billed by both providers, including 0")
    parser.add_argument("--hourly-rate", metavar="DKK",
                        help="positive on-call rate in DKK per hour, enables a budget comparison")
    parser.add_argument("--extra-hours", metavar="HOURS", default="0",
                        help="additional monthly hours after moving, e.g. 2.50 (default 0)")
    args = parser.parse_args(argv)
    if args.months < 1 or args.overlap < 0:
        parser.error("months must be positive and overlap must be zero or more")
    try:
        rate = parse_amount(args.hourly_rate) if args.hourly_rate is not None else None
        hours = parse_amount(args.extra_hours, "hours")
        if rate == 0 or (hours and rate is None):
            parser.error("provide a positive --hourly-rate to price additional work")
        with args.file.open(encoding="utf-8-sig", newline="") as stream:
            base = read_costs(stream)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))

    costs = base.with_extra_work(rate, hours) if rate else base
    stay, move = costs.totals(args.months, args.overlap)
    paid_overlap = min(args.months, args.overlap) * costs.current
    print(f"DKK excluding VAT over {args.months} months")
    if rate:
        print(f"Additional on-call work        {money(hours)} h/month × {money(rate)} DKK/h")
        print(f"Included in candidate/month    {money(costs.candidate - base.candidate)}")
    print(f"Monthly current / candidate    {money(costs.current)} / {money(costs.candidate)}")
    print(f"One-off migration costs        {money(costs.once)}")
    print(f"Old service during overlap     {money(paid_overlap)}")
    print(f"Stay total                     {money(stay)}")
    print(f"Move total                     {money(move)}")
    print(f"Stay minus move                {money(stay - move)}")
    if stay == move:
        print("Equal total costs over this period.")
    else:
        print("Lower cost over this period:", "stay" if stay < move else "move")
    month = costs.break_even(args.overlap)
    if month is None:
        print("Moving never breaks even under these assumptions.")
    elif costs.current == costs.candidate:
        print("The scenarios cost the same every month.")
    else:
        print(f"First break-even month         {month}")
    if rate:
        show_sensitivity(base, costs, args.months, args.overlap, rate)


if __name__ == "__main__":
    main()
