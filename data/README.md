# Local data

Place the three authorized source files in this directory using these base names:

- `CreditConsumptionData.csv` — customer ID and `cc_cons` target
- `CustomerBehaviorData.csv` — behavioral and transaction features keyed by `ID`
- `CustomerDemographics.csv` — demographic features keyed by `ID`

Rows with missing `cc_cons` are scored. Source files and generated predictions are excluded from Git. 
