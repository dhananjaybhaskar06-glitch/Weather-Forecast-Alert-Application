import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

API_KEY = os.getenv("API_KEY")

# Page config
st.set_page_config(
    page_title="Weather Forecast & Alert App",
    page_icon="🌦️",
    layout="centered"
)

# Title
st.title("🌦️ Weather Forecast & Alert Dashboard")

st.markdown("Real-Time Weather Monitoring & Alert System")

# User input
city = st.text_input("Enter City Name")

# Button
if st.button("Get Weather"):

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

    try:
        response = requests.get(url)

        data = response.json()

        if data["cod"] != 200:
            st.error(f"Error: {data['message']}")

        else:
            # Extract data
            temperature = data["main"]["temp"]
            feels_like = data["main"]["feels_like"]
            humidity = data["main"]["humidity"]
            pressure = data["main"]["pressure"]

            condition = data["weather"][0]["main"]
            description = data["weather"][0]["description"]

            wind_speed = data["wind"]["speed"]

            sunrise = datetime.fromtimestamp(data["sys"]["sunrise"])
            sunset = datetime.fromtimestamp(data["sys"]["sunset"])

            # Weather metrics
            st.subheader("📊 Current Weather")

            col1, col2 = st.columns(2)

            with col1:
                st.metric("🌡️ Temperature", f"{temperature} °C")
                st.metric("💧 Humidity", f"{humidity}%")
                st.metric("🌬️ Wind Speed", f"{wind_speed} m/s")

            with col2:
                st.metric("🤒 Feels Like", f"{feels_like} °C")
                st.metric("📈 Pressure", f"{pressure} hPa")
                st.metric("☁️ Condition", condition)

            # Extra details
            st.subheader("🌅 Sunrise & Sunset")

            st.write(f"🌅 Sunrise: {sunrise.strftime('%H:%M:%S')}")
            st.write(f"🌇 Sunset: {sunset.strftime('%H:%M:%S')}")

            st.subheader("📝 Weather Description")

            st.info(description.title())

            # Alerts
            st.subheader("🚨 Weather Alerts")

            alerts = []

            if temperature > 35:
                alerts.append("🔥 High Temperature Alert")

            if humidity > 80:
                alerts.append("💧 High Humidity Alert")

            if wind_speed > 15:
                alerts.append("🌪️ Strong Wind Alert")

            if condition.lower() in ["rain", "thunderstorm"]:
                alerts.append("🌧️ Rain/Storm Alert")

            if alerts:
                for alert in alerts:
                    st.error(alert)
            else:
                st.success("✅ No Alerts")

            # Create dataframe
            weather_report = {
                "Temperature": [temperature],
                "Humidity": [humidity],
                "Wind Speed": [wind_speed],
                "Pressure": [pressure]
            }

            df = pd.DataFrame(weather_report)

            # Chart
            st.subheader("📈 Weather Visualization")

            fig, ax = plt.subplots(figsize=(7,4))

            ax.bar(df.columns, df.iloc[0])

            ax.set_title(f"Weather Analysis for {city}")

            st.pyplot(fig)

            # Save report
            report = {
                "City": [city],
                "Temperature": [temperature],
                "Humidity": [humidity],
                "Condition": [condition],
                "Wind Speed": [wind_speed],
                "Date": [datetime.now()]
            }

            report_df = pd.DataFrame(report)

            report_name = f"reports/weather_report_{city}.csv"

            report_df.to_csv(report_name, index=False)

            st.success(f"📁 Report saved: {report_name}")

    except Exception as e:
        st.error(f"An error occurred: {e}")