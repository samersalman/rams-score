# CLAUDE.md — RAMS Score Prediction App

## What This Is

A clinical risk scoring tool that computes the **RAMS (Risk Assessment and Mortality Score)** for trauma patients. It takes 11 patient input variables and produces a 1–10 risk score with predicted 24-hour survival rate.

## Run the App

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Architecture

Three-layer design — keep it this way:

| File | Role |
|---|---|
| `config.py` | All variable definitions, risk levels, and model metadata |
| `prediction.py` | Pure scoring logic (`compute_prediction`). No UI code here. |
| `app.py` | Streamlit UI. Reads config, collects inputs, calls prediction. |

Data flows: **config → app (builds form) → prediction (computes score) → app (displays results)**

## Conventions

- **Snake_case** for variables and functions
- **UPPERCASE** for constants (`MODEL_NAME`, `VARIABLES`, `RISK_LEVELS`)
- New input variables go in `config.py` VARIABLES list — the UI generates dynamically from it
- Keep `prediction.py` free of Streamlit imports — it should stay a pure computation module
- Use descriptive clinical naming (e.g. `systolic_bp`, `gcs`, `resp_rate`)

## Scoring Algorithm (14 Components A–N)

- Each component is a threshold-based condition with raw point values
- Points are log-transformed: `log(1 + x/100)`
- Final score: `max(1, min(10, round(sum_of_logs + 2)))`
- Risk levels: Low (1–4), Moderate (5), High (6), Highest (7–10)

## Key Decisions

- No database — stateless, all computation is in-memory
- Streamlit handles the web server — no separate backend needed
- `requirements.txt` only lists `streamlit` (pandas comes as a dependency)
- Remote origin: `https://github.com/samersalman/rams-score.git`
