import streamlit as st

from views import explore, predict

st.set_page_config(page_title="Developer Salary Prediction", page_icon=":material/payments:")

st.navigation(
    [
        st.Page(
            predict.show,
            title="Predict",
            icon=":material/calculate:",
            url_path="predict",
            default=True,
        ),
        st.Page(
            explore.show,
            title="Explore",
            icon=":material/bar_chart:",
            url_path="explore",
        ),
    ]
).run()
