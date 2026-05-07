import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import os
from dotenv import load_dotenv
import time

# =========================
# LOAD ENV VARIABLES
# =========================

load_dotenv()

API_KEY = os.getenv("API_KEY")

# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="Ultimate Weather Dashboard",
    page_icon="🌦️",
    layout="wide"
)

# =========================
# DARK MODE STYLING
# =========================

st.markdown("""
<style>
body {
    background-color: #0E1117;
    color: white;
}
.stApp {
    background-color: #0E1117;
}
</style>
""", unsafe_allow_html=True)

# =========================
# TITLE
# =========================

st.title("🌦️ Ultimate Weather Forecast & Alert Dashboard")

st.markdown("""
### Real-Time Weather Monitoring System

Features:
- Live Weather
- 5-Day Forecast
- AQI Monitoring
- Weather Alerts
- Charts
- CSV Reports
- Download Reports
- Multi-City Comparison
- Search History
""")

# =========================
# SEARCH HISTORY
# =========================

if "history" not in st.session_state:
    st.session_state.history = []

# =========================
# USER INPUT
# =========================

city = st.text_input("🏙️ Enter City Name")

# =========================
# AUTO REFRESH OPTION
# =========================

auto_refresh = st.checkbox("🔄 Auto Refresh Every 60 Seconds")

# =========================
# WEATHER BUTTON
# =========================

