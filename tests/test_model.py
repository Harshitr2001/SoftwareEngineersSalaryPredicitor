import pytest

from salary.model import EDUCATION_LEVELS, load

BACHELOR = "Bachelor’s degree"


@pytest.fixture(scope="module")
def model():
    return load()


def test_every_choice_in_the_form_gives_a_plausible_salary(model):
    for country in model.countries:
        for language in model.languages:
            assert 0 < model.predict(country, BACHELOR, 3, language) <= 250_000
    for education in EDUCATION_LEVELS:
        assert model.predict("India", education, 0, "Python") > 0


def test_unknown_country_is_treated_as_other(model):
    expected = model.predict("Other", BACHELOR, 3, "Python")
    assert model.predict("Atlantis", BACHELOR, 3, "Python") == expected


@pytest.mark.parametrize(
    ("education", "years", "language"),
    [("Wizard school", 3, "Python"), (BACHELOR, 3, "COBOL"), (BACHELOR, -1, "Python")],
)
def test_other_unknown_values_are_refused(model, education, years, language):
    with pytest.raises(ValueError):
        model.predict("India", education, years, language)


def test_forest_beats_the_simple_baselines(model):
    mae = model.metrics["MAE"]
    assert mae["Random forest"] < mae["Country median"] < mae["Overall median"]
