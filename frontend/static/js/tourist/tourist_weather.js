/**
 * TOURIST_WEATHER.JS
 * Fetches live weather based on tourist location
 */

const WEATHER_API_KEY = "f81e9b201ef0141e641f593dfea33d37"; // 🔑 add key here

async function loadWeather(lat, lng) {
    const box = document.getElementById("weather-box");
    if (!box) return;

    try {
        const url = `https://api.openweathermap.org/data/2.5/weather?lat=${lat}&lon=${lng}&units=metric&appid=${WEATHER_API_KEY}`;
        const res = await fetch(url);
        const data = await res.json();

        if (!data || !data.weather) {
            box.innerHTML = `<div class="weather-loading">Weather unavailable</div>`;
            return;
        }

        const icon = data.weather[0].icon;
        const temp = Math.round(data.main.temp);
        const desc = data.weather[0].description;
        const city = data.name;

        box.innerHTML = `
            <h4>🌦️ ${city}</h4>
            <div class="weather-row">
                <img src="https://openweathermap.org/img/wn/${icon}@2x.png" width="40" />
                <div>
                    <div class="weather-temp">${temp}°C</div>
                    <div class="weather-desc">${desc}</div>
                </div>
            </div>
        `;

    } catch (err) {
        console.error("Weather fetch failed", err);
        box.innerHTML = `<div class="weather-loading">Weather error</div>`;
    }
}

/* 🌍 Expose globally so TouristLocation can call it */
window.TouristWeather = {
    update(lat, lng) {
        loadWeather(lat, lng);
    }
};
