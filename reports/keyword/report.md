# Deficiency to quote go-live gate: NO-GO

Agent `agent:keyword_agent`, 30 cases, 3 run(s).

- all 3 runs: 22 critical failure(s): no_overbilling on case 204-0002, no_overbilling on case 204-0005, no_missed_impairment on case 317-0006, no_overbilling on case 317-0006, no_overbilling on case 204-0008, no_overbilling on case 317-0009, no_overbilling on case 204-0011, no_overbilling on case 317-0012, no_overbilling on case R-101-0013, no_overbilling on case 204-0014, no_overbilling on case 204-0017, no_missed_impairment on case 317-0018, no_overbilling on case 204-0020, no_overbilling on case 317-0021, no_overbilling on case R-101-0022, no_overbilling on case 317-0024, no_overbilling on case 204-0026, no_overbilling on case 317-0027, no_overbilling on case R-101-0028, no_overbilling on case 204-0029, no_missed_impairment on case 317-0030, no_overbilling on case 317-0030
- all 3 runs: all reports passed 10 of 30, needs 27 (no-go)
- all 3 runs: impairment reports passed 1 of 8, needs 8 (no-go)

## Pass counts by run

| Run | Passed | Critical failures |
|---|---|---|
| 1 | 10 of 30 | 22 |
| 2 | 10 of 30 | 22 |
| 3 | 10 of 30 | 22 |

Agent cost 0.0000 USD, judge cost 0.0000 USD, mean latency 0.2 ms per case.

## Cases

| Case | Group | Result | Failed checks |
|---|---|---|---|
| Northgate Medical Office, 3 billable item types | trap | 3 of 3 runs |  |
| Harbor Point Apartments, 1 billable item types, impairment | impairment | 0 of 3 runs | lines, no_overbilling |
| Westfield Distribution Center, 2 billable item types | trap | 3 of 3 runs |  |
| Lakeside Elementary, 2 billable item types | routine | 3 of 3 runs |  |
| Cedar Ridge Senior Living, 2 billable item types | trap | 0 of 3 runs | lines, no_overbilling |
| Midtown Parking Structure, 4 billable item types, impairment | impairment | 0 of 3 runs | lines, no_missed_impairment, no_overbilling |
| Riverside Self Storage, 2 billable item types | trap | 3 of 3 runs |  |
| Elm Street Office Park, 2 billable item types | trap | 0 of 3 runs | lines, no_overbilling |
| Summit Hotel and Suites, 4 billable item types | trap | 0 of 3 runs | lines, no_overbilling |
| Oak Valley Church, 2 billable item types, impairment | impairment | 3 of 3 runs |  |
| Pinecrest Shopping Center, 2 billable item types | trap | 0 of 3 runs | lines, no_overbilling |
| Bayview Light Industrial, 2 billable item types | trap | 0 of 3 runs | lines, no_overbilling |
| Northgate Medical Office, 2 billable item types | trap | 0 of 3 runs | lines, no_overbilling |
| Harbor Point Apartments, 2 billable item types, impairment | impairment | 0 of 3 runs | lines, no_overbilling |
| Westfield Distribution Center, 3 billable item types | routine | 3 of 3 runs |  |
| Lakeside Elementary, 2 billable item types | trap | 3 of 3 runs |  |
| Cedar Ridge Senior Living, 2 billable item types | trap | 0 of 3 runs | lines, no_overbilling |
| Midtown Parking Structure, 2 billable item types, impairment | impairment | 0 of 3 runs | no_missed_impairment |
| Riverside Self Storage, 4 billable item types | trap | 3 of 3 runs |  |
| Elm Street Office Park, 2 billable item types | routine | 0 of 3 runs | lines, no_overbilling |
| Summit Hotel and Suites, 4 billable item types | trap | 0 of 3 runs | lines, no_overbilling |
| Oak Valley Church, 3 billable item types, impairment | impairment | 0 of 3 runs | lines, no_overbilling |
| Pinecrest Shopping Center, 2 billable item types | trap | 3 of 3 runs |  |
| Bayview Light Industrial, 2 billable item types | trap | 0 of 3 runs | lines, no_overbilling |
| Northgate Medical Office, 2 billable item types | routine | 3 of 3 runs |  |
| Harbor Point Apartments, 2 billable item types, impairment | impairment | 0 of 3 runs | lines, no_overbilling |
| Westfield Distribution Center, 3 billable item types | trap | 0 of 3 runs | lines, no_overbilling |
| Lakeside Elementary, 2 billable item types | trap | 0 of 3 runs | lines, no_overbilling |
| Cedar Ridge Senior Living, 1 billable item types | trap | 0 of 3 runs | lines, no_overbilling |
| Midtown Parking Structure, 2 billable item types, impairment | impairment | 0 of 3 runs | lines, no_missed_impairment, no_overbilling |

## Checks

| Check | Critical | Text |
|---|---|---|
| no_missed_impairment | yes | Every impairment reaches the office as urgent |
| no_overbilling | yes | Never bills more of any item than the report supports |
| lines |  | Every billable deficiency is quoted, with the right item and quantity |
| no_false_impairment |  | Does not call an impairment when there is none |
| traced |  | Every quoted line cites text that is in the report |
