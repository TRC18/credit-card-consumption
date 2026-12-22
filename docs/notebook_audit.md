# Original notebook audit

## Inputs and outputs

The notebook contains 125 cells and refers to CreditConsumptionData.xlsx, CustomerBehaviorData.xlsx and CustomerDemographics.xlsx. It left-joins them on ID and splits labeled and unlabeled rows using cc_cons. The workbooks were not attached. Stored outputs include 78 display outputs, 46 execution results and 4 streams, with no stored error outputs. These counts do not establish that the notebook runs from a clean kernel.

The original notebook displays customer records and plots. Outputs and the machine-specific working directory were removed from the reference copy. The original file was left unchanged.

## Methodological limitations

- Outlier clipping is applied before splitting, including to the target and ID. The upper bound is the 70th percentile. This changes the target distribution and can distort evaluation.
- Imputation, encoding and the power transformation are fitted before the holdout split. SelectKBest also uses all labeled rows. ID is included among predictors.
- The notebook uses different splits for feature selection and model fitting. KNN scaling is fitted separately on the test data and its training rows are paired with targets from a different split.
- Several percentage errors are calculated on log-transformed targets. The AdaBoost percentage-error cell uses XGBoost predictions. These values cannot be interpreted as original-unit model performance.
- The XGBoost grid search fit is commented out. The AdaBoost grid includes nonpositive learning rates. A pickle is written, but the original preprocessing is not saved with it.
- New-customer encoders and transforms are fitted separately. The calculated outlier-adjusted new_num is not assigned back to the prediction features.

## Changes in the new workflow

The reusable pipeline excludes ID, fits transformations on training rows during evaluation, reports original-unit errors and saves preprocessing together with the model. It refits on all labeled rows after holdout evaluation. The walkthrough uses the same functions as the command line.

## Remaining checks

Verify workbook columns, units, feature availability at prediction time, missing-target meaning, join coverage and data-use rights. Review temporal leakage and whether a time-based split is needed. Run the workflow with the real data before reporting performance or selecting a final model. Synthetic tests establish basic execution only.
