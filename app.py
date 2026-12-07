
import streamlit as st
import pandas as pd
import requests
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

# ----------------------------------
# MODEL 5A FOOTBALL APPLICATION
# ----------------------------------

st.set_page_config(
    page_title="Model 5A Football",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="collapsed"
)

API_URL = "https://api.football-data.org/v4/matches"
LOCAL_TZ = ZoneInfo("Pacific/Guadalcanal")

LEAGUES = {
    "PL": "Premier League",
    "BL1": "Bundesliga",
    "PD": "La Liga",
    "SA": "Serie A",
    "FL1": "Ligue 1"
}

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

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Match Analysis", "Performance", "Settings"]
)

st.sidebar.subheader("Model 5A Rules")
st.sidebar.write("1. Both teams average at least 1.0 goals")
st.sidebar.write("2. At least 8 of last 10 league H2Hs Over 1.5")
st.sidebar.write("3. Both teams scored in at least 4 of last 5")

# ----------------------------------
# DATE RANGE
# ----------------------------------

def get_date_range():
    today = datetime.now(LOCAL_TZ).date()
    last_day = today + timedelta(days=6)

    return today.isoformat(), last_day.isoformat()


# ----------------------------------
# FOOTBALL-DATA API
# ----------------------------------

@st.cache_data(ttl=21600, show_spinner=False)
def get_fixtures(api_token, date_from, date_to):

    response = requests.get(
        API_URL,
        headers={
            "X-Auth-Token": api_token
        },
        params={
            "competitions": ",".join(LEAGUES.keys()),
            "dateFrom": date_from,
            "dateTo": date_to
        },
        timeout=30
    )

    if response.status_code != 200:
        raise Exception(
            f"API error {response.status_code}: "
            f"{response.text[:400]}"
        )

    result = response.json()

    return result.get("matches", [])


# ----------------------------------
# HEAD-TO-HEAD API TEST
# ----------------------------------

@st.cache_data(ttl=3600, show_spinner=False)
def get_head_to_head(api_token, match_id):

    url = f"https://api.football-data.org/v4/matches/{match_id}/head2head"

    response = requests.get(
        url,
        headers={"X-Auth-Token": api_token},
        params={"limit": 10},
        timeout=30
    )

    if response.status_code != 200:
        raise Exception(
            f"H2H API error {response.status_code}: "
            f"{response.text[:400]}"
        )

    return response.json()

# ----------------------------------
# FORMAT FIXTURE DATA
# ----------------------------------

def format_fixtures(matches):

    rows = []

    for match in matches:

        utc_date = datetime.fromisoformat(
            match["utcDate"].replace("Z", "+00:00")
        )

        local_date = utc_date.astimezone(LOCAL_TZ)

        rows.append({
            "Date": local_date.strftime("%a, %d %b %Y"),
            "Kickoff (Solomon Islands)": local_date.strftime("%H:%M"),
            "League": match.get("competition", {}).get(
                "name", "Unknown"
            ),
            "Home Team": match.get("homeTeam", {}).get(
                "name", "Unknown"
            ),
            "Away Team": match.get("awayTeam", {}).get(
                "name", "Unknown"
            ),
            "Status": match.get("status", "Unknown"),
            "Match ID": match.get("id")
        })

    df = pd.DataFrame(rows)

    if not df.empty:
        df = df.sort_values(
            ["Date", "Kickoff (Solomon Islands)"]
        ).reset_index(drop=True)

    return df


# ----------------------------------
# DASHBOARD
# ----------------------------------

if page == "Dashboard":

    st.subheader("Seven-Day Fixture Dashboard")

    today, last_day = get_date_range()

    st.caption(
        f"Fixture period: {today} to {last_day}"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Fixture period", "7 days")
    col2.metric("Leagues", "5")
    col3.metric("Prediction market", "Over 1.5")

    st.divider()

    if "FOOTBALL_DATA_TOKEN" not in st.secrets:

        st.error(
            "Football-Data API token not found. "
            "Check Streamlit Settings > Secrets."
        )

    else:

        token = st.secrets["FOOTBALL_DATA_TOKEN"]

        if st.button(
            "Refresh Fixtures",
            use_container_width=True
        ):
            get_fixtures.clear()

        try:

            with st.spinner("Loading upcoming football fixtures..."):

                matches = get_fixtures(
                    token,
                    today,
                    last_day
                )

            df = format_fixtures(matches)

            if df.empty:

                st.warning(
                    "No fixtures were returned for this period."
                )

            else:

                st.success(
                    f"{len(df)} fixtures retrieved successfully."
                )

                selected_league = st.selectbox(
                    "Select League",
                    ["All Leagues"] +
                    sorted(df["League"].unique().tolist())
                )

                if selected_league != "All Leagues":
                    df = df[
                        df["League"] == selected_league
                    ]

                selected_date = st.selectbox(
                    "Select Date",
                    ["All Dates"] +
                    df["Date"].unique().tolist()
                )

                if selected_date != "All Dates":
                    df = df[df["Date"] == selected_date]

                st.dataframe(
                    df.drop(columns=["Match ID"]),
                    use_container_width=True,
                    hide_index=True
                )

                st.caption(
                    "Kickoff times are displayed in "
                    "Pacific/Guadalcanal (UTC+11)."
                )

        except Exception as error:

            st.error(f"Unable to retrieve fixtures: {error}")

# ----------------------------------
# MATCH ANALYSIS
# ----------------------------------

elif page == "Match Analysis":

    st.subheader("Manual Match Analysis")

    st.info(
        "Automatic historical match analysis "
        "will be connected after fixture testing."
    )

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
        "League H2H Over 1.5 count (out of 10)",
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

    if st.button(
        "Analyse Match",
        use_container_width=True
    ):

        filter1 = (
            home_avg >= 1.0 and away_avg >= 1.0
        )

        filter2 = h2h_over >= 8

        filter3 = (
            home_btts >= 4 and away_btts >= 4
        )

        st.divider()

        st.write(
            "Filter 1 — Scoring average:",
            "PASS" if filter1 else "FAIL"
        )

        st.write(
            "Filter 2 — H2H history:",
            "PASS" if filter2 else "FAIL"
        )

        st.write(
            "Filter 3 — Recent scoring:",
            "PASS" if filter3 else "FAIL"
        )

        if filter1 and filter2 and filter3:
            st.success("QUALIFIED — Model 5A")
        else:
            st.error("NOT QUALIFIED")

# ----------------------------------
# PERFORMANCE
# ----------------------------------

elif page == "Performance":

    st.subheader("Model Performance")

    st.info(
        "Prediction history, actual results "
        "and hit-rate calculations will be added next."
    )

# ----------------------------------
# SETTINGS
# ----------------------------------

elif page == "Settings":

    st.subheader("Model Settings")

    st.write("Model: Model 5A")
    st.write("Market: Over 1.5 Goals")
    st.write("Scoring average: Minimum 1.0")
    st.write("H2H: Minimum 8 of 10")
    st.write("Recent scoring: Minimum 4 of 5")
    st.write("Fixture window: 7 days")
    st.write("Timezone: Pacific/Guadalcanal")
    st.write("Data provider: Football-Data.org")
