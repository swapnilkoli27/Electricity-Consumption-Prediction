document.addEventListener("DOMContentLoaded", () => {
    let historyData = [];
    let scatterChart = null;

    const inputTemp = document.getElementById("input-temp");
    const inputHumidity = document.getElementById("input-humidity");
    const inputOccupants = document.getElementById("input-occupants");
    const inputHoliday = document.getElementById("input-holiday");

    const labelTemp = document.getElementById("label-temp");
    const labelHumidity = document.getElementById("label-humidity");
    const labelOccupants = document.getElementById("label-occupants");

    const predictKwh = document.getElementById("predict-kwh");
    const predictCost = document.getElementById("predict-cost");
    const recommendationsList = document.getElementById("recommendations-list");

    async function loadDashboard() {
        try {
            const response = await fetch("/api/history");
            historyData = await response.json();
            updateKPIs();
            drawScatterChart();
            runPrediction();
        } catch (error) {
            console.error("Error loading electricity dashboard:", error);
        }
    }

    function updateKPIs() {
        document.getElementById("metric-days").textContent = historyData.length;

        const consumptions = historyData.map(h => h.Consumption_kWh);
        const avgLoad = consumptions.reduce((a, b) => a + b, 0) / consumptions.length;
        document.getElementById("metric-avg-load").textContent = `${avgLoad.toFixed(1)} kWh`;

        const avgCost = avgLoad * 0.15;
        document.getElementById("metric-avg-cost").textContent = `$${avgCost.toFixed(2)}`;

        const peakLoad = Math.max(...consumptions);
        document.getElementById("metric-peak-load").textContent = `${peakLoad.toFixed(1)} kWh`;
    }

    function updateLabels() {
        labelTemp.textContent = `${parseFloat(inputTemp.value).toFixed(1)} °C`;
        labelHumidity.textContent = `${inputHumidity.value} %`;
        labelOccupants.textContent = inputOccupants.value;
    }

    async function runPrediction() {
        const payload = {
            temperature: parseFloat(inputTemp.value),
            humidity: parseFloat(inputHumidity.value),
            is_holiday: inputHoliday.checked ? 1 : 0,
            number_of_occupants: parseInt(inputOccupants.value)
        };

        try {
            const response = await fetch("/api/predict", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            if (!response.ok) return;
            const res = await response.json();

            predictKwh.textContent = `${res.consumption_kwh.toFixed(2)} kWh`;
            predictCost.textContent = `$${res.cost_est.toFixed(2)}`;

            recommendationsList.innerHTML = "";
            res.recommendations.forEach(rec => {
                const li = document.createElement("li");
                li.textContent = rec;
                recommendationsList.appendChild(li);
            });
        } catch (error) {
            console.error("Error fetching prediction metrics:", error);
        }
    }

    function drawScatterChart() {
        const points = historyData.map(h => [h.Temperature, h.Consumption_kWh]);

        const options = {
            series: [{
                name: "Daily Load",
                data: points
            }],
            chart: {
                type: "scatter",
                height: 250,
                background: "transparent",
                toolbar: { show: false }
            },
            colors: ["#39FF14"],
            xaxis: {
                tickAmount: 6,
                labels: { style: { colors: "#64748B" } },
                title: { text: "Temperature (°C)", style: { color: "#64748B" } }
            },
            yaxis: {
                labels: { style: { colors: "#64748B" } },
                title: { text: "Consumption (kWh)", style: { color: "#64748B" } }
            },
            grid: { borderColor: "rgba(255, 255, 255, 0.05)" },
            tooltip: { theme: "dark" }
        };

        if (scatterChart) scatterChart.destroy();
        scatterChart = new ApexCharts(document.querySelector("#scatter-chart"), options);
        scatterChart.render();
    }

    [inputTemp, inputHumidity, inputOccupants].forEach(slider => {
        slider.addEventListener("input", () => {
            updateLabels();
            runPrediction();
        });
    });

    inputHoliday.addEventListener("change", runPrediction);

    loadDashboard();
});
