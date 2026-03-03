from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple, Dict, Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .data_schema import NUMERIC_FEATURES, CATEGORICAL_FEATURES, TARGET_NAME, DEFAULT_COLUMN_MAP
from .config import RISK_THRESHOLDS


@dataclass
class PreprocessArtifacts:
    preprocessor: ColumnTransformer
    feature_names_: list


def map_columns(df: pd.DataFrame, column_map: Dict[str, str] | None = None) -> pd.DataFrame:
    mapping = column_map or DEFAULT_COLUMN_MAP
    rename = {src: dst for src, dst in mapping.items() if src in df.columns}
    return df.rename(columns=rename)


def build_preprocessor() -> ColumnTransformer:
    numeric_pipeline = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])

    categorical_pipeline = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore")),
    ])

    preprocessor = ColumnTransformer(transformers=[
        ("num", numeric_pipeline, NUMERIC_FEATURES),
        ("cat", categorical_pipeline, CATEGORICAL_FEATURES),
    ])
    return preprocessor


def band_risk(proba: np.ndarray) -> str:
    # proba is the probability of positive class (heart disease) in a binary model
    low_th = RISK_THRESHOLDS["low"]
    med_th = RISK_THRESHOLDS["medium"]
    if proba < low_th:
        return "Low"
    elif proba < med_th:
        return "Medium"
    else:
        return "High"


def split_X_y(df: pd.DataFrame, target: str = TARGET_NAME) -> Tuple[pd.DataFrame, pd.Series]:
    X = df.drop(columns=[target])
    y = df[target]
    return X, y


def fit_transform(df: pd.DataFrame, target: str = TARGET_NAME) -> Tuple[np.ndarray, np.ndarray, PreprocessArtifacts]:
    df_mapped = map_columns(df)
    X_df, y = split_X_y(df_mapped, target)
    pre = build_preprocessor()
    X = pre.fit_transform(X_df)
    feature_names = _get_feature_names(pre)
    return X, y.to_numpy(), PreprocessArtifacts(pre, feature_names)


def transform(df: pd.DataFrame, artifacts: PreprocessArtifacts, target: str | None = TARGET_NAME) -> Tuple[np.ndarray, Any]:
    df_mapped = map_columns(df)
    if target and target in df_mapped.columns:
        X_df, y = split_X_y(df_mapped, target)
    else:
        X_df, y = df_mapped, None
    X = artifacts.preprocessor.transform(X_df)
    return X, (None if y is None else y.to_numpy())


def _get_feature_names(pre: ColumnTransformer) -> list:
    feature_names = []
    # numeric names
    feature_names.extend(NUMERIC_FEATURES)
    # categorical names after one-hot
    ohe = pre.named_transformers_["cat"].named_steps["encoder"]
    ohe_names = ohe.get_feature_names_out(CATEGORICAL_FEATURES).tolist()
    feature_names.extend(ohe_names)
    return feature_names
