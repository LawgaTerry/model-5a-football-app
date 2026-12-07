
import streamlit as st
import pandas as pd
import requests
from datetime import datetime
from zoneinfo import ZoneInfo

st.set_page_config(
    page_title="Model 5A Football",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="collapsed"
)

API_URL = "https://mcp.strikerapi.com/v1/get_schedule"
LOCAL_TZ = ZoneInfo("Pacific/Guadalcanal")

LEAGUES = {
    "soccer": "Premier League",
    "bundesliga": "Bundesliga",
    "laliga": "La Liga",
    "seriea": "Serie A",
    "ligue1": "Ligue 1"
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

@st.cache_data(ttl=86400, show_spinner=False)
def get_fixtures(api_key):
    all_games = []

    for league_code, league_name in LEAGUES.items():
        response = requests.post(
            API_URL,
            headers={
                "x-api-key": api_key,
                "Content-Type": "application/json"
            },
            json={
                "days": 7,
                "league": league_code
            },
            timeout=30
        )

        if response.status_code != 200:
            raise Exception(
                f"{league_name}: API returned "
                f"{response.status_code}: {response.text[:300]}"
            )

        result = response.json()
        data = result.get("data", result)
        games = data.get("games", [])

        for game in games:
            game["league_name"] = league_name
            all_games.append(game)

    # Remove duplicate fixtures
    unique_games = {
        str(game.get("game_id")): game
        for game in all_games
        if game.get("game_id")
    }

    return list(unique_games.values())


def format_fixtures(games):
    rows = []

    for game in games:
        home = game.get("home") or {}
        away = game.get("away") or {}

        kickoff = game.get("starts_at")

        try:
            kickoff_time = datetime.fromisoformat(
                kickoff.replace("Z", "+00:00")
            ).astimezone(LOCAL_TZ)

            local_date = kickoff_time.strftime("%d %b %Y")
            local_time = kickoff_time.strftime("%H:%M")

        except (ValueError, AttributeError):
            local_date = game.get("date", "Unknown")
            local_time = "Unknown"

        rows.append({
            "Date": local_date,
            "Time (Solomon Islands)": local_time,
            "League": game.get("league_name", "Unknown"),
            "Home Team": home.get("name", "Unknown"),
            "Away Team": away.get("name", "Unknown"),
            "Venue": game.get("venue", ""),
            "Status": game.get("status", "")
        })

    df = pd.DataFrame(rows)

    if not df.empty:
        df = df.sort_values(
            ["Date", "Time (Solomon Islands)"]
        )

    return df


if page == "Dashboard":

    st.subheader("Seven-Day Fixture Dashboard")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Forecast period", "7 days")

    with col2:
        st.metric("Competitions", "5")

    st.divider()

    if "STRIKERAPI_API_KEY" not in st.secrets:
        st.error(
            "StrikerAPI key not found. "
            "Please check Streamlit Settings > Secrets."
        )

    else:
        api_key = st.secrets["STRIKERAPI_API_KEY"]

        if st.button("Refresh Fixtures", use_container_width=True):
            get_fixtures.clear()

        try:
            with st.spinner("Retrieving football fixtures..."):
                games = get_fixtures(api_key)

            df = format_fixtures(games)

            if df.empty:
                st.warning("No fixtures returned for the next seven days.")

            else:
                st.success(f"{len(df)} fixtures retrieved.")

                selected_league = st.selectbox(
                    "Filter by league",
                    ["All Leagues"] + list(LEAGUES.values())
                )

                if selected_league != "All Leagues":
                    df = df[df["League"] == selected_league]

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

        except Exception as error:
            st.error(f"Unable to retrieve fixtures: {error}")

    st.caption(
        "Fixture data supplied by StrikerAPI. "
        "Kickoff times displayed in Pacific/Guadalcanal."
    )

elif page == "Match Analysis":

    st.subheader("Manual Match Analysis")

    st.info(
        "Automatic historical statistics and qualification "
        "will be connected in the next development stage."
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

    if st.button("Analyse Match", use_container_width=True):

        checks = [
            home_avg >= 1.0 and away_avg >= 1.0,
            h2h_over >= 8,
            home_btts >= 4 and away_btts >= 4
        ]

        for number, passed in enumerate(checks, 1):
            st.write(
                f"Filter {number}: {'PASS' if passed else 'FAIL'}"
            )

        if all(checks):
            st.success("QUALIFIED — Model 5A")
        else:
            st.error("NOT QUALIFIED")

elif page == "Performance":

    st.subheader("Performance Tracking")
    st.info("Prediction history and hit-rate tracking will be added next.")

elif page == "Settings":

    st.subheader("Model Settings")

    st.write("Market: Over 1.5 Goals")
    st.write("Season scoring minimum: 1.0 goals per match")
    st.write("League H2H requirement: 8 of 10")
    st.write("Recent scoring requirement: 4 of 5")
    st.write("Fixture window: 7 days")
    st.write("Timezone: Pacific/Guadalcanal")
