import random
import pandas as pd
import requests
import streamlit as st

# 1. Page Setup
st.set_page_config(
    page_title="PokéWeather Explorer",
    page_icon="⚡",
    layout="wide"
)

# 2. Custom CSS Styling for Banners and Pokémon Cards
st.markdown("""
<style>
.location-banner {
    background: linear-gradient(135deg, #172554, #1E3A5F);
    padding: 20px 25px;
    border-radius: 15px;
    color: #FFFFFF;
    font-size: 22px;
    font-weight: bold;
    margin: 15px 0;
    border: 1px solid #334E75;
    box-shadow: 0 4px 12px rgba(0,0,0,0.25);
}

.section-banner {
    background: #172554;
    color: white;
    padding: 15px 20px;
    border-radius: 12px;
    font-size: 20px;
    font-weight: bold;
    margin: 15px 0;
}

.pokemon-card {
    background: #172554;
    padding: 15px;
    border-radius: 15px;
    color: white;
    text-align: center;
    margin-bottom: 15px;
    border: 1px solid #334E75;
    box-shadow: 0 4px 8px rgba(0,0,0,0.15);
}

.pokemon-card h4 {
    margin: 10px 0 5px 0;
    color: #F8FAFC;
}

.pokemon-card p {
    margin: 2px 0;
    font-size: 13px;
    color: #CBD5E1;
}
</style>
""", unsafe_allow_html=True)

# 3. Weather Codes and Pokémon Type Dictionaries
WEATHER_DESCRIPTIONS = {
    0: "Clear Sky ☀️",
    1: "Mainly Clear 🌤️",
    2: "Partly Cloudy ⛅",
    3: "Overcast ☁️",
    45: "Fog 🌫️",
    48: "Depositing Rime Fog 🌫️",
    51: "Light Drizzle 🌦️",
    53: "Moderate Drizzle 🌦️",
    55: "Heavy Drizzle 🌧️",
    61: "Light Rain 🌧️",
    63: "Moderate Rain 🌧️",
    65: "Heavy Rain 🌧️",
    71: "Light Snow ❄️",
    73: "Moderate Snow ❄️",
    75: "Heavy Snow ❄️",
    77: "Snow Grains ❄️",
    80: "Rain Showers 🌦️",
    81: "Heavy Rain Showers 🌧️",
    82: "Violent Rain Showers ⛈️",
    95: "Thunderstorm ⛈️",
    96: "Thunderstorm with Hail ⛈️",
    99: "Heavy Thunderstorm ⛈️"
}

TYPE_EMOJIS = {
    "fire": "🔥 Fire",
    "grass": "🌿 Grass",
    "normal": "⚪ Normal",
    "flying": "🪽 Flying",
    "ghost": "👻 Ghost",
    "dark": "🌑 Dark",
    "water": "💧 Water",
    "electric": "⚡ Electric",
    "ice": "❄️ Ice"
}

st.markdown("""
<style>

.stApp {
    background:
        linear-gradient(
            rgba(10, 25, 55, 0.75),
            rgba(10, 25, 55, 0.85)
        ),
        url("https://images4.alphacoders.com/111/thumb-1920-111858.jpg");

    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}

</style>
""", unsafe_allow_html=True)

# 4. Weather API Functions
# @st.cache_data saves results for 10 minutes (600s) so the app runs faster
@st.cache_data(ttl=600)
def search_cities(city_name: str):
    """Find up to 5 cities matching the user's search."""
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": city_name, "count": 5, "language": "en", "format": "json"}
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json().get("results", [])


