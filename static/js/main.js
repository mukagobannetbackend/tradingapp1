document.addEventListener('DOMContentLoaded', function() {
    const tradeForm = document.querySelector('#new-trade form');
    const statsSummary = document.querySelector('#stats-summary');
    const journalSection = document.querySelector('#journal');
    let growthChart;

    // Handle trade form submission
    tradeForm.addEventListener('submit', function(e) {
        e.preventDefault();
        const formData = new FormData(tradeForm);

        fetch('/api/trades', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert(data.error);
            } else {
                alert(data.message);
                tradeForm.reset();
                loadDashboardData();
                loadTrades();
            }
        })
        .catch(error => console.error('Error:', error));
    });

    // Load dashboard data and render charts
    function loadDashboardData() {
        fetch('/api/dashboard_data')
        .then(response => response.json())
        .then(data => {
            renderDashboard(data);
        })
        .catch(error => console.error('Error:', error));
    }

    function renderDashboard(data) {
        // Render Stats Summary
        statsSummary.innerHTML = `
            <h3>Performance Summary</h3>
            <div class="stat-item">Win Rate: <span class="stat-value">${data.win_rate.toFixed(2)}%</span></div>
            <div class="stat-item">Total Trades: <span class="stat-value">${data.total_trades || 0}</span></div>
            <div class="stat-item">Best Pair: <span class="stat-value">${data.pairs_performance.length > 0 ? data.pairs_performance[0].pair : 'N/A'}</span></div>
        `;

        // Render Growth Chart
        const ctx = document.getElementById('growthChart').getContext('2d');
        const labels = data.growth_data.map(d => new Date(d.date).toLocaleDateString());
        const balances = data.growth_data.map(d => d.balance);

        if (growthChart) {
            growthChart.destroy();
        }

        growthChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels.length > 0 ? labels : ['Start'],
                datasets: [{
                    label: 'Portfolio Balance',
                    data: balances.length > 0 ? balances : [10000],
                    borderColor: '#5cb85c',
                    backgroundColor: 'rgba(92, 184, 92, 0.1)',
                    fill: true,
                    tension: 0.1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: false
                    }
                }
            }
        });
    }

    // Load and display trades/journals
    function loadTrades() {
        fetch('/api/trades')
        .then(response => response.json())
        .then(trades => {
            renderJournal(trades);
        })
        .catch(error => console.error('Error:', error));
    }

    function renderJournal(trades) {
        journalSection.innerHTML = '<h2>Trade Journal</h2>';
        if (trades.length === 0) {
            journalSection.innerHTML += '<p>No trades recorded yet.</p>';
            return;
        }

        const tradesTable = document.createElement('table');
        tradesTable.innerHTML = `
            <thead>
                <tr>
                    <th>Date</th>
                    <th>Pair</th>
                    <th>Direction</th>
                    <th>Outcome</th>
                    <th>P/L</th>
                    <th>Quality</th>
                </tr>
            </thead>
            <tbody>
                ${trades.map(t => `
                    <tr>
                        <td>${new Date(t.date_opened).toLocaleDateString()}</td>
                        <td>${t.pair}</td>
                        <td>${t.direction}</td>
                        <td>${t.outcome || 'Pending'}</td>
                        <td>${t.profit_loss ? t.profit_loss.toFixed(2) : '0.00'}</td>
                        <td>${t.setup_quality ? t.setup_quality.toFixed(0) : 'N/A'}</td>
                    </tr>
                `).join('')}
            </tbody>
        `;
        journalSection.appendChild(tradesTable);
    }

    // Initial load
    loadDashboardData();
    loadTrades();
});
