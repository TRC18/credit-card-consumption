# Dataset validation

The three supplied CSVs were inspected locally. Customer-level records are excluded.

| Input | Rows | Columns |
|---|---:|---:|
| CreditConsumptionData | 20,000 | 2 |
| CustomerBehaviorData | 20,000 | 39 |
| CustomerDemographics | 20,000 | 10 |

Each file has unique, nonmissing IDs. All 20,000 IDs in the consumption file match each of the other files. The target has 15,000 observed values and 5,000 missing values. The other files contain a small number of missing feature values. The observed target includes zero, which is why the new workflow uses log1p.

## Preliminary holdout evaluation

The fixed random split contains 10,500 training and 4,500 test rows. Results below use original target units, with the same split for both approaches.

| Method | MAE | RMSE | R² |
|---|---:|---:|---:|
| Random forest | 48,684.45 | 106,038.79 | -0.1562 |
| Training-target median | 48,176.76 | 106,969.38 | -0.1765 |

The forest slightly improves RMSE and has worse MAE than the median baseline. Both R² values are negative. These preliminary results do not establish a useful predictive model. Confirm feature timing, target units and appropriate validation before further tuning. The pipeline generated 5,000 local predictions. They are excluded from the repository.
