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


def parse_amount(value):
    if not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,2})?", value):
        raise ValueError("enter nonnegative DKK like 125.50 or 0, with no separators")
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="UTF-8 CSV using the example.csv header")
    parser.add_argument("--months", type=int, default=12, help="comparison period (default 12)")
    parser.add_argument("--overlap", type=int, required=True,
                        help="full months billed by both providers, including 0")
    args = parser.parse_args()
    if args.months < 1 or args.overlap < 0:
        parser.error("months must be positive and overlap must be zero or more")
    try:
        with args.file.open(encoding="utf-8-sig", newline="") as stream:
            costs = read_costs(stream)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))

    stay, move = costs.totals(args.months, args.overlap)
    paid_overlap = min(args.months, args.overlap) * costs.current
    print(f"DKK excluding VAT over {args.months} months")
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


if __name__ == "__main__":
    main()
