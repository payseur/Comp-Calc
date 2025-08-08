import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# --- PAGE SETTINGS ---
st.set_page_config(
    page_title="A la carte",
    page_icon="📊",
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
checkbox_main_defaults = [False, False, False, False, True, True]     # primary checkbox
checkbox_secondary_defaults = [True, True, True, True, False, False]  # inside expander

# Safety check for matching lengths
n = len(titles)
if not (len(slider_defaults) == len(checkbox_main_defaults) == len(checkbox_secondary_defaults) == n):
    st.warning("One or more defaults arrays have the wrong length. Truncating to match.")
    slider_defaults = slider_defaults[:n]
    checkbox_main_defaults = checkbox_main_defaults[:n]
    checkbox_secondary_defaults = checkbox_secondary_defaults[:n]

# --- LAYOUT ---
left_col, right_col = st.columns([1, 3])
checkboxes = []  # list of tuples: (cb_main, cb_secondary)
inputs = []      # slider values

# LEFT COLUMN
with left_col:
    st.subheader("À la carte")

    for i, title in enumerate(titles):
        row = st.columns([0.2, 0.8])  # checkbox | expander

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
    bps_values = list(range(10, 55, 5))  # 10, 15, ..., 50
    bps_labels = [f"{i} bps" for i in bps_values]
    default_index = bps_values.index(35)  # default to 35 bps
    selected_bps_label = st.radio("", bps_labels, index=default_index)
    selected_bps = int(selected_bps_label.replace(" bps", ""))  # integer for math

    # Platform Fee Adjustment + controls
    st.subheader("Platform Fee Adjustment")
    platform_fee_profit = st.slider(
        label="Fee Adjustment (%)",
        min_value=0,
        max_value=100,
        value=60,  # default 60%
        step=1
    )

    # Apply flags (default True)
    apply_to_contract = st.checkbox("Apply to Contract", value=True)
    apply_to_revenue = st.checkbox("Apply to Revenue", value=True)
    apply_to_ebitda = st.checkbox("Apply to EBITDA", value=True)

# --- CALCULATIONS ---
adj = platform_fee_profit / 100.0

# sums from sliders
sum_main_checked = sum(val for (cb_main, _), val in zip(checkboxes, inputs) if cb_main)
sum_main_checked_not_back = sum(
    val for (cb_main, cb_secondary), val in zip(checkboxes, inputs) if cb_main and not cb_secondary
)

# Adjusted platform fees per toggle
contract_fee = (selected_bps * adj) if apply_to_contract else selected_bps
revenue_fee_selected = (selected_bps * adj) if apply_to_revenue else selected_bps
ebitda_fee_selected = (selected_bps * adj) if apply_to_ebitda else selected_bps

# Base Contract = (100 - sum(sliders where MAIN checkbox is checked)) + platform fee (adjusted if toggled)
base_contract = (100 - sum_main_checked) + contract_fee

# Total Revenue to AOG = platform fee (adjusted if toggled) + sum(sliders where MAIN checked)
total_revenue_aog = revenue_fee_selected + sum_main_checked

# Total EBITDA to AOG = platform fee (adjusted if toggled) + sum(sliders where MAIN checked AND secondary NOT checked)
total_ebitda_aog = ebitda_fee_selected + sum_main_checked_not_back

# --- RIGHT COLUMN ---
with right_col:
    # Metrics in one row
    m1, m2, m3 = st.columns(3)
    m1.metric("Base Contract", f"{base_contract}")
    m2.metric("Total Revenue to AOG", f"{total_revenue_aog}")
    m3.metric("Total EBITDA to AOG", f"{total_ebitda_aog}")

    # ---- Side-by-side graphs ----
    g_left, g_right = st.columns(2)

    bps_range = list(range(10, 55, 5))

    # Revenue sweep (apply adjustment to fee only if apply_to_revenue)
    revenue_values = [
        ((adj * bps) if apply_to_revenue else bps) + sum_main_checked
        for bps in bps_range
    ]

    # EBITDA sweep (apply adjustment to fee only if apply_to_ebitda)
    ebitda_values = [
        ((adj * bps) if apply_to_ebitda else bps) + sum_main_checked_not_back
        for bps in bps_range
    ]

    # Left graph: Revenue
    with g_left:
        fig_rev, ax_rev = plt.subplots()
        ax_rev.plot(bps_range, revenue_values, marker="o")
        ax_rev.axvline(selected_bps, color="gray", linestyle="--", alpha=0.7)
        ax_rev.set_xlabel("Platform Fee (bps)")
        ax_rev.set_ylabel("Total Revenue to AOG")
        ax_rev.set_title("Revenue vs Platform Fee")
        ax_rev.grid(True)

        # Highlight selected point
        if selected_bps in bps_range:
            idx = bps_range.index(selected_bps)
            ax_rev.plot(bps_range[idx], revenue_values[idx], marker="o", markersize=10, color="red")

        st.pyplot(fig_rev)

    # Right graph: EBITDA
    with g_right:
        fig_ebit, ax_ebit = plt.subplots()
        ax_ebit.plot(bps_range, ebitda_values, marker="o")
        ax_ebit.axvline(selected_bps, color="gray", linestyle="--", alpha=0.7)
        ax_ebit.set_xlabel("Platform Fee (bps)")
        ax_ebit.set_ylabel("Total EBITDA to AOG")
        ax_ebit.set_title("EBITDA vs Platform Fee")
        ax_ebit.grid(True)

        # Highlight selected point
        if selected_bps in bps_range:
            idx = bps_range.index(selected_bps)
            ax_ebit.plot(bps_range[idx], ebitda_values[idx], marker="o", markersize=10, color="red")

        st.pyplot(fig_ebit)

