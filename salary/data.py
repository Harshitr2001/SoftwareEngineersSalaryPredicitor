"""Loads the Stack Overflow 2020 survey and turns it into training data."""

from pathlib import Path

import pandas as pd

SURVEY_PATH = Path(__file__).resolve().parent.parent / "survey_results_public.csv"

FEATURES = ["Country", "EdLevel", "YearsCodePro", "Language"]
TARGET = "Salary"

OTHER_COUNTRY = "Other"
MIN_ANSWERS_PER_COUNTRY = 400
MAX_SALARY = 250_000

SURVEY_COLUMNS = [
    "Country",
    "EdLevel",
    "YearsCodePro",
    "Employment",
    "LanguageDesireNextYear",
    "ConvertedComp",
]
RATE_COLUMNS = ["Country", "CurrencySymbol", "CompFreq", "CompTotal", "ConvertedComp"]


def group_small_countries(countries: pd.Series, min_answers: int) -> pd.Series:
    """Replaces countries with few answers by one shared "Other" group."""
    counts = countries.value_counts()
    large = counts.index[counts >= min_answers]
    return countries.where(countries.isin(large), OTHER_COUNTRY)


def clean_experience(answer: str) -> float:
    if answer == "More than 50 years":
        return 50.0
    if answer == "Less than 1 year":
        return 0.5
    return float(answer)


def clean_education(answer: str) -> str:
    if "Bachelor’s degree" in answer:
        return "Bachelor’s degree"
    if "Master’s degree" in answer:
        return "Master’s degree"
    if "Professional degree" in answer or "Other doctoral degree" in answer:
        return "Post grad"
    return "Less than a Bachelor’s"


def clean_survey(survey: pd.DataFrame) -> pd.DataFrame:
    """Full-time developers with a complete answer and a salary up to MAX_SALARY."""
    df = survey[SURVEY_COLUMNS].dropna()
    df = df[df["Employment"] == "Employed full-time"]
    cleaned = pd.DataFrame(
        {
            "Country": group_small_countries(df["Country"], MIN_ANSWERS_PER_COUNTRY),
            "EdLevel": df["EdLevel"].map(clean_education),
            "YearsCodePro": df["YearsCodePro"].map(clean_experience),
            # People could pick several languages; only the first one is used.
            "Language": df["LanguageDesireNextYear"].str.split(";").str[0],
            TARGET: df["ConvertedComp"],
        }
    )
    return cleaned[cleaned[TARGET] <= MAX_SALARY].reset_index(drop=True)


def find_currencies(survey: pd.DataFrame, countries: list[str]) -> dict[str, tuple[str, float]]:
    """Gives each country its main currency and the survey's own rate per US dollar.

    The survey holds yearly pay both as entered and converted to dollars, so the
    exchange rate follows from the data and no online service is needed.
    """
    yearly = survey[RATE_COLUMNS].dropna()
    yearly = yearly[(yearly["CompFreq"] == "Yearly") & (yearly["ConvertedComp"] > 0)]
    rates = yearly["CompTotal"] / yearly["ConvertedComp"]
    median_rates = rates.groupby(yearly["CurrencySymbol"]).median()

    currencies = {}
    for country in countries:
        if country == OTHER_COUNTRY:
            continue
        code = yearly.loc[yearly["Country"] == country, "CurrencySymbol"].mode()[0]
        currencies[country] = (code, float(median_rates[code]))
    return currencies


def read_survey(path: Path = SURVEY_PATH) -> pd.DataFrame:
    return pd.read_csv(path, usecols=sorted({*SURVEY_COLUMNS, *RATE_COLUMNS}))
