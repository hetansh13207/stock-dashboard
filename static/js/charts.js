document.addEventListener("DOMContentLoaded", function () {

    let chart = document.getElementById("priceChart");

    if (!chart) return;

    let open = chart.dataset.open;
    let current = chart.dataset.current;
    let high = chart.dataset.high;
    let low = chart.dataset.low;
    let previous = chart.dataset.previous;

    let timePoints = [
        "Previous Close",
        "Open",
        "Low",
        "High",
        "Current"
    ];

    let prices = [
        parseFloat(previous).toFixed(2),
        parseFloat(open).toFixed(2),
        parseFloat(low).toFixed(2),
        parseFloat(high).toFixed(2),
        parseFloat(current).toFixed(2)
    ];

    let trace = {
        x: timePoints,
        y: prices,
        mode: "lines+markers+text",
        type: "scatter",
        text: prices,
        textposition: "top center",
        line: {
            color: "blue",
            width: 3
        }
    };

    let layout = {
        title: "Today's Trading Snapshot",
        xaxis: {title:"Trading Events"},
        yaxis: {title:"Price"}
    };

    Plotly.newPlot(
        "priceChart",
        [trace],
        layout,
        {
            responsive: true,
            displayModeBar: false,
            staticPlot: true
        }
    );

});