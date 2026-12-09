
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
# APP SETTINGS
# ----------------------------------

LOCAL_TZ = ZoneInfo("Pacific/Guadalcanal")
API_URL = "https://api.football-data.org/v4/matches"
# ----------------------------------
# SUPPORTED LEAGUES
# ----------------------------------

LEAGUES = {
    "PL": "Premier League",
    "BL1": "Bundesliga",
    "SA": "Serie A",
    "PD": "La Liga",
    "FL1": "Ligue 1"
}
# ----------------------------------
# MODEL 5A SETTINGS
# ----------------------------------

MODEL_NAME = "Model 5A"
TARGET_MARKET = "Over 1.5 Goals"

MIN_SEASON_GOALS_AVERAGE = 1.0

H2H_REQUIRED_MEETINGS = 10
H2H_MIN_OVER_15 = 8

RECENT_MATCHES_REQUIRED = 5
RECENT_MIN_BOTH_SCORED = 4

FIXTURE_WINDOW_DAYS = 7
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
# HEAD-TO-HEAD API
# ----------------------------------

@st.cache_data(ttl=3600, show_spinner=False)
def get_head_to_head(api_token, match_id):

    url = (
        f"https://api.football-data.org/v4/"
        f"matches/{match_id}/head2head"
    )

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
# TEAM MATCH HISTORY API
# ----------------------------------

@st.cache_data(ttl=3600, show_spinner=False)
def get_team_matches(
    api_token,
    team_id,
    competition_code,
    date_from,
    date_to
):

    url = (
        f"https://api.football-data.org/v4/"
        f"teams/{team_id}/matches"
    )

    response = requests.get(
        url,
        headers={
            "X-Auth-Token": api_token
        },
        params={
            "competitions": competition_code,
            "dateFrom": date_from,
            "dateTo": date_to,
            "status": "FINISHED",
            "limit": 100
        },
        timeout=30
    )

    if response.status_code != 200:
        raise Exception(
            f"Team history API error {response.status_code}: "
            f"{response.text[:400]}"
        )

    result = response.json()

    return result.get("matches", [])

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
# NAVIGATION MENU
# ----------------------------------

page = st.sidebar.radio(
    "⚽ MODEL 5A MENU",
    [
        "Dashboard",
        "Match Analysis",
        "Performance",
        "Settings"
    ]
)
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

                es = get_fixtures(
                    token,
                    today,
                    last_day
                )

            df = format_fixtures(es)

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
                # UPCOMING FIXTURES TABLE
                # ----------------------------------

                st.markdown("### ⚽ UPCOMING MATCHES")

                display_df = df.drop(
                    columns=["Match ID"],
                    errors="ignore"
                ).copy()

                def style_fixture_rows(row):

                    background = (
                        "#DCEBFA"
                        if row.name % 2 == 0
                        else "#FFFFFF"
                    )

                    styles = []

                    for column in row.index:

                        if column == "Kickoff (Solomon Islands)":
                            styles.append(
                                "background-color: #C7E3FF; "
                                "color: #0756A0; "
                                "font-weight: 900;"
                            )

                        elif column in ["Home Team", "Away Team"]:
                            styles.append(
                                f"background-color: {background}; "
                                "color: #102A43; "
                                "font-weight: 900;"
                            )

                        elif column == "League":
                            styles.append(
                                f"background-color: {background}; "
                                "color: #0878C9; "
                                "font-weight: 800;"
                            )

                        else:
                            styles.append(
                                f"background-color: {background}; "
                                "color: #263B50; "
                                "font-weight: 700;"
                            )

                    return styles

                styled_df = display_df.style.apply(
                    style_fixture_rows,
                    axis=1
                )

                st.dataframe(
                    styled_df,
                    use_container_width=True,
                    hide_index=True,
                    height=600
                )

                st.caption(
                    "All kickoff times are displayed in "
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
