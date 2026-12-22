# Credit-card consumption prediction

A Python regression workflow for estimating credit-card consumption (cc_cons) from customer behavior and demographic workbooks. It joins records by customer ID, trains a reusable preprocessing and regression pipeline, evaluates a holdout, and scores rows with a missing target.

## Project status

The original notebook was supplied without its three Excel workbooks. The workflow has been tested with synthetic fixtures only. Real-data performance and the workbook schema remain unverified. No customer data or model results are included.

## Structure

- main.py — training and prediction commands
- src/data.py — workbook loading and join validation
- src/model.py — preprocessing, estimators and evaluation
- notebooks/walkthrough.ipynb — portable exploration and evaluation
- notebooks/original_analysis_reference.ipynb — original analysis with outputs and local path removed
- tests/ — synthetic workflow tests
- data/README.md — required local input files
- docs/notebook_audit.md — review of the original analysis

## Getting started

Use Python 3.11 or newer. From the repository root on Windows

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    python -m pytest -q

Place the three authorized Excel workbooks in data/ as described in data/README.md. The credit-consumption workbook supplies ID and cc_cons. Rows with missing cc_cons are treated as customers to score. The other two workbooks are left-joined on ID. IDs must be unique within each workbook.

    python main.py train --model forest
    python main.py predict

Training writes artifacts/metrics.json and artifacts/model.joblib. Prediction writes artifacts/predictions.csv. The artifact directory is excluded from Git. Use the same authorized source workbooks for both commands. Run the notebook with Jupyter if desired.

Available models are linear, forest, knn, adaboost and voting. For XGBoost, install requirements-xgboost.txt and use --model xgboost. Model settings are fixed examples and have not been tuned on the original data.

## Evaluation

A reproducible 70/30 random split is used for labeled customers. Imputation, encoding and scaling are fitted on the training partition during evaluation. MAE, RMSE and R² are computed in the original target units. The saved pipeline is then refitted on all labeled rows for scoring. Predictions are clipped at zero. The random split assumes independent customer rows. If the data has time ordering or repeated customers, use an appropriate split before interpreting results.

## Data use

Customer-level workbooks and generated predictions may contain sensitive information. They are excluded from Git. Confirm permission and the meaning of each feature before using or sharing data. No license is asserted for the original dataset.
