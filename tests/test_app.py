from streamlit.testing.v1 import AppTest


def test_predict_page_shows_the_local_currency():
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    app.selectbox[0].select("India")
    app.button[0].click().run()
    assert not app.exception
    assert app.metric[0].value.startswith("INR ")
