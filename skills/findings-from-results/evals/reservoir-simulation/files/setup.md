# Setup

A single reservoir supplies a constant monthly demand (set to 1, with 3 % random variation each month). Average inflow is 12 % above demand.

| Scenario | Inflow through the year | Storage |
|---|---|---|
| S1 | strong wet and dry season | 3 months of demand |
| S2 | strong wet and dry season | 9 months of demand |
| S3 | nearly even | 3 months of demand |
| S4 | nearly even | 9 months of demand |

- Yearly inflow follows one synthetic 30-year record (`annual_inflow.csv`), the same in all scenarios.
- Operating rule: when storage falls below 30 % of capacity, releases are cut to half of demand until it recovers.
- Each scenario was run 500 times. The runs differ only in the monthly demand variation. Intervals in `results.csv` are 95 % intervals of the mean over the 500 runs.
- `shortage_by_month.csv` gives the share of shortage months that fall in each calendar month (m4 is the end of the dry season).
