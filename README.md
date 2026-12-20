# Should we move these VMs? A cloud migration cost check in DKK

**Hvad koster det at flytte virtuelle servere fra Azure til en dansk udbyder?** Brug egne tal for drift, flyttearbejde og parallel drift. Beregningen kører lokalt og viser, hvornår en flytning kan tjene sig hjem. Alle beløb i eksemplet er opdigtede og angivet i kroner ekskl. moms.

Compare keeping a workload in place with moving it. The calculator reads a local CSV and reports both totals and the first break-even month. It uses Python 3.9+ with no dependencies, network access or cloud credentials.

## Try the example

Run these commands from the directory containing the files.

```sh
python3 compare.py example.csv --months 12 --overlap 1
python3 -m unittest
```

The **fictional** current setup costs DKK 12,000 per month. The candidate costs DKK 8,000 per month starting on day one. Allow DKK 24,000 for migration work and one more full month of the old service. The first year costs DKK 144,000 to stay and DKK 132,000 to move. The cumulative totals first tie in month 9.

What happens if the new contract leaves more on-call work to your team? Edit the candidate's monthly support amount in a copy of [example.csv](example.csv). These examples use DKK 500 per extra hour.

| Extra hours per month | Candidate support, DKK/month | Year 1 stay minus move, DKK | Break-even month |
|---:|---:|---:|---:|
| 0 | 1,800 | +12,000 | 9 |
| 2 | 2,800 | 0 | 12 |
| 4 | 3,800 | −12,000 | 18 |

## Use your own workload

1. Make a private copy of the CSV outside this repository. Keep bills, identifiers and negotiated prices out of commits and issues.
2. Keep the header. Add one uniquely named row per item. Use **DKK excluding VAT**, net of discounts, with a decimal point and up to two decimals. Enter `1200.50` for twelve hundred kroner and fifty øre. Use `0` only for confirmed zero costs. The program rejects blank amounts.
3. Match service scope, including backup retention and who handles recovery. Put monthly amounts in the two monthly columns. Put data transfer for the move, setup, testing and other one-time charges in `move_dkk_once`.
4. Choose the number of full months both services run. For partial overlap or a remaining commitment, use `--overlap 0` and enter the actual extra cost once in the move column. Avoid counting the same bill twice.

## How to read the result

For each elapsed month count `m`, staying costs `m × current`. Moving costs `m × candidate + once + min(m, overlap) × current`. The program calculates in integer øre. A positive **stay minus move** favours moving. Break-even is the first whole month when moving costs no more in total. It can fall beyond the selected period.

The model holds monthly rates constant. Recalculate for changes in usage, discounts or staffing. For changing monthly commitments or a staged migration, build a month-by-month schedule before deciding.

This example was drafted with AI assistance for Skadi, a hosting provider. Skadi’s [Danish assessment page](https://www.skadi.eu/assessment?lang=da&utm_source=github&utm_medium=referral&utm_campaign=azure_cost_pilot) describes the workload details to gather for a provider comparison. The sample contains no vendor prices or customer results.
