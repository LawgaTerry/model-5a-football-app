
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Model 5A Football",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# -------------------------------
# MODEL 5A FOOTBALL APP
# -------------------------------

st.markdown("""
<style>
.block-container {
    padding-top: 1.2rem;
    padding-bottom: 2rem;
    max-width: 1100px;
}
[data-testid="stMetric"] {
    background: rgba(128,128,128,0.08);
    padding: 14px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

st.title("⚽ MODEL 5A")
st.caption("Over 1.5 Goals Prediction System")

st.info("Initial application version — live fixtures and historical data will be connected next.")

# Sidebar navigation
page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Match Analysis", "Performance", "Settings"]
)

# Model rules
st.sidebar.subheader("Model 5A Rules")
st.sidebar.write("1. Both teams score average ≥ 1.0")
st.sidebar.write("2. H2H Over 1.5 ≥ 80% from 10 matches")
st.sidebar.write("3. Both teams scored in ≥ 4 of last 5")

if page == "Dashboard":

    st.subheader("Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric("Fixtures", "—")
    col2.metric("Qualified", "—")
    col3.metric("Hit Rate", "—")

    st.divider()

    st.subheader("Today's Qualified Matches")

    st.write("No live fixture data connected yet.")

    st.caption(
        "Only matches passing all three Model 5A filters "
        "will appear here."
    )

elif page == "Match Analysis":

    st.subheader("Match Analysis")

    home_team = st.text_input("Home Team")
    away_team = st.text_input("Away Team")

    st.write("Enter the statistics below to test a match.")

    home_avg = st.number_input(
        "Home team goals scored average",
        min_value=0.0,
        value=1.0,
        step=0.1
    )

    away_avg = st.number_input(
        "Away team goals scored average",
        min_value=0.0,
        value=1.0,
        step=0.1
    )

    h2h_over = st.number_input(
        "H2H Over 1.5 count (out of 10)",
        min_value=0,
        max_value=10,
        value=8
    )

    home_btts = st.number_input(
        "Home team scored in last 5 matches",
        min_value=0,
        max_value=5,
        value=4
    )

    away_btts = st.number_input(
        "Away team scored in last 5 matches",
        min_value=0,
        max_value=5,
        value=4
    )

    if st.button("Analyse Match", use_container_width=True):

        filter1 = home_avg >= 1.0 and away_avg >= 1.0
        filter2 = h2h_over >= 8
        filter3 = home_btts >= 4 and away_btts >= 4

        st.divider()
        st.subheader("Analysis Results")

        st.write("Filter 1 — Current-season scoring:",
                 "PASS" if filter1 else "FAIL")

        st.write("Filter 2 — H2H history:",
                 "PASS" if filter2 else "FAIL")

        st.write("Filter 3 — Recent scoring:",
                 "PASS" if filter3 else "FAIL")

        if filter1 and filter2 and filter3:
            st.success("QUALIFIED — Model 5A")
        else:
            st.error("NOT QUALIFIED — Match failed one or more filters")

elif page == "Performance":

    st.subheader("Model Performance")

    st.write("Historical prediction tracking will be added in a later version.")

    st.metric("Predictions recorded", "0")
    st.metric("Successful predictions", "0")
    st.metric("Hit rate", "—")

elif page == "Settings":

    st.subheader("Settings")

    st.write("Model: Model 5A")
    st.write("Market: Over 1.5 Goals")
    st.write("H2H sample: 10 previous league meetings")
    st.write("Minimum H2H success: 80%")
    st.write("Recent form: Both teams scored in 4 of last 5")
