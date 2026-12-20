# Should we move these VMs? A cloud migration cost check in DKK

**Hvad koster det at flytte virtuelle servere fra Azure til en dansk udbyder?** Brug egne tal for drift, flyttearbejde og parallel drift. Beregningen kører lokalt og viser, hvornår en flytning kan tjene sig hjem. Alle beløb i eksemplet er opdigtede og angivet i kroner ekskl. moms.

**Hvor meget ekstra vagtarbejde kan besparelsen dække?** Hent [index.html](index.html), åbn filen i din browser, og vælg dansk. Ret tallene, og se, hvordan vagtarbejde og parallel drift ændrer resultatet. I eksemplet vil to ekstra timer om måneden bruge hele besparelsen det første år.

Compare keeping a workload in place with moving it. Both versions run locally without cloud credentials, external dependencies or network access.

- **Browser** — Download [index.html](index.html) and open the saved file in a browser. Choose English or Danish. Compare costs over 1–60 months, explore the cumulative cost chart, print the report or download the base costs as CSV.
- **Command line** — Use Python 3.9+ with your own CSV or the included [example.csv](example.csv). To reproduce the browser scenario, pass the period, overlap, hourly rate and extra hours separately.

## Try the example

Run these commands from the directory containing the files.

```sh
python3 compare.py example.csv --months 12 --overlap 1
python3 -m unittest
```

The **fictional** current setup costs DKK 12,000 per month. The candidate costs DKK 8,000 per month starting on day one. Allow DKK 24,000 for migration work and one more full month of the old service. The first year costs DKK 144,000 to stay and DKK 132,000 to move. The cumulative totals first tie in month 9.

## How much on-call work can the saving cover?

Imagine the new provider restores the VM, but your team has to bring the application back online. Estimate how many additional hours the team will spend each month, beyond the support already priced in the CSV. Use a rate that includes your relevant staffing costs.

```sh
python3 compare.py example.csv --overlap 1 --months 24 --hourly-rate 500 --extra-hours 2.50
```

In this scenario the extra work costs DKK 1,250 per month. Moving costs **DKK 3,000 more in year one** and **DKK 30,000 less over two years**. It first breaks even in month 14. The same choice can look very different over a longer contract.

Try other values for `--extra-hours` at DKK 500 per hour.

| Extra hours per month | Candidate support, DKK/month | Year 1 stay minus move, DKK | Break-even month |
|---:|---:|---:|---:|
| 0 | 1,800 | +12,000 | 9 |
| 2 | 2,800 | 0 | 12 |
| 4 | 3,800 | −12,000 | 18 |

Use `--hourly-rate` alone to see the total monthly hours the original saving can cover. In this example the allowance is two hours over a 12-month comparison or five hours over 24 months. The allowance includes any extra hours you entered. A zero allowance means there is no room for more work. “None” means moving already costs more before adding work.

## Use your own workload

1. Make a private copy of the CSV outside this repository. Keep bills, identifiers and negotiated prices out of commits and issues.
2. Keep the header. Add one uniquely named row per item. Use **DKK excluding VAT**, net of discounts, with a decimal point and up to two decimals. Enter `1200.50` for twelve hundred kroner and fifty øre. Use `0` only for confirmed zero costs. The program rejects blank amounts.
3. Match service scope, including backup retention and who handles recovery. Put monthly amounts in the two monthly columns. Put data transfer for the move, setup, testing and other one-time charges in `move_dkk_once`.
4. Choose the number of full months both services run. For partial overlap or a remaining commitment, use `--overlap 0` and enter the actual extra cost once in the move column. Avoid counting the same bill twice.
5. If several applications share one service, count only the charges that change when you move this workload. Check when each old invoice can actually stop. Test a slower cutover by increasing the overlap by one month.

## How to read the result

For each elapsed month count `m`, staying costs `m × current`. Moving costs `m × (candidate + extra work) + once + min(m, overlap) × current`. A positive **stay minus move** favours moving. Break-even is the first whole month when moving costs no more in total. It can fall beyond the selected period.

The CLI accepts up to two decimals for both the positive hourly rate and nonnegative hours. The extra monthly cost is hours times rate, rounded to the nearest øre with half an øre rounded up. The hours budget rounds down to hundredths of an hour and checks that monthly rounding still fits the budget.

The model holds monthly rates constant. Recalculate for changes in usage, discounts or staffing. For changing monthly commitments or a staged migration, build a month-by-month schedule before deciding.

This example was drafted with AI assistance for Skadi, a hosting provider. Skadi’s [Danish assessment page](https://www.skadi.eu/assessment?lang=da&utm_source=github&utm_medium=referral&utm_campaign=azure_cost_pilot) describes the workload details to gather for a provider comparison. The sample contains no vendor prices or customer results.
