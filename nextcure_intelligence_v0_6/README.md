# NextCure Intelligence System v0.6

Streamlit MVP for the NextCure CEO Intelligence dashboard.

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## v0.6 additions

- Market regime engine
- Market window score engine
- Strategy timing engine
- Scenario outlook engine
- Catalyst intelligence upgrade with phase, positioning, and meaning
- Future ingestion hook preserved for eventual IR/news/ClinicalTrials.gov/SEC scraping

## CTO note

Catalysts are curated in this MVP for quality control, but this should not remain manual long term. The catalyst schema is intentionally structured so future parsers and APIs can populate the same tables without changing the CEO-facing UI.
