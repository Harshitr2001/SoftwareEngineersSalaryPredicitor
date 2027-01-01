import altair as alt
import pandas as pd
import streamlit as st

from salary.data import clean_survey, read_survey

MARK_COLOR = "#2a78d6"
MIN_ANSWERS = 20


@st.cache_data(show_spinner="Reading the survey…")
def load_answers() -> pd.DataFrame:
    return clean_survey(read_survey())


def summarise(answers: pd.DataFrame, column: str) -> pd.DataFrame:
    """Mean salary per group, leaving out groups too small to say anything."""
    summary = answers.groupby(column)["Salary"].agg(Mean="mean", Answers="count").reset_index()
    return summary[summary["Answers"] >= MIN_ANSWERS]


def tooltip(column: str, title: str) -> list[alt.Tooltip]:
    return [
        alt.Tooltip(column, title=title),
        alt.Tooltip("Mean", title="Mean salary", format="$,.0f"),
        alt.Tooltip("Answers", format=","),
    ]


def bar_chart(data: pd.DataFrame, category: str, value: str, title: str, unit: str) -> alt.Chart:
    return (
        alt.Chart(data)
        .mark_bar(color=MARK_COLOR, cornerRadiusEnd=4)
        .encode(
            x=alt.X(value, title=title, axis=alt.Axis(format=unit, tickCount=5)),
            y=alt.Y(category, sort="-x", title=None, axis=alt.Axis(labelLimit=180)),
            tooltip=tooltip(category, category),
        )
        .properties(height=alt.Step(26))
    )


def experience_chart(data: pd.DataFrame) -> alt.LayerChart:
    base = alt.Chart(data).encode(
        x=alt.X(
            "YearsCodePro",
            title="Years of professional experience",
            axis=alt.Axis(grid=False),
        ),
        y=alt.Y("Mean", title="Mean salary (USD)", axis=alt.Axis(format="$,.0f", tickCount=5)),
    )
    hover = alt.selection_point(
        fields=["YearsCodePro"], nearest=True, on="pointerover", empty=False
    )
    points = (
        base.mark_circle(size=80, color=MARK_COLOR)
        .encode(
            opacity=alt.condition(hover, alt.value(1), alt.value(0)),
            tooltip=tooltip("YearsCodePro", "Years"),
        )
        .add_params(hover)
    )
    return base.mark_line(color=MARK_COLOR, strokeWidth=2) + points


def show() -> None:
    st.title("Explore Software Engineer Salaries")
    try:
        answers = load_answers()
    except FileNotFoundError:
        st.error("survey_results_public.csv is missing from the project folder.")
        return

    st.write(
        f"Stack Overflow Developer Survey 2020: {len(answers):,} full-time developers who "
        f"reported up to USD 250,000 a year. Groups with fewer than {MIN_ANSWERS} answers "
        "are left out."
    )
    by_country = summarise(answers, "Country")
    by_experience = summarise(answers, "YearsCodePro")
    by_language = summarise(answers, "Language")

    st.subheader("Answers by country")
    st.altair_chart(bar_chart(by_country, "Country", "Answers", "Number of answers", ",d"))

    st.subheader("Mean salary by country")
    st.altair_chart(bar_chart(by_country, "Country", "Mean", "Mean salary (USD)", "$,.0f"))

    st.subheader("Mean salary by experience")
    st.altair_chart(experience_chart(by_experience))

    st.subheader("Mean salary by language")
    st.caption("The first language each person listed as one they want to work with next year.")
    st.altair_chart(bar_chart(by_language, "Language", "Mean", "Mean salary (USD)", "$,.0f"))

    with st.expander("Show the numbers"):
        for table in (by_country, by_experience, by_language):
            st.dataframe(table.round({"Mean": 0}), hide_index=True)