@st.cache_data(ttl=600)
def fetch_weather_data(lat: float, lon: float, days: int, unit: str):
    """Get current, hourly, and daily weather data using latitude and longitude."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
        "hourly": "temperature_2m,relative_humidity_2m,precipitation_probability,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,sunrise,sunset",
        "temperature_unit": unit,
        "wind_speed_unit": "kmh",
        "timezone": "auto",
        "forecast_days": days
    }
    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    return response.json()


# 5. Pokémon Helper Functions
def get_types_for_weather(weather_code: int) -> list[str]:
    """Match a weather code to the Pokémon types that fit that weather."""
    if weather_code in [0, 1, 2]:
        return ["fire", "grass"]
    elif weather_code in [45, 48]:
        return ["ghost", "dark"]
    elif weather_code in [51, 53, 55, 61, 63, 65, 80, 81, 82]:
        return ["water", "electric"]
    elif weather_code in [71, 73, 75, 77]:
        return ["ice"]
    elif weather_code in [95, 96, 99]:
        return ["electric"]
    return ["normal", "flying"]


def format_type_badges(weather_code: int) -> str:

    types = get_types_for_weather(weather_code)
    return ", ".join(TYPE_EMOJIS.get(t, t.capitalize()) for t in types)


def get_recommended_pokeball(weight_kg: float) -> str:

    if weight_kg < 10:
        return "🔴 Poké Ball (Light)"
    elif weight_kg < 50:
        return "🔵 Great Ball (Medium)"
    elif weight_kg < 150:
        return "🟡 Ultra Ball (Heavy)"
    else:
        return "🟢 Heavy Ball (Super Heavy)"


@st.cache_data(ttl=3600)
def get_all_pokemon_in_types(pokemon_types: tuple[str, ...]) -> list[dict]:

    all_pokemon = {}
    for p_type in pokemon_types:
        url = f"https://pokeapi.co/api/v2/type/{p_type}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        for item in response.json().get("pokemon", []):
            info = item["pokemon"]
            all_pokemon[info["name"]] = info

    return list(all_pokemon.values())


@st.cache_data(ttl=3600)
def get_pokemon_details(pokemon_url: str) -> dict | None:

    try:
        response = requests.get(pokemon_url, timeout=10)
        response.raise_for_status()
        data = response.json()

        # Use official artwork if available, otherwise fall back to default sprite
        sprites = data.get("sprites", {})
        image = (
            sprites.get("other", {}).get("official-artwork", {}).get("front_default")
            or sprites.get("front_default")
        )
        if not image:
            return None

        types = [t["type"]["name"].capitalize() for t in data.get("types", [])]
        return {
            "Name": data["name"].replace("-", " ").title(),
            "Image": image,
            "Type": ", ".join(types),
            "Height": data["height"] / 10,  # Convert decimeters to meters
            "Weight": data["weight"] / 10   # Convert hectograms to kilograms
        }
    except Exception:
        return None


def render_pokemon_card(pokemon: dict):

    recommended_ball = get_recommended_pokeball(pokemon["Weight"])

    st.markdown(
        f"""
        <div class="pokemon-card">
            <img src="{pokemon['Image']}" width="120" style="margin: auto; display: block;">
            <h4>{pokemon['Name']}</h4>
            <p><b>Type:</b> {pokemon['Type']}</p>
            <p><b>Height:</b> {pokemon['Height']} m | <b>Weight:</b> {pokemon['Weight']} kg</p>
            <p style="margin-top: 8px; padding-top: 6px; border-top: 1px solid #334E75; color: #FACC15;">
                <b>Use:</b> {recommended_ball}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


# 6. Sidebar Settings & App Header
st.title("PokéWeather Explorer")
st.caption("Explore weather conditions and discover Pokémon around the world.")

st.sidebar.title("Settings")
unit_choice = st.sidebar.radio("Temperature Unit", ["Celsius (°C)", "Fahrenheit (°F)"])
forecast_days = st.sidebar.slider("Forecast Days", min_value=1, max_value=7, value=7)
chart_type = st.sidebar.selectbox("Select Chart Type", ["Line Chart", "Area Chart", "Bar Chart"])
show_table = st.sidebar.checkbox("Show Weather Data Table", value=True)

