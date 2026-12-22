"""Train and score credit consumption models using fitted preprocessing."""
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import AdaBoostRegressor, RandomForestRegressor, VotingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def make_estimator(name: str):
    if name == "linear":
        return LinearRegression()
    if name == "forest":
        return RandomForestRegressor(n_estimators=200, min_samples_leaf=2,
                                     random_state=42, n_jobs=-1)
    if name == "knn":
        return KNeighborsRegressor(n_neighbors=5, weights="distance")
    if name == "adaboost":
        return AdaBoostRegressor(n_estimators=100, random_state=42)
    if name == "xgboost":
        try:
            from xgboost import XGBRegressor
        except ImportError as exc:
            raise ImportError("Install requirements-xgboost.txt for XGBoost") from exc
        return XGBRegressor(n_estimators=300, max_depth=3, learning_rate=0.05,
                            objective="reg:squarederror", random_state=42, n_jobs=4)
    if name == "voting":
        return VotingRegressor([(n, make_estimator(n))
                                for n in ("linear", "forest", "knn", "adaboost")])
    raise ValueError(f"Unknown model: {name}")


def make_pipeline(features: pd.DataFrame, model: str):
    numeric = features.select_dtypes(include=["number", "bool"]).columns.tolist()
    categorical = [c for c in features if c not in numeric]
    preprocessing = ColumnTransformer([
        ("numeric", Pipeline([("impute", SimpleImputer(strategy="median", keep_empty_features=True)),
                              ("scale", StandardScaler())]), numeric),
        ("categorical", Pipeline([("impute", SimpleImputer(strategy="most_frequent", keep_empty_features=True)),
                                  ("encode", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]), categorical),
    ])
    regression = TransformedTargetRegressor(regressor=make_estimator(model),
                                            func=np.log1p, inverse_func=np.expm1)
    return Pipeline([("preprocess", preprocessing), ("regression", regression)])


def train_model(customers: pd.DataFrame, model: str = "forest"):
    labeled = customers.loc[customers["cc_cons"].notna()].copy()
    target = pd.to_numeric(labeled["cc_cons"], errors="raise")
    if len(labeled) < 10 or (target < 0).any() or not np.isfinite(target).all():
        raise ValueError("Need at least 10 finite, nonnegative labeled targets")
    features = labeled.drop(columns=["ID", "cc_cons"])
    if features.empty:
        raise ValueError("No feature columns found")
    x_train, x_test, y_train, y_test = train_test_split(
        features, target, test_size=0.3, random_state=42)
    pipeline = make_pipeline(x_train, model)
    pipeline.fit(x_train, y_train)
    predictions = np.maximum(0, pipeline.predict(x_test))
    metrics = {"mae": float(mean_absolute_error(y_test, predictions)),
               "rmse": float(np.sqrt(mean_squared_error(y_test, predictions))),
               "r2": float(r2_score(y_test, predictions)),
               "train_rows": len(x_train), "test_rows": len(x_test)}
    # Refit on all labeled rows after recording the holdout metrics.
    pipeline = clone(pipeline).fit(features, target)
    return pipeline, metrics


def score_customers(pipeline, customers: pd.DataFrame) -> pd.DataFrame:
    new = customers.loc[customers["cc_cons"].isna()].copy()
    if new.empty:
        return pd.DataFrame(columns=["ID", "cc_cons"])
    predictions = np.maximum(0, pipeline.predict(new.drop(columns=["ID", "cc_cons"])))
    return pd.DataFrame({"ID": new["ID"].to_numpy(), "cc_cons": predictions})
