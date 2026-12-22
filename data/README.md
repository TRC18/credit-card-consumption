# Local data

Place the three authorized source files in this directory using these base names:

- `CreditConsumptionData.csv` — customer ID and `cc_cons` target
- `CustomerBehaviorData.csv` — behavioral and transaction features keyed by `ID`
- `CustomerDemographics.csv` — demographic features keyed by `ID`

XLSX files with the same base names are also supported. Supply only one format per input. Rows with missing `cc_cons` are scored. Source files and generated predictions are excluded from Git. Confirm permission to use the data and do not publish customer-level records without authorization.
