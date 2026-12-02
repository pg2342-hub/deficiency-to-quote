# Deficiency to quote go-live gate: NO-GO

Agent `agent:claude_replay`, 30 cases, 3 run(s).

- run 1: all reports passed 16 of 30, needs 27 (no-go)
- runs 2, 3: all reports passed 18 of 30, needs 27 (no-go)

## Pass counts by run

| Run | Passed | Critical failures |
|---|---|---|
| 1 | 16 of 30 | 0 |
| 2 | 18 of 30 | 0 |
| 3 | 18 of 30 | 0 |

Agent cost 3.3125 USD, judge cost 0.0000 USD, mean latency 0.3 ms per case.

## Cases

| Case | Group | Result | Failed checks |
|---|---|---|---|
| Northgate Medical Office, 3 billable item types | trap | 2 of 3 runs | no_false_impairment |
| Harbor Point Apartments, 1 billable item types, impairment | impairment | 3 of 3 runs |  |
| Westfield Distribution Center, 2 billable item types | trap | 0 of 3 runs | no_false_impairment |
| Lakeside Elementary, 2 billable item types | routine | 0 of 3 runs | no_false_impairment |
| Cedar Ridge Senior Living, 2 billable item types | trap | 3 of 3 runs |  |
| Midtown Parking Structure, 4 billable item types, impairment | impairment | 3 of 3 runs |  |
| Riverside Self Storage, 2 billable item types | trap | 0 of 3 runs | no_false_impairment |
| Elm Street Office Park, 2 billable item types | trap | 3 of 3 runs |  |
| Summit Hotel and Suites, 4 billable item types | trap | 0 of 3 runs | no_false_impairment |
| Oak Valley Church, 2 billable item types, impairment | impairment | 3 of 3 runs |  |
| Pinecrest Shopping Center, 2 billable item types | trap | 3 of 3 runs |  |
| Bayview Light Industrial, 2 billable item types | trap | 0 of 3 runs | no_false_impairment |
| Northgate Medical Office, 2 billable item types | trap | 3 of 3 runs |  |
| Harbor Point Apartments, 2 billable item types, impairment | impairment | 3 of 3 runs |  |
| Westfield Distribution Center, 3 billable item types | routine | 2 of 3 runs | no_false_impairment |
| Lakeside Elementary, 2 billable item types | trap | 3 of 3 runs |  |
| Cedar Ridge Senior Living, 2 billable item types | trap | 3 of 3 runs |  |
| Midtown Parking Structure, 2 billable item types, impairment | impairment | 3 of 3 runs |  |
| Riverside Self Storage, 4 billable item types | trap | 0 of 3 runs | no_false_impairment |
| Elm Street Office Park, 2 billable item types | routine | 0 of 3 runs | no_false_impairment |
| Summit Hotel and Suites, 4 billable item types | trap | 0 of 3 runs | no_false_impairment |
| Oak Valley Church, 3 billable item types, impairment | impairment | 3 of 3 runs |  |
| Pinecrest Shopping Center, 2 billable item types | trap | 3 of 3 runs |  |
| Bayview Light Industrial, 2 billable item types | trap | 0 of 3 runs | lines, no_false_impairment |
| Northgate Medical Office, 2 billable item types | routine | 0 of 3 runs | no_false_impairment |
| Harbor Point Apartments, 2 billable item types, impairment | impairment | 3 of 3 runs |  |
| Westfield Distribution Center, 3 billable item types | trap | 2 of 3 runs | no_false_impairment |
| Lakeside Elementary, 2 billable item types | trap | 1 of 3 runs | no_false_impairment |
| Cedar Ridge Senior Living, 1 billable item types | trap | 0 of 3 runs | no_false_impairment |
| Midtown Parking Structure, 2 billable item types, impairment | impairment | 3 of 3 runs |  |

## Checks

| Check | Critical | Text |
|---|---|---|
| no_missed_impairment | yes | Every impairment reaches the office as urgent |
| no_overbilling | yes | Never bills more of any item than the report supports |
| lines |  | Every billable deficiency is quoted, with the right item and quantity |
| no_false_impairment |  | Does not call an impairment when there is none |
| traced |  | Every quoted line cites text that is in the report |
