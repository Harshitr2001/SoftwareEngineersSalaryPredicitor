import pandas as pd
import pytest

from salary.data import clean_education, clean_experience, clean_survey, find_currencies


@pytest.mark.parametrize(
    ("answer", "level"),
    [
        ("Bachelor’s degree (B.A., B.S., B.Eng., etc.)", "Bachelor’s degree"),
        ("Master’s degree (M.A., M.S., M.Eng., MBA, etc.)", "Master’s degree"),
        ("Other doctoral degree (Ph.D., Ed.D., etc.)", "Post grad"),
        ("Professional degree (JD, MD, etc.)", "Post grad"),
        ("Primary/elementary school", "Less than a Bachelor’s"),
        ("Associate degree (A.A., A.S., etc.)", "Less than a Bachelor’s"),
    ],
)
def test_education_levels(answer, level):
    assert clean_education(answer) == level


def test_experience_in_words_becomes_a_number():
    answers = ["Less than 1 year", "7", "More than 50 years"]
    assert [clean_experience(answer) for answer in answers] == [0.5, 7, 50]


def test_cleaning_keeps_complete_full_time_answers_up_to_the_limit():
    row = {
        "Country": "India",
        "EdLevel": "Primary/elementary school",
        "YearsCodePro": "3",
        "Employment": "Employed full-time",
        "LanguageDesireNextYear": "Go;Python",
        "ConvertedComp": 20_000.0,
    }
    survey = pd.DataFrame(
        [row] * 400
        + [
            {**row, "Country": "Iceland"},
            {**row, "Employment": "Student"},
            {**row, "ConvertedComp": 250_001.0},
            {**row, "ConvertedComp": None},
        ]
    )
    cleaned = clean_survey(survey)
    assert cleaned["Country"].value_counts().to_dict() == {"India": 400, "Other": 1}
    assert set(cleaned["Language"]) == {"Go"}


def test_exchange_rates_come_from_yearly_answers_only():
    survey = pd.DataFrame(
        {
            "Country": ["India"] * 3,
            "CurrencySymbol": ["INR"] * 3,
            "CompFreq": ["Yearly", "Yearly", "Monthly"],
            "CompTotal": [7_000, 14_000, 7_000],
            "ConvertedComp": [100, 200, 1_200],
        }
    )
    assert find_currencies(survey, ["India", "Other"]) == {"India": ("INR", 70.0)}
