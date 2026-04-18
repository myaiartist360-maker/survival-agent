let chart;
let currentChartData = [];
let currentChartLabels = [];

function initChart() {
    const ctx = document.getElementById('moneyChart').getContext('2d');
    
    // Add grid lines
    Chart.defaults.color = '#64748b';
    Chart.defaults.font.family = "'Inter', sans-serif";
    
    // Create gradient
    let gradient = ctx.createLinearGradient(0, 0, 0, 400);
    gradient.addColorStop(0, 'rgba(99, 102, 241, 0.5)'); // Indigo
    gradient.addColorStop(1, 'rgba(99, 102, 241, 0.0)');

    chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: currentChartLabels,
            datasets: [{
                label: 'Treasury ($)',
                data: currentChartData,
                borderColor: '#818cf8',
                backgroundColor: gradient,
                borderWidth: 3,
                fill: true,
                tension: 0.4, // Smoother curves
                pointBackgroundColor: '#fff',
                pointBorderColor: '#818cf8',
                pointBorderWidth: 2,
                pointRadius: 0, // hide dots unless hovered
                pointHoverRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { 
                    display: false 
                },
                y: {
                    grid: { 
                        color: 'rgba(255,255,255,0.05)',
                        drawBorder: false
                    },
                    border: { display: false }
                }
            },
            plugins: { 
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(15, 23, 42, 0.9)',
                    titleColor: '#fff',
                    bodyColor: '#cbd5e1',
                    borderColor: 'rgba(255,255,255,0.1)',
                    borderWidth: 1,
                    padding: 10,
                    displayColors: false
                }
            },
            interaction: {
                intersect: false,
                mode: 'index',
            },
            animation: { duration: 300 }
        }
    });
}

function updateChart(money) {
    if(currentChartData.length > 30) {
        currentChartData.shift();
        currentChartLabels.shift();
    }
    currentChartData.push(money);
    currentChartLabels.push(new Date().toLocaleTimeString());
    chart.update();
}

async function fetchStatus() {
    try {
        const res = await fetch('/api/status');
        const data = await res.json();
        
        document.getElementById('val-money').innerText = `$${data.money.toFixed(2)}`;
        const statusEl = document.getElementById('val-status');
        statusEl.innerText = data.status;
        
        if (data.status === 'Running') {
            statusEl.className = 'text-xl font-bold mt-2 text-emerald-400 uppercase tracking-widest animate-pulse';
        } else {
            statusEl.className = 'text-xl font-bold mt-2 text-slate-500 uppercase tracking-widest';
        }
        
        // Prevent duplicate updates on same tick if possible, 
        // chart only updates if it's running or if it's the very first load
        if (data.status === 'Running' || currentChartData.length === 0) {
            updateChart(data.money);
        }
    } catch(e) {
        console.error("Error fetching status:", e);
    }
}

async function fetchLogs() {
    try {
        const res = await fetch('/api/logs');
        const data = await res.json();
        const container = document.getElementById('logs-container');
        
        // Only re-render if data has changed (simple length check or first element ID)
        if (data.length === 0) {
            container.innerHTML = '<div class="text-slate-500 text-center mt-10">No recent activity</div>';
            return;
        }

        container.innerHTML = '';
        data.forEach(log => {
            const el = document.createElement('div');
            el.className = 'p-3 rounded-lg bg-white/5 border border-white/5 text-sm hover:bg-white/10 transition duration-200';
            
            const isProfit = log.profit >= 0;
            const profitStr = isProfit 
                ? `<span class="text-emerald-400 font-semibold text-xs py-1 px-2 bg-emerald-400/10 rounded">+$${log.profit.toFixed(1)}</span>` 
                : `<span class="text-rose-400 font-semibold text-xs py-1 px-2 bg-rose-400/10 rounded">-$${Math.abs(log.profit).toFixed(1)}</span>`;
                
            el.innerHTML = `
                <div class="flex justify-between items-center mb-2">
                    <span class="font-bold text-blue-300 uppercase text-xs tracking-wider">${log.action.replace('_', ' ')}</span>
                    <span class="text-[10px] uppercase font-bold text-slate-500">${new Date(log.timestamp).toLocaleTimeString()}</span>
                </div>
                <div class="flex items-center justify-between text-slate-300">
                    <div class="flex items-center gap-2">
                        <span class="text-slate-500">Net:</span> ${profitStr}
                    </div>
                    <span class="font-mono text-slate-400">$${log.resulting_money.toFixed(2)}</span>
                </div>
            `;
            container.appendChild(el);
        });
    } catch(e) {
        console.error("Error fetching logs:", e);
    }
}

// Config logic
async function loadConfig() {
    const res = await fetch('/api/config');
    const data = await res.json();
    document.getElementById('conf-provider').value = data.provider;
    document.getElementById('conf-openai').value = data.openai_api_key;
    document.getElementById('conf-gemini').value = data.gemini_api_key;
    document.getElementById('conf-openrouter').value = data.openrouter_api_key;
    document.getElementById('conf-coinbase-key').value = data.coinbase_api_key;
    document.getElementById('conf-coinbase-secret').value = data.coinbase_api_secret;
    document.getElementById('conf-ollama').value = data.ollama_base_url;
    document.getElementById('conf-model').value = data.model_name;
    document.getElementById('conf-interval').value = data.loop_interval;
}

document.getElementById('config-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const payload = {
        provider: document.getElementById('conf-provider').value,
        openai_api_key: document.getElementById('conf-openai').value,
        gemini_api_key: document.getElementById('conf-gemini').value,
        openrouter_api_key: document.getElementById('conf-openrouter').value,
        coinbase_api_key: document.getElementById('conf-coinbase-key').value,
        coinbase_api_secret: document.getElementById('conf-coinbase-secret').value,
        ollama_base_url: document.getElementById('conf-ollama').value,
        model_name: document.getElementById('conf-model').value,
        loop_interval: parseFloat(document.getElementById('conf-interval').value) || 5.0
    };
    
    await fetch('/api/config', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(payload)
    });
    
    document.getElementById('settings-modal').classList.add('hidden');
});

// Bind UI actions
document.getElementById('btn-start').onclick = () => fetch('/api/start', { method: 'POST' }).then(fetchStatus);
document.getElementById('btn-stop').onclick = () => fetch('/api/stop', { method: 'POST' }).then(fetchStatus);
document.getElementById('btn-reset').onclick = async () => {
    await fetch('/api/reset', { method: 'POST' });
    currentChartData = [];
    currentChartLabels = [];
    chart.update();
    fetchStatus();
    fetchLogs();
};

document.getElementById('btn-settings').onclick = () => {
    loadConfig();
    document.getElementById('settings-modal').classList.remove('hidden');
};
document.getElementById('btn-close-settings').onclick = () => document.getElementById('settings-modal').classList.add('hidden');
document.getElementById('btn-cancel-settings').onclick = () => document.getElementById('settings-modal').classList.add('hidden');

// Initialization
initChart();
fetchStatus();
fetchLogs();

// Poll UI state independent of agent tick, to stay responsive
setInterval(() => {
    fetchStatus();
    fetchLogs();
}, 2000); 
