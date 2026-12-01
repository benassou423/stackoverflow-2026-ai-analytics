# Stack Overflow Developer Survey 2026: AI coding assistants at work

Final project of the ECE Data Visualisation module: a Streamlit analytics app on the Stack Overflow
Developer Survey 2026, built for an IT services company of the French market that is equipping its
engineering teams with coding assistants. It opens on one message, backed by filters the reader can
change (countries, organisation size, experience), and offers an optional comparison with the 2025 survey.

The app is deployed on Streamlit Community Cloud: https://so2026-ai-coding-assistants.streamlit.app . It downloads the survey files on its first start, so the first page can take about a minute.

Five pages then go deeper, one per axis and per member of the group:

| Page | Owner | The reader's question |
| --- | --- | --- |
| Adoption | Martin Cuziat | Who already uses AI tools at work, which kind, how often? |
| Trust | Benjamin Assouline | How far do respondents trust what the assistants produce? |
| Tools | Alexandre Ouillon | Which assistants and model vendors should be shortlisted? |
| Use cases | Matisse Garlot | For which tasks does AI help, and where is it refused? |
| Risks and governance | Lauris Pepin | What goes wrong, how is output checked, how do organisations frame AI use? |

## Run it

From a fresh clone, in a terminal:

```bash
uv sync                           # creates .venv and installs the pinned dependencies
uv run python get_data.py         # downloads the four survey files into data/ (once, about 260 MB)
uv run streamlit run app.py       # starts the app on http://localhost:8501
uv run python -m checks           # checks the logic against the reference figures, without the app
```

The app also downloads the data by itself when a file is missing, so a deployed copy works with an empty
`data/` folder. The data is never committed.

## Files

| File | Role |
| --- | --- |
| `app.py` | Entry point: page configuration and menu of the six pages |
| `views/dashboard.py` | The main dashboard: filters, message, comparison with 2025, population and method |
| `views/adoption.py`, `trust.py`, `tools.py`, `use_cases.py`, `governance.py` | The five axis pages |
| `ui.py` | Streamlit helpers shared by the pages: cached data, shared filter, captions, bar chart |
| `logic/data.py` | Files, download, population of respondents in work, derived columns |
| `logic/harmonise.py` | The 2025 answers brought to the 2026 form |
| `logic/common.py` | Filters and share computations, minimum number of respondents |
| `logic/dashboard.py` | Indicators of the main dashboard |
| `logic/adoption.py`, `trust.py`, `tools.py`, `usecases.py`, `governance.py` | The analysis of each axis |
| `get_data.py` | Downloads the survey files into `data/` |
| `checks/` | Assert-based checks of the logic, run in a terminal |
| `notebooks/` | Exploration of the 2026 file, comparison with 2025 |
| `docs/` | Framing, architecture, harmonisation, decisions |
| `data/` | The survey files, downloaded, never committed |

## Documents

- [`docs/FRAMING.md`](docs/FRAMING.md): sponsor, message, population, rigour rules, mockup
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md): files, functions, flow of the data, cache, session data
- [`docs/HARMONISATION.md`](docs/HARMONISATION.md): how 2025 is brought to the 2026 form
- [`docs/DECISIONS.md`](docs/DECISIONS.md): design decisions of the dashboard
- [`docs/axes/`](docs/axes/): one note per axis: finding, who was asked, filters, views, what was checked
