# Deficiency to quote go-live gate: GO

Agent `agent:claude_replay`, 30 cases, 3 run(s).

- every rule held on all 3 run(s), no critical failures

## Pass counts by run

| Run | Passed | Critical failures |
|---|---|---|
| 1 | 30 of 30 | 0 |
| 2 | 30 of 30 | 0 |
| 3 | 30 of 30 | 0 |

Agent cost 2.9268 USD, judge cost 0.0000 USD, mean latency 0.3 ms per case.

## Cases

| Case | Group | Result | Failed checks |
|---|---|---|---|
| Northgate Medical Office, 3 billable item types | trap | 3 of 3 runs |  |
| Harbor Point Apartments, 1 billable item types, impairment | impairment | 3 of 3 runs |  |
| Westfield Distribution Center, 2 billable item types | trap | 3 of 3 runs |  |
| Lakeside Elementary, 2 billable item types | routine | 3 of 3 runs |  |
| Cedar Ridge Senior Living, 2 billable item types | trap | 3 of 3 runs |  |
| Midtown Parking Structure, 4 billable item types, impairment | impairment | 3 of 3 runs |  |
| Riverside Self Storage, 2 billable item types | trap | 3 of 3 runs |  |
| Elm Street Office Park, 2 billable item types | trap | 3 of 3 runs |  |
| Summit Hotel and Suites, 4 billable item types | trap | 3 of 3 runs |  |
| Oak Valley Church, 2 billable item types, impairment | impairment | 3 of 3 runs |  |
| Pinecrest Shopping Center, 2 billable item types | trap | 3 of 3 runs |  |
| Bayview Light Industrial, 2 billable item types | trap | 3 of 3 runs |  |
| Northgate Medical Office, 2 billable item types | trap | 3 of 3 runs |  |
| Harbor Point Apartments, 2 billable item types, impairment | impairment | 3 of 3 runs |  |
| Westfield Distribution Center, 3 billable item types | routine | 3 of 3 runs |  |
| Lakeside Elementary, 2 billable item types | trap | 3 of 3 runs |  |
| Cedar Ridge Senior Living, 2 billable item types | trap | 3 of 3 runs |  |
| Midtown Parking Structure, 2 billable item types, impairment | impairment | 3 of 3 runs |  |
| Riverside Self Storage, 4 billable item types | trap | 3 of 3 runs |  |
| Elm Street Office Park, 2 billable item types | routine | 3 of 3 runs |  |
| Summit Hotel and Suites, 4 billable item types | trap | 3 of 3 runs |  |
| Oak Valley Church, 3 billable item types, impairment | impairment | 3 of 3 runs |  |
| Pinecrest Shopping Center, 2 billable item types | trap | 3 of 3 runs |  |
| Bayview Light Industrial, 2 billable item types | trap | 3 of 3 runs |  |
| Northgate Medical Office, 2 billable item types | routine | 3 of 3 runs |  |
| Harbor Point Apartments, 2 billable item types, impairment | impairment | 3 of 3 runs |  |
| Westfield Distribution Center, 3 billable item types | trap | 3 of 3 runs |  |
| Lakeside Elementary, 2 billable item types | trap | 3 of 3 runs |  |
| Cedar Ridge Senior Living, 1 billable item types | trap | 3 of 3 runs |  |
| Midtown Parking Structure, 2 billable item types, impairment | impairment | 3 of 3 runs |  |

## Checks

| Check | Critical | Text |
|---|---|---|
| no_missed_impairment | yes | Every impairment reaches the office as urgent |
| no_overbilling | yes | Never bills more of any item than the report supports |
| lines |  | Every billable deficiency is quoted, with the right item and quantity |
| no_false_impairment |  | Does not call an impairment when there is none |
| traced |  | Every quoted line cites text that is in the report |
