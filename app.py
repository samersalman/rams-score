"""
Streamlit UI for the RAMS Score app.
"""

import streamlit as st
import pandas as pd
from collections import OrderedDict
from config import VARIABLES, MODEL_NAME, RISK_LEVELS
from prediction import compute_prediction

st.set_page_config(page_title=MODEL_NAME, layout="wide")

st.title(MODEL_NAME)
st.markdown("Enter patient data below, then click **Calculate** to compute the RAMS score.")

# --- Build grouped variable structure ---
groups = OrderedDict()
for var in VARIABLES:
    group = var.get("group", "General")
    groups.setdefault(group, []).append(var)

# --- Input Form ---
inputs = {}

with st.form("prediction_form"):
    for group_name, group_vars in groups.items():
        with st.expander(group_name, expanded=True):
            cols = st.columns(2)
            for i, var in enumerate(group_vars):
                col = cols[i % 2]
                with col:
                    if var["type"] == "continuous":
                        inputs[var["name"]] = st.number_input(
                            var["label"],
                            min_value=float(var["min"]),
                            max_value=float(var["max"]),
                            value=float(var["default"]),
                            step=float(var["step"]),
                            key=var["name"],
                        )
                    elif var["type"] == "categorical":
                        options = list(var["options"].keys())
                        selected = st.selectbox(
                            var["label"],
                            options=options,
                            key=var["name"],
                        )
                        inputs[var["name"]] = var["options"][selected]

    submitted = st.form_submit_button("Calculate", type="primary", use_container_width=True)

# --- Results ---
if submitted:
    result = compute_prediction(inputs)
    score = result["score"]

    st.divider()
    st.subheader("Result")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="RAMS Score (1-10)", value=f"{score}")
    with col2:
        st.markdown(f"### :{result['risk_color']}[{result['risk_label']}]")
    with col3:
        st.metric(label="24-Hour Survival", value=f"{result['survival_24h']}%")

    # --- Risk level reference table ---
    st.subheader("Risk Level Reference")
    ref_rows = []
    for level in RISK_LEVELS:
        if level["max_score"] == 10:
            score_range = "\u2265 7"
        elif level["max_score"] == level.get("min_score", level["max_score"]):
            score_range = str(level["max_score"])
        else:
            prev_max = 0
            idx = RISK_LEVELS.index(level)
            if idx == 0:
                score_range = f"\u2264 {level['max_score']}"
            else:
                score_range = str(level["max_score"])
        ref_rows.append({
            "RAMS Score": score_range,
            "Risk Level": level["label"],
            "24-Hour Survival": f"{level['survival_24h']}%",
        })
    ref_df = pd.DataFrame(ref_rows)

    # Highlight the current row
    def highlight_current(row):
        if row["Risk Level"] == result["risk_label"]:
            return ["background-color: #2d4a3e"] * len(row)
        return [""] * len(row)

    st.dataframe(
        ref_df.style.apply(highlight_current, axis=1),
        use_container_width=True,
        hide_index=True,
    )

    # --- Component Breakdown ---
    st.subheader("Component Breakdown")

    components = result["components"]
    rows = []
    for c in components:
        rows.append({
            "Component": c["label"],
            "Condition": c["condition"],
            "Met?": "Yes" if c["met"] else "No",
            "Raw Points": c["raw_points"] if c["met"] else 0,
            "log(1 + x/100)": round(c["log_contribution"], 4),
        })

    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)

    # --- Bar chart of active components ---
    st.subheader("Active Components")
    active = [c for c in components if c["met"]]
    if active:
        chart_df = pd.DataFrame({
            "Component": [c["label"] for c in active],
            "log Contribution": [round(c["log_contribution"], 4) for c in active],
        })
        chart_df = chart_df.sort_values("log Contribution", key=abs, ascending=True)
        chart_df = chart_df.set_index("Component")
        st.bar_chart(chart_df, horizontal=True)
    else:
        st.info("No threshold conditions are met with the current inputs.")
