import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# --- PAGE SETTINGS ---
st.set_page_config(
    page_title="A la carte",
    page_icon="🟧",
    layout="wide"
)

# --- HIDE STREAMLIT DEFAULT UI ---
hide_streamlit_style = """
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    </style>
"""
st.markdown(hide_streamlit_style, unsafe_allow_html=True)

# --- APP TITLE ---
st.title("Sole Advisor / Small Shop")

# --- TITLES & DEFAULTS ---
titles = [
    "Ability to participate in Legacy Ownership",
    "Ability to participate in company-wide Bonus Pools",
    "Ability to participate in affiliate Bonus Pools",
    "Included in AOG Recognition and Incentive Trips",
    "Use AOG Wealth RIA for Compliance, Suitability, Billing & Payroll",
    "Stock In AOG and Overhead and Marketing"
]

slider_defaults = [3, 6, 6, 3, 6, 8]
checkbox_main_defaults = [False, False, False, False, True, True]
checkbox_secondary_defaults = [True, True, True, True, False, False]

# Safety check
n = len(titles)
if not (len(slider_defaults) == len(checkbox_main_defaults) == len(checkbox_secondary_defaults) == n):
    st.warning("One or more defaults arrays have the wrong length. Truncating to match.")
    slider_defaults = slider_defaults[:n]
    checkbox_main_defaults = checkbox_main_defaults[:n]
    checkbox_secondary_defaults = checkbox_secondary_defaults[:n]

# --- LAYOUT ---
left_col, right_col = st.columns([1, 3])
checkboxes = []
inputs = []

# --- LEFT COLUMN ---
with left_col:
    st.subheader("À la carte")

    for i, title in enumerate(titles):
        row = st.columns([0.2, 0.8])
        with row[0]:
            cb_main = st.checkbox("", key=f"cb_main_{i}", value=checkbox_main_defaults[i])
        with row[1]:
            with st.expander(title, expanded=False):
                cb_secondary = st.checkbox(
                    "Back to Advisor",
                    key=f"cb_secondary_{i}",
                    value=checkbox_secondary_defaults[i]
                )
                slider = st.slider(
                    label="Percent",
                    min_value=0,
                    max_value=10,
                    value=int(slider_defaults[i]),
                    step=1,
                    key=f"slider_{i}"
                )

        checkboxes.append((cb_main, cb_secondary))
        inputs.append(slider)

    st.subheader("Platform Fee")
    bps_values = list(range(10, 55, 5))
    bps_labels = [f"{i} bps" for i in bps_values]
    default_index = bps_values.index(35)
    selected_bps_label = st.radio("", bps_labels, index=default_index)
    selected_bps = int(selected_bps_label.replace(" bps", ""))

    st.subheader("Contract Settings")
    base_contract_start = st.number_input(
        label="Base Contract Start",
        min_value=0,
        max_value=1000,
        value=114,
        step=1
    )

# --- CALCULATIONS ---
sum_main_checked = sum(val for (cb_main, _), val in zip(checkboxes, inputs) if cb_main)
sum_main_checked_not_back = sum(
    val for (cb_main, cb_secondary), val in zip(checkboxes, inputs)
    if cb_main and not cb_secondary
)

# Metrics
base_contract = base_contract_start - sum_main_checked
total_revenue_aog = selected_bps + sum_main_checked
total_ebitda_aog = selected_bps + sum_main_checked_not_back

# --- RIGHT COLUMN ---
with right_col:
    m1, m2, m3 = st.columns(3)
    m1.metric("Base Contract", f"{base_contract}")
    m2.metric("Total Revenue to AOG", f"{total_revenue_aog}")
    m3.metric("Total Revenue AOG keeps", f"{total_ebitda_aog}")

    g_left, g_right = st.columns(2)
    bps_range = list(range(10, 55, 5))

    revenue_values = [
        bps + sum_main_checked
        for bps in bps_range
    ]

    ebitda_values = [
        bps + sum_main_checked_not_back
        for bps in bps_range
    ]

    with g_left:
        fig_rev, ax_rev = plt.subplots()
        ax_rev.plot(bps_range, revenue_values, marker="o")
        ax_rev.axvline(selected_bps, color="gray", linestyle="--", alpha=0.7)
        ax_rev.set_xlabel("Platform Fee (bps)")
        ax_rev.set_ylabel("Total Revenue to AOG")
        ax_rev.set_title("Revenue vs Platform Fee")
        ax_rev.grid(True)
        if selected_bps in bps_range:
            idx = bps_range.index(selected_bps)
            ax_rev.plot(bps_range[idx], revenue_values[idx], marker="o", markersize=10, color="red")
        st.pyplot(fig_rev)

    with g_right:
        fig_ebit, ax_ebit = plt.subplots()
        ax_ebit.plot(bps_range, ebitda_values, marker="o")
        ax_ebit.axvline(selected_bps, color="gray", linestyle="--", alpha=0.7)
        ax_ebit.set_xlabel("Platform Fee (bps)")
        ax_ebit.set_ylabel("Revenue AOG Keeps")
        ax_ebit.set_title("Revenue AOG Keeps vs Platform Fee")
        ax_ebit.grid(True)
        if selected_bps in bps_range:
            idx = bps_range.index(selected_bps)
            ax_ebit.plot(bps_range[idx], ebitda_values[idx], marker="o", markersize=10, color="red")
        st.pyplot(fig_ebit)

