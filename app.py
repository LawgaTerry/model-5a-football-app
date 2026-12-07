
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
# ----------------------------------
# MODEL 5A - CUSTOM WEB DESIGN
# ----------------------------------

st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(
        135deg,
        #101B32 0%,
        #172B4D 55%,
        #203D63 100%
    );
    color: #FFFFFF;
}

/* Main headings */
h1, h2, h3 {
    color: #FFFFFF !important;
    font-weight: 900 !important;
    letter-spacing: 0.5px;
}

/* General text */
p, label, .stMarkdown, .stText {
    font-weight: 600;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #0B1426;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
    font-weight: 600;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(90deg, #0878E8, #00A6C7);
    color: white !important;
    font-weight: 800 !important;
    border: none;
    border-radius: 10px;
    padding: 10px 18px;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #00B894;
    color: white !important;
    border: none;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #203858;
    padding: 16px;
    border-radius: 12px;
    border: 1px solid #36577D;
}

[data-testid="stMetricLabel"] {
    color: #B8D0EF !important;
    font-weight: 700;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-weight: 900;
}

/* Data tables */
[data-testid="stDataFrame"] {
    border: 1px solid #426187;
    border-radius: 10px;
}

/* Select boxes and inputs */
.stSelectbox, .stDateInput, .stTextInput {
    font-weight: 700;
}

/* Dividers */
hr {
    border-color: #426187;
}

/* Success messages */
[data-testid="stAlert"] {
    border-radius: 10px;
    font-weight: 700;
}

</style>
""", unsafe_allow_html=True)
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

                # ----------------------------------
                # MATCH CARDS
                # ----------------------------------

                st.markdown("### ⚽ Upcoming Matches")

                for _, match in df.iterrows():

                    st.markdown(f"""
                    <div style="
                        background: linear-gradient(135deg, #203858, #142943);
                        padding: 18px;
                        border-radius: 14px;
                        border: 1px solid #426187;
                        margin-bottom: 14px;
                    ">

                        <div style="
                            color: #65C8FF;
                            font-size: 13px;
                            font-weight: 800;
                            margin-bottom: 12px;
                        ">
                            {match['League']}
                        </div>

                        <div style="
                            display: flex;
                            justify-content: space-between;
                            color: white;
                            font-size: 17px;
                            font-weight: 900;
                        ">
                            <div>{match['Home Team']}</div>
                            <div style="color: #F5C66D;">VS</div>
                            <div>{match['Away Team']}</div>
                        </div>

                        <hr style="border-color: #426187;">

                        <div style="
                            display: flex;
                            justify-content: space-between;
                            color: #B8D0EF;
                            font-size: 12px;
                            font-weight: 700;
                        ">
                            <span>📅 {match['Date']}</span>
                            <span>🕒 {match['Kickoff (Solomon Islands)']} SBT</span>
                        </div>

                    </div>
                    """, unsafe_allow_html=True)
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

    st.subheader("Automatic H2H Data Test")

    if "FOOTBALL_DATA_TOKEN" not in st.secrets:
        st.error("Football-Data token not found in Streamlit Secrets.")

    else:
        token = st.secrets["FOOTBALL_DATA_TOKEN"]
        today, last_day = get_date_range()

        try:
            matches = get_fixtures(token, today, last_day)

            if not matches:
                st.warning("No fixtures available to test.")

            else:
                fixture_options = {
                    f"{m['homeTeam']['name']} vs {m['awayTeam']['name']} — "
                    f"{m['competition']['name']}": m["id"]
                    for m in matches
                }

                selected_fixture = st.selectbox(
                    "Select a fixture",
                    list(fixture_options.keys())
                )

                if st.button("Test H2H Data", use_container_width=True):

                    match_id = fixture_options[selected_fixture]

                    with st.spinner("Requesting historical meetings..."):
                        result = get_head_to_head(token, match_id)

                    h2h_matches = result.get("matches", [])

                    st.write(
                        "Number of meetings returned:",
                        len(h2h_matches)
                    )

                    rows = []

                    for m in h2h_matches:

                        score = m.get("score", {}).get("fullTime", {})

                        home_goals = score.get("home")
                        away_goals = score.get("away")

                        if home_goals is None or away_goals is None:
                            over_15 = "Unknown"
                        elif home_goals + away_goals >= 2:
                            over_15 = "Yes"
                        else:
                            over_15 = "No"

                        rows.append({
                            "Date": m.get("utcDate", "")[:10],
                            "Competition": m.get(
                                "competition", {}
                            ).get("name", "Unknown"),
                            "Home": m.get(
                                "homeTeam", {}
                            ).get("name"),
                            "Away": m.get(
                                "awayTeam", {}
                            ).get("name"),
                            "Home Goals": home_goals,
                            "Away Goals": away_goals,
                            "Over 1.5": over_15
                        })

                    if rows:
                        st.dataframe(
                            pd.DataFrame(rows),
                            use_container_width=True,
                            hide_index=True
                        )
                    else:
                        st.warning(
                            "No historical meetings were returned."
                        )

        except Exception as error:
            st.error(f"H2H test failed: {error}")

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
