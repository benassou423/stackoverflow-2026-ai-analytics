from pathlib import Path

import streamlit as st

st.set_page_config(page_title="Stack Overflow 2026 · AI coding assistants", layout="wide")

AXES = [("views/adoption.py", "Adoption"), ("views/trust.py", "Trust"), ("views/tools.py", "Tools"),
        ("views/use_cases.py", "Use cases"), ("views/governance.py", "Risks and governance")]

pages = [st.Page("views/dashboard.py", title="Dashboard", default=True)]
# An axis appears in the menu as soon as its branch is merged: its page is added only when its file exists.
pages += [st.Page(file, title=title) for file, title in AXES if (Path(__file__).parent / file).exists()]

page = st.navigation(pages)
page.run()
