"""Train-only numerical preprocessing shared by all detector factories."""

from sklearn.feature_selection import VarianceThreshold
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def make_preprocessor():
    return Pipeline([
        ("imputer", SimpleImputer(strategy="median", keep_empty_features=True)),
        ("nonconstant", VarianceThreshold(threshold=0.0)),
        ("scaler", StandardScaler()),
    ])


def preprocessing_state(pipeline):
    return {
        "order": ["train_median_imputation", "drop_train_constants", "standard_scale"],
        "imputer_statistics": pipeline["imputer"].statistics_.tolist(),
        "kept_feature_indices": pipeline["nonconstant"].get_support(indices=True).tolist(),
        "scaler_mean": pipeline["scaler"].mean_.tolist(),
        "scaler_scale": pipeline["scaler"].scale_.tolist(),
    }