if st.button("Get Weather"):

    st.session_state.history.append(city)

    # =========================
    # API URLS
    # =========================

    current_url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

    forecast_url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"

    try:

        # =========================
        # CURRENT WEATHER
        # =========================

        current_response = requests.get(current_url)

        current_data = current_response.json()

        # =========================
        # FORECAST
        # =========================

        forecast_response = requests.get(forecast_url)

        forecast_data = forecast_response.json()

        # =========================
        # ERROR CHECK
        # =========================

        if current_data["cod"] != 200:
            st.error(f"❌ Error: {current_data['message']}")

        else:

            # =========================
            # WEATHER DATA
            # =========================

            temperature = current_data["main"]["temp"]

            feels_like = current_data["main"]["feels_like"]

            humidity = current_data["main"]["humidity"]

            pressure = current_data["main"]["pressure"]

            condition = current_data["weather"][0]["main"]

            description = current_data["weather"][0]["description"]

            wind_speed = current_data["wind"]["speed"]

            visibility = current_data["visibility"] / 1000

            sunrise = datetime.fromtimestamp(
                current_data["sys"]["sunrise"]
            )

            sunset = datetime.fromtimestamp(
                current_data["sys"]["sunset"]
            )

            icon = current_data["weather"][0]["icon"]

            icon_url = f"http://openweathermap.org/img/wn/{icon}@2x.png"

            lat = current_data["coord"]["lat"]

            lon = current_data["coord"]["lon"]

            # =========================
            # WEATHER ICON
            # =========================

            st.image(icon_url, width=120)

            # =========================
            # METRICS
            # =========================

            st.subheader("📊 Current Weather Metrics")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("🌡️ Temperature", f"{temperature} °C")
                st.metric("🤒 Feels Like", f"{feels_like} °C")
                st.metric("💧 Humidity", f"{humidity}%")

            with col2:
                st.metric("🌬️ Wind Speed", f"{wind_speed} m/s")
                st.metric("📈 Pressure", f"{pressure} hPa")
                st.metric("👀 Visibility", f"{visibility} km")

            with col3:
                st.metric("☁️ Condition", condition)
                st.metric("🌅 Sunrise", sunrise.strftime("%H:%M"))
                st.metric("🌇 Sunset", sunset.strftime("%H:%M"))

            # =========================
            # DESCRIPTION
            # =========================

            st.subheader("📝 Weather Description")

            st.info(description.title())

            # =========================
            # ALERTS
            # =========================

            st.subheader("🚨 Weather Alerts")

            alerts = []

            if temperature > 35:
                alerts.append("🔥 High Temperature Alert")

            if humidity > 80:
                alerts.append("💧 High Humidity Alert")

            if wind_speed > 15:
                alerts.append("🌪️ Strong Wind Alert")

            if visibility < 2:
                alerts.append("🌫️ Low Visibility Alert")

            if condition.lower() in ["rain", "thunderstorm"]:
                alerts.append("🌧️ Rain / Storm Alert")

            if alerts:
                for alert in alerts:
                    st.error(alert)
            else:
                st.success("✅ No Active Weather Alerts")

            # =========================
            # AQI SECTION
            # =========================

            st.subheader("🌫️ Air Quality Index (AQI)")

            air_url = f"http://api.openweathermap.org/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={API_KEY}"

            air_response = requests.get(air_url)

            air_data = air_response.json()

            aqi = air_data["list"][0]["main"]["aqi"]

            aqi_status = {
                1: "Good",
                2: "Fair",
                3: "Moderate",
                4: "Poor",
                5: "Very Poor"
            }

            st.metric("AQI", aqi_status[aqi])

            # =========================
            # FORECAST
            # =========================

            st.subheader("📅 5-Day Forecast")

            forecast_list = forecast_data["list"]

            forecast_days = []

            for item in forecast_list[:10]:

                date = item["dt_txt"]

                temp = item["main"]["temp"]

                weather = item["weather"][0]["main"]

                forecast_days.append([
                    date,
                    temp,
                    weather
                ])

            forecast_df = pd.DataFrame(
                forecast_days,
                columns=[
                    "Date & Time",
                    "Temperature",
                    "Condition"
                ]
            )

            st.dataframe(forecast_df)

            # =========================
            # LINE CHART
            # =========================

            st.subheader("📈 Temperature Forecast Chart")

            fig, ax = plt.subplots(figsize=(10, 5))

            ax.plot(
                forecast_df["Date & Time"],
                forecast_df["Temperature"],
                marker="o"
            )

            ax.set_xlabel("Date")

            ax.set_ylabel("Temperature °C")

            ax.set_title(
                f"Temperature Forecast for {city}"
            )

            plt.xticks(rotation=45)

            st.pyplot(fig)

            # =========================
            # BAR CHART
            # =========================

            st.subheader("📊 Weather Analysis Chart")

            labels = [
                "Temperature",
                "Humidity",
                "Wind Speed",
                "Pressure"
            ]

            values = [
                temperature,
                humidity,
                wind_speed,
                pressure
            ]

            fig2, ax2 = plt.subplots(figsize=(8, 4))

            ax2.bar(labels, values)

            ax2.set_title("Weather Parameter Analysis")

            st.pyplot(fig2)

            # =========================
            # SAVE REPORT
            # =========================

            report = {
                "City": [city],
                "Temperature": [temperature],
                "Feels Like": [feels_like],
                "Humidity": [humidity],
                "Pressure": [pressure],
                "Condition": [condition],
                "Description": [description],
                "Wind Speed": [wind_speed],
                "Visibility": [visibility],
                "AQI": [aqi_status[aqi]],
                "Date": [datetime.now()]
            }

            report_df = pd.DataFrame(report)

            report_name = f"reports/weather_report_{city}.csv"

            report_df.to_csv(report_name, index=False)

            st.success(f"📁 Report Saved: {report_name}")

            # =========================
            # DOWNLOAD BUTTON
            # =========================

            with open(report_name, "rb") as file:

                st.download_button(
                    label="⬇️ Download Weather Report",
                    data=file,
                    file_name=f"weather_report_{city}.csv",
                    mime="text/csv"
                )

            # =========================
            # SEARCH HISTORY
            # =========================

            st.subheader("🕘 Search History")

            st.write(st.session_state.history)

            # =========================
            # WEATHER MAP
            # =========================

            st.subheader("🗺️ Weather Map")

            map_url = f"https://tile.openweathermap.org/map/temp_new/5/{int(lon)}/{int(lat)}.png?appid={API_KEY}"

            st.write("Latitude:", lat)

            st.write("Longitude:", lon)

            # =========================
            # AUTO REFRESH
            # =========================

            if auto_refresh:
                time.sleep(60)
                st.rerun()

    except Exception as e:

        st.error(f"❌ Error: {e}")