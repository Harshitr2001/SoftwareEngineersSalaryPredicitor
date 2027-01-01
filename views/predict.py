import streamlit as st

from salary.model import EDUCATION_LEVELS, MAX_YEARS, SalaryModel, load

load_model = st.cache_resource(load, show_spinner="Loading the model…")


def show_estimate(model: SalaryModel, country: str, dollars: float) -> None:
    code, rate = model.currencies.get(country, ("USD", 1.0))
    with st.container(border=True):
        st.metric("Estimated salary per year", f"{code} {dollars * rate:,.0f}")
        if code != "USD":
            st.write(f"About USD {dollars:,.0f}, at the survey’s 2020 exchange rate.")
        st.caption(
            f"For {country}, estimates were off by about USD {model.typical_errors[country]:,.0f} "
            "on average for survey answers the model had not seen."
        )


def show() -> None:
    st.title("Developer’s Salary Prediction")
    st.write(
        "Estimate what a full-time developer earned in 2020, based on the "
        "Stack Overflow Developer Survey."
    )

    try:
        model = load_model()
    except (FileNotFoundError, RuntimeError) as error:
        st.error(f"The model could not be loaded. Run `train.py` first. ({error})")
        return

    with st.form("details"):
        country = st.selectbox(
            "Country", model.countries, index=model.countries.index("United States")
        )
        education = st.selectbox("Education level", EDUCATION_LEVELS, index=1)
        language = st.selectbox(
            "Programming language you want to work with",
            model.languages,
            index=model.languages.index("Python"),
        )
        years = st.slider("Years of professional experience", 0, MAX_YEARS, 3)
        submitted = st.form_submit_button("Predict salary", type="primary")

    if submitted:
        show_estimate(model, country, model.predict(country, education, years, language))
