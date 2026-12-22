from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]


# Page configuration


st.set_page_config(page_title="NetSage AI", page_icon="🌐", layout="wide")


# Title


st.title("🌐 NetSage AI")
st.subheader("Network Troubleshooting & Responsible AI Dashboard")


# Load human review data


df = pd.read_csv(ROOT / "ai_results/human_review.csv").fillna("")
if df.empty:
    st.info("No cases to display.")
    st.stop()
reviewed = df.human_decision.isin(["Accepted", "Edited", "Rejected"]).sum()


# Calculate metrics


total_cases = len(df)

accepted = (df["human_decision"] == "Accepted").sum()

edited = (df["human_decision"] == "Edited").sum()

rejected = (df["human_decision"] == "Rejected").sum()

agreement_rate = accepted / reviewed * 100 if reviewed > 0 else 0


# Metrics


st.markdown("## Project Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Cases", total_cases)

with col2:
    st.metric("Accepted", accepted)

with col3:
    st.metric("Edited", edited)

with col4:
    st.metric("AI/Human Agreement", f"{agreement_rate:.1f}%")


# Decision breakdown


st.markdown("## Human Review Results")

decision_counts = df["human_decision"].value_counts()

st.bar_chart(decision_counts)


# Networking Domain Breakdown


st.markdown("## Networking Domain Breakdown")

domain_counts = df["concept"].value_counts()

st.bar_chart(domain_counts)


# Responsible AI Metrics


st.markdown("## 🛡️ Responsible AI")

correction_rate = edited / reviewed * 100 if reviewed > 0 else 0

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("AI/Human Agreement", f"{agreement_rate:.1f}%")

with col2:
    st.metric("Correction Rate", f"{correction_rate:.1f}%")

with col3:
    st.metric("Human Corrections", edited)

with col4:
    st.metric("Rejected", rejected)

st.info(
    "Human review is used to validate AI-generated "
    "network troubleshooting diagnoses. Edited cases "
    "record the human correction and reasoning."
)


# AI Correction Analysis


st.markdown("## ✏️ AI Correction Analysis")

corrections_df = df[df["human_decision"] == "Edited"]

correction_counts = corrections_df["concept"].value_counts()

if len(correction_counts) > 0:
    st.bar_chart(correction_counts)
else:
    st.info("No human corrections recorded yet.")


# AI vs Rule Checker


st.markdown("## 🤖 AI vs Rule Checker")

comparison_df = pd.read_csv(ROOT / "ai_results/ai_vs_rule_comparison.csv")

ai_accepted_count = (comparison_df["human_decision"] == "Accepted").sum()

ai_edited_count = (comparison_df["human_decision"] == "Edited").sum()

rule_fault_count = (comparison_df["rule_result"] == "FAULT DETECTED").sum()

rule_review_count = (comparison_df["rule_result"] == "REVIEW REQUIRED").sum()


col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("AI Accepted", ai_accepted_count)

with col2:
    st.metric("AI Edited", ai_edited_count)

with col3:
    st.metric("Rule Faults", rule_fault_count)

with col4:
    st.metric("Rule Deferred", rule_review_count)


comparison_chart = pd.DataFrame(
    {
        "Result": ["AI Accepted", "AI Edited", "Rule Fault", "Rule Deferred"],
        "Cases": [
            ai_accepted_count,
            ai_edited_count,
            rule_fault_count,
            rule_review_count,
        ],
    }
)

st.bar_chart(comparison_chart.set_index("Result"))


# Case Explorer


st.markdown("## 🔎 Case Explorer")

case_ids = df["case_id"].tolist()

selected_case = st.selectbox("Select a case", case_ids)

case = df[df["case_id"] == selected_case].iloc[0]


# Case Information


st.markdown("### Case Information")
source = pd.read_csv(ROOT / "data/cases.csv").set_index("case_id").loc[selected_case]
st.write(source.symptom)
st.code(source.show_outputs, language="text")

col1, col2 = st.columns(2)

with col1:
    st.write("**Case ID:**", case["case_id"])
    st.write("**Networking Concept:**", case["concept"])
    st.write("**Expected Fault:**", case["expected_fault"])

with col2:
    st.write(
        "**Review Status:**", "Reviewed" if case["human_decision"] else case["status"]
    )
    st.write("**Human Decision:**", case["human_decision"])


# AI Diagnosis


st.markdown("### 🤖 AI Diagnosis")

st.write(case["ai_root_cause"])

st.write("**Confidence:**", case["ai_confidence"])

st.write("**OSI Layer:**", case["ai_osi_layer"])

st.write("**Evidence:**", case["ai_evidence"])

st.write("**Next Command:**", case["ai_next_command"])

st.write("**AI Fix Steps:**", case["ai_fix_steps"])


# Human Review


st.markdown("### 👤 Human Review")

st.write("**Decision:**", case["human_decision"])

st.write("**Human Correction:**", case["human_correction"])

st.write("**Review Reason:**", case["review_reason"])


# Final Diagnosis


st.markdown("### ✅ Final Diagnosis")

st.write(case["final_diagnosis"])

st.markdown("### Rule evidence")
rule = comparison_df.loc[comparison_df.case_id == selected_case]
if len(rule) == 1:
    item = rule.iloc[0]
    st.write(item.rule_triggered, "·", item.rule_result)
    st.write(item.explanation)
else:
    st.warning("Refresh the rule comparison for this case.")
