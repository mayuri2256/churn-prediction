"""Smoke test for the Streamlit app:  python tests_app.py"""
from pathlib import Path
from streamlit.testing.v1 import AppTest

at = AppTest.from_file(str(Path(__file__).parent / "app.py"), default_timeout=60).run()
assert not at.exception, at.exception
at.button[0].click().run()
assert not at.exception, at.exception
print("App OK. Prediction shown:", [m.value for m in at.metric][:2])
