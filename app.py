import streamlit as st

st.set_page_config(page_title="Stack Overflow 2026 · AI coding assistants", layout="wide")

page = st.navigation([
    st.Page("views/dashboard.py", title="Dashboard", default=True),
    st.Page("views/adoption.py", title="Adoption"),
    st.Page("views/trust.py", title="Trust"),
    st.Page("views/tools.py", title="Tools"),
    st.Page("views/use_cases.py", title="Use cases"),
    st.Page("views/governance.py", title="Risks and governance"),
])
page.run()
