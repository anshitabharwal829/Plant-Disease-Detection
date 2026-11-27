"""Run every page of the Streamlit app headlessly."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "main.py")


@pytest.mark.parametrize("page", ["Diagnose", "Batch analysis", "History", "Disease library", "About the model"])
def test_page_renders(page):
    app = AppTest.from_file(APP, default_timeout=120).run()
    app.sidebar.radio[0].set_value(page).run()
    assert not app.exception