if st.sidebar.button("🔄 Refresh Data & Pokémon", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

st.sidebar.divider()
st.sidebar.subheader("Poké Ball Guide")
st.sidebar.markdown("""
- 🟢 **Poké Ball:** `< 10 kg`
- 🔵 **Great Ball:** `10 – 49.9 kg`
- 🟡 **Ultra Ball:** `50 – 149.9 kg`
- 🔴 **Heavy Ball:** `≥ 150 kg`
""")

# 7. City Search Bar
st.subheader("📍 Search Location")
search_text = st.text_input(
    "Search Pokémon Spawn Locations",
    placeholder="Enter a city, region, or location (default: Miami)..."
)

selected_location = None
query = search_text.strip()

if query:
    if len(query) < 2:
        st.caption("Type at least 2 characters to see suggestions.")
    else:
        with st.spinner("Finding locations..."):
            suggestions = search_cities(query)

        if suggestions:
            location_options = {}
            for item in suggestions:
                parts = [item.get("name", "Unknown"), item.get("admin1", ""), item.get("country", "")]
                label = ", ".join(p for p in parts if p)
                if label in location_options:
                    label = f"{label} ({item.get('latitude')}, {item.get('longitude')})"
                location_options[label] = item

            selected_label = st.selectbox(
                "Select the correct location:",
                options=list(location_options.keys())
            )
            selected_location = location_options[selected_label]
        else:
            st.warning("No locations found. Please try another city.")
else:
    # Load Miami by default if the search bar is empty
    default_results = search_cities("Miami")
    if default_results:
        selected_location = default_results[0]

# 8. Main Weather & Pokémon Display
try:
    if selected_location is None:
        st.warning("Please search for a valid city and select a location.")
        st.stop()

    lat = selected_location["latitude"]
    lon = selected_location["longitude"]
    temp_unit = "celsius" if unit_choice == "Celsius (°C)" else "fahrenheit"
    temp_symbol = "°C" if temp_unit == "celsius" else "°F"

    with st.spinner("Loading weather information..."):
        weather = fetch_weather_data(lat, lon, forecast_days, temp_unit)

    current = weather["current"]
    hourly = weather["hourly"]
    daily = weather["daily"]

    # Location Banner
    location_parts = [
        selected_location.get("name", "Unknown"),
        selected_location.get("admin1", ""),
        selected_location.get("country", "")
    ]
    full_location = ", ".join(p for p in location_parts if p)

    st.markdown(f'<div class="location-banner">📍 You are in {full_location}</div>', unsafe_allow_html=True)
    st.caption(f"Latitude: {lat} | Longitude: {lon}")

    # Current Weather Metrics
    st.subheader("🌡️ Current Weather")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Temperature", f"{current['temperature_2m']}{temp_symbol}")
    col2.metric("Feels Like", f"{current['apparent_temperature']}{temp_symbol}")
    col3.metric("Humidity", f"{current['relative_humidity_2m']}%")
    col4.metric("Wind Speed", f"{current['wind_speed_10m']} km/h")

    weather_text = WEATHER_DESCRIPTIONS.get(current["weather_code"], "Unknown Weather")
    active_type_badges = format_type_badges(current["weather_code"])

    st.markdown(f"### The weather in {location_parts[0]} right now is: {weather_text}")
    st.caption(f"Last updated: {current['time'].replace('T', ' ')} | Active Pokémon Types: **{active_type_badges}**")

    # 9. Pokémon Discovery & Search Section
    st.markdown(
        '<div class="section-banner">⚡ Pokémon you may encounter in this weather!</div>',
        unsafe_allow_html=True
    )

    current_types = tuple(get_types_for_weather(current["weather_code"]))
    available_pokemon = get_all_pokemon_in_types(current_types)

    poke_search = st.text_input(
        f"🔍 Search Pokémon available in {weather_text} ({active_type_badges})",
        placeholder="Type a Pokémon name (e.g., Pikachu, Charmander, Bulbasaur)..."
    ).strip().lower()

    if poke_search:
        # Filter Pokémon matching the user's search
        matched_entries = [
            p for p in available_pokemon
            if poke_search in p["name"].replace("-", " ")
        ]

        if matched_entries:
            st.success(f"Found {len(matched_entries)} Pokémon matching '{poke_search}' in this weather!")
            search_cols = st.columns(4)
            shown_count = 0
            for entry in matched_entries[:8]:
                details = get_pokemon_details(entry["url"])
                if details:
                    with search_cols[shown_count % 4]:
                        render_pokemon_card(details)
                    shown_count += 1
        else:
            st.warning(
                f"No Pokémon named **'{poke_search}'** spawns in **{weather_text}** "
                f"(Only {active_type_badges} types appear right now)."
            )
    else:
        # Pick 8 random Pokémon that match the current weather
        with st.spinner("Discovering Pokémon..."):
            sample_entries = random.sample(available_pokemon, min(12, len(available_pokemon)))
            random_pokemon_list = []
            for entry in sample_entries:
                details = get_pokemon_details(entry["url"])
                if details:
                    random_pokemon_list.append(details)
                if len(random_pokemon_list) == 8:
                    break

        if random_pokemon_list:
            pokemon_cols = st.columns(4)
            for idx, pokemon in enumerate(random_pokemon_list):
                with pokemon_cols[idx % 4]:
                    render_pokemon_card(pokemon)
        else:
            st.info("No Pokémon images are available for this selection.")

    st.caption("Pokémon suggestions are based on weather-related types, not confirmed real-world spawn locations.")
    st.divider()

    # 10. Hourly Temperature Chart
    st.subheader("🕒 Hourly Temperature Forecast")
    hourly_df = pd.DataFrame({
        "Time": pd.to_datetime(hourly["time"]),
        "Temperature": hourly["temperature_2m"]
    }).set_index("Time")

    if chart_type == "Line Chart":
        st.line_chart(hourly_df)
    elif chart_type == "Area Chart":
        st.area_chart(hourly_df)
    else:
        st.bar_chart(hourly_df)

    # 11. Daily Weather Table
    st.subheader("📅 Daily Weather Forecast")
    daily_df = pd.DataFrame({
        "Date": daily["time"],
        "Weather": [WEATHER_DESCRIPTIONS.get(c, "Unknown") for c in daily["weather_code"]],
        "Pokémon Type": [format_type_badges(c) for c in daily["weather_code"]],
        f"Max Temp ({temp_symbol})": daily["temperature_2m_max"],
        f"Min Temp ({temp_symbol})": daily["temperature_2m_min"],
        "Rain Prob (%)": daily["precipitation_probability_max"],
        "Rain (mm)": daily["precipitation_sum"],
        "Sunrise": [t.split("T")[-1] for t in daily["sunrise"]],
        "Sunset": [t.split("T")[-1] for t in daily["sunset"]]
    })

    if show_table:
        st.dataframe(daily_df, use_container_width=True, hide_index=True)

    # 12. Temperature Filter Slider
    st.subheader("🔎 Temperature Filter")
    max_col = f"Max Temp ({temp_symbol})"
    min_temp = float(daily_df[f"Min Temp ({temp_symbol})"].min())
    max_temp = float(daily_df[max_col].max())

    if min_temp == max_temp:
        selected_temp = min_temp
        st.caption(f"All forecast days have the same temperature: {min_temp}{temp_symbol}.")
    else:
        selected_temp = st.slider(
            f"Show days with maximum temperature above ({temp_symbol})",
            min_value=min_temp,
            max_value=max_temp,
            value=min_temp
        )

    filtered_df = daily_df[daily_df[max_col] >= selected_temp]
    st.write(f"Found {len(filtered_df)} days.")
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

    # 13. City Map & User Feedback Form
    st.subheader("🗺️ City Location")
    st.map(pd.DataFrame({"latitude": [lat], "longitude": [lon]}))

    st.caption("Weather data provided by Open-Meteo API. Pokémon data provided by PokéAPI.")

except requests.exceptions.RequestException as error:
    st.error(f"API connection error: {error}")
except Exception as error:
    st.error(f"An unexpected error occurred: {error}")
