"""Trains, evaluates, stores and uses the salary model."""

from dataclasses import dataclass
from pathlib import Path

import joblib
import pandas as pd
import sklearn
from sklearn.base import RegressorMixin
from sklearn.compose import make_column_transformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OrdinalEncoder
from sklearn.tree import DecisionTreeRegressor

from salary.data import FEATURES, OTHER_COUNTRY, TARGET, clean_survey, find_currencies

MODEL_PATH = Path(__file__).resolve().parent.parent / "salary_model.joblib"

CATEGORICAL = ["Country", "EdLevel", "Language"]
EDUCATION_LEVELS = [
    "Less than a Bachelor’s",
    "Bachelor’s degree",
    "Master’s degree",
    "Post grad",
]
MAX_YEARS = 50
MAX_DEPTHS = [None, 2, 4, 6, 8, 10, 12]
TEST_SHARE = 0.2
SEED = 1


@dataclass
class SalaryModel:
    """The fitted pipeline with everything the app needs to use it."""

    pipeline: Pipeline
    countries: list[str]
    languages: list[str]
    currencies: dict[str, tuple[str, float]]  # country -> currency code, rate per USD
    typical_errors: dict[str, float]  # country -> mean error in USD on unseen answers
    metrics: pd.DataFrame
    sklearn_version: str

    def predict(self, country: str, education: str, years: float, language: str) -> float:
        """Estimated yearly salary in US dollars."""
        if country not in self.countries:
            country = OTHER_COUNTRY
        if education not in EDUCATION_LEVELS:
            raise ValueError(f"Unknown education level: {education}")
        if language not in self.languages:
            raise ValueError(f"Unknown language: {language}")
        if not 0 <= years <= MAX_YEARS:
            raise ValueError(f"Years of experience must be between 0 and {MAX_YEARS}")
        row = pd.DataFrame([[country, education, years, language]], columns=FEATURES)
        return float(self.pipeline.predict(row)[0])


def build_pipeline(regressor: RegressorMixin) -> Pipeline:
    encoder = make_column_transformer(
        (OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), CATEGORICAL),
        remainder="passthrough",
    )
    return make_pipeline(encoder, regressor)


def score(actual: pd.Series, predicted) -> dict[str, float]:
    return {
        "MAE": mean_absolute_error(actual, predicted),
        "RMSE": root_mean_squared_error(actual, predicted),
        "R2": r2_score(actual, predicted),
    }


def tune_forest(x: pd.DataFrame, y: pd.Series) -> Pipeline:
    search = GridSearchCV(
        build_pipeline(RandomForestRegressor(random_state=SEED)),
        {"randomforestregressor__max_depth": MAX_DEPTHS},
        scoring="neg_mean_squared_error",
        n_jobs=-1,
    )
    return search.fit(x, y).best_estimator_


def train(survey: pd.DataFrame) -> SalaryModel:
    """Fits on 80% of the answers; every metric comes from the other 20%."""
    df = clean_survey(survey)
    train_df, test_df = train_test_split(df, test_size=TEST_SHARE, random_state=SEED)
    x, y = train_df[FEATURES], train_df[TARGET]

    linear = build_pipeline(LinearRegression()).fit(x, y)
    tree = build_pipeline(DecisionTreeRegressor(random_state=0)).fit(x, y)
    forest = tune_forest(x, y)

    x_test = test_df[FEATURES]
    country_medians = train_df.groupby("Country")[TARGET].median()
    predictions = {
        "Overall median": DummyRegressor(strategy="median").fit(x, y).predict(x_test),
        "Country median": test_df["Country"].map(country_medians),
        "Linear regression": linear.predict(x_test),
        "Decision tree": tree.predict(x_test),
        "Random forest": forest.predict(x_test),
    }
    errors = (test_df[TARGET] - predictions["Random forest"]).abs()
    metrics = {name: score(test_df[TARGET], values) for name, values in predictions.items()}

    countries = [*sorted(set(df["Country"]) - {OTHER_COUNTRY}), OTHER_COUNTRY]
    return SalaryModel(
        pipeline=forest,
        countries=countries,
        languages=sorted(set(train_df["Language"])),
        currencies=find_currencies(survey, countries),
        typical_errors=errors.groupby(test_df["Country"]).mean().to_dict(),
        metrics=pd.DataFrame(metrics).T,
        sklearn_version=sklearn.__version__,
    )


def save(model: SalaryModel, path: Path = MODEL_PATH) -> None:
    joblib.dump(model, path, compress=3)


def load(path: Path = MODEL_PATH) -> SalaryModel:
    """Loads our own file. Never point this at a file from somebody else."""
    model = joblib.load(path)
    if model.sklearn_version != sklearn.__version__:
        raise RuntimeError(
            f"The model was trained with scikit-learn {model.sklearn_version}, but "
            f"{sklearn.__version__} is installed. Run train.py again."
        )
    return model
