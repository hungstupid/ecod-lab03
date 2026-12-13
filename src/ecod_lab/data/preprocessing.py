"""One common transformation of a complete numeric snapshot."""

from sklearn.feature_selection import VarianceThreshold
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def preprocess(X):
    keep = VarianceThreshold()
    flow = make_pipeline(
        SimpleImputer(strategy="median", keep_empty_features=True),
        keep,
        StandardScaler(),
    )
    return flow.fit_transform(X), keep.get_support(indices=True)
