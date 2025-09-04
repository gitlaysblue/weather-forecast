function getWeather(city=null){
    const input = city ? city : document.getElementById("cityInput").value;
    if(!input) return;

    fetch("/get_weather", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({city: input})
    })
    .then(res => res.json())
    .then(data => displayWeather(data))
    .catch(err => console.error(err));
}

function displayWeather(data){
    const output = document.getElementById("output");
    output.innerHTML = "";

    if(!data.success){
        const div = document.createElement("div");
        div.className = "card";
        div.innerHTML = `<strong>${data.message}</strong>`;
        if(data.suggestions.length){
            const suggDiv = document.createElement("div");
            data.suggestions.forEach(s => {
                const btn = document.createElement("span");
                btn.className = "suggestion";
                btn.innerText = s;
                btn.onclick = () => getWeather(s);
                suggDiv.appendChild(btn);
            });
            div.appendChild(suggDiv);
        }
        output.appendChild(div);
        return;
    }

    // Current Weather Card
    const curr = data.current;
    const icon = data.icons[curr.weather[0].icon] || "";
    const card = document.createElement("div");
    card.className = "card";
    card.innerHTML = `
        <h3>${icon} ${data.city}</h3>
        <p>Temp: ${curr.main.temp}°C, Feels: ${curr.main.feels_like}°C</p>
        <p>Humidity: ${curr.main.humidity}%, Wind: ${curr.wind.speed} m/s</p>
        <p>${curr.weather[0].description}</p>
    `;
    output.appendChild(card);

    // Forecast Cards
    const forecast = data.forecast;
    const forecastCard = document.createElement("div");
    forecastCard.className = "card";
    forecastCard.innerHTML = `<h4>5-Day Forecast</h4>`;
    const daily = {};
    forecast.list.forEach(f => {
        const date = new Date(f.dt * 1000).toDateString();
        if(!daily[date]) daily[date] = [];
        daily[date].push(f);
    });

    for(let [date, items] of Object.entries(daily)){
        const temps = items.map(i => i.main.temp);
        const min = Math.min(...temps);
        const max = Math.max(...temps);
        const desc = items[0].weather[0].description;
        const iconF = data.icons[items[0].weather[0].icon] || "";
        const div = document.createElement("div");
        div.innerHTML = `<strong>${date}</strong>: ${iconF} ${desc}, ${min.toFixed(1)}°C - ${max.toFixed(1)}°C`;
        forecastCard.appendChild(div);
    }
    output.appendChild(forecastCard);
}
