# Methodology

## Which loans count

| Group | Rule | Loans |
| --- | --- | --- |
| Source | Every accepted loan in the file | 2,260,701 |
| Resolved | Fully paid, charged off or defaulted | 1,348,099 |
| Past full term | Resolved, and issue month plus term is on or before 2018-12-31 | 676,302 |
| Open | Still owed money at the 2019-04 observation month | 907,904 |

Late loans are not counted as defaults. They are tracked in the open group.

## Why maturity matters

A loan can default in month 4 but can only be repaid on schedule in month 36 or 60. Among recent
loans, the finished ones therefore include most of the early defaults and few of the good
repayments. The default rate looks too high until the whole cohort has run its course.

Keeping only loans past their full term fixes that, but it also changes the mix. Sixty-month loans
take longer to finish and default more, and their share falls from 24.1% to 8.2%.
`mart_maturity_decomposition` separates the two effects:

| Part of the change | Points |
| --- | --- |
| Lower default within the same term | -2.91 |
| Fewer 60-month loans | -2.21 |
| Total | -5.11 |

The parts use the average of the two groups' weights, so they add up with nothing left over. The
table above is rounded. The within-term part can still include differences between issue years.

## Credit loss

```text
shortfall   = amount funded - principal received        (charged-off loans)
net loss    = shortfall - (recoveries - collection fees)
LGD         = net loss / shortfall
```

Interest and loss are totals over the life of the loan. They are not annual rates, and they leave
out funding and operating costs.

## Expected loss

```text
expected loss = outstanding principal x PD x scenario multiplier x LGD
```

PD and LGD come from loans past their full term, by grade. Small grades are pulled toward the
overall rate. The multipliers are 1.00, 1.25 and 1.50, set in `config/project.toml`.

**Known weakness.** The PDs come from a group that is 92% 36-month loans, while 51% of the open
balance is on 60-month loans. `mart_expected_loss_term_check` repeats the baseline with PD by grade
and term. The result goes from $1.30B to $1.43B, or 10.7% more. The published scenarios keep the
simpler grade version.

PD here is for the whole life of a loan. Part of the open book has already survived its riskiest
months, so these figures are a stress benchmark and not a forecast or a CECL estimate.

## Checks

The build stops if any of these fail:

- every loan ID is unique
- payments add up to principal, interest, fees and recoveries
- recovery rate and LGD add up to 1
- open balance is the same in the summary, the segments and every scenario

Metric definitions are in the [metric catalog](metric_catalog.md).
