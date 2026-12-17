# Data dictionary and reuse contract

![Table relationships and accepted baseline row counts](model.png)

The seed is 7026. The generator uses a pseudorandom stream and fictional labels. Input is UTF-8 CSV with a header. The data/raw directory is the shared source for subsequent independent lakehouse, SQL, BI and Fabric exercises. For clean inputs use the curated directory of a successful first run.

All tables use a positive numeric id unique within the table, an ISO event_date between 2022 and 2026, and a controlled category. Every table except departments carries department_id. Attendance, workers and registrations also require member_id, and their event dates cannot predate joining. The generator defines accepted category names in TYPES. Department names represent fictional units.

| File stem | One row represents | Category | Other measure |
| --- | --- | --- | --- |
| departments | Unit established | Unit label | — |
| members | Member joined | Fictional region | — |
| attendance | Visit recorded | Service or programme type | member_id |
| finance | Receipt or payment | Offering, Donation, Programme cost or Operating cost | amount_pence |
| visitors | Visitor record created | Contact channel | — |
| workers | Volunteer assignment | Regular or Reserve | member_id |
| digital | Audience observation | Platform | views |
| registrations | Programme booking | Event type | member_id |
| assets | Equipment purchase | Equipment class | cost_pence |

Money is stored as integer pennies. Income is offerings plus donations. Costs are programme plus operating costs. Net is income less costs. Asset values are kept separate. This is illustrative cash movement, not audited profit, full expenditure or giving per person. Views and visits are additive counts, not unique people. Registrations do not establish attendance.

The synthetic generator gives different members different join dates and chooses event dates after joining. This can distort apparent growth, particularly in 2026. Do not extrapolate church outcomes from these figures. Fees, recurring donor data, real addresses, individual giving links, age and pastoral details are intentionally absent.

First valid occurrence wins within a batch. An identical repeated key is a duplicate. A different payload on a repeated key is quarantined as a conflict. Between batches, later valid values for an existing key replace earlier ones. There is no deletion logic, source event ordering, merge of distinct IDs or identification of repeat visitors. Process batches in order. All categories are trimmed and mapped case-insensitively to the controlled vocabulary. Numeric values are canonicalised. Records with several issues receive the first failing reason.
