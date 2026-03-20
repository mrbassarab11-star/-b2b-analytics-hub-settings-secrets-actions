document.addEventListener('DOMContentLoaded', function () {
    const metricSelects = document.querySelectorAll('.metric-select');
    metricSelects.forEach(select => {
        select.innerHTML = '';
        window.METRICS.forEach((metric, idx) => {
            const opt = document.createElement('option');
            opt.value = idx;
            opt.textContent = metric.name.trim();
            select.appendChild(opt);
        });
        if (select.children.length > 0) select.selectedIndex = 0;
    });

    document.querySelectorAll('.btn-show').forEach(btn => {
        btn.addEventListener('click', () => loadMetricData(btn));
    });

    const filters = ['start-date', 'end-date', 'region-filter', 'manager-filter', 'network-filter', 'client-type-filter'];
    filters.forEach(filterId => {
        const filterEl = document.getElementById(filterId);
        if (filterEl) {
            filterEl.addEventListener('change', () => {
                document.querySelectorAll('.btn-show').forEach(btn => loadMetricData(btn));
            });
        }
    });

    function loadMetricData(button) {
        const card = button.closest('.card');
        const select = card.querySelector('.metric-select');
        const idx = parseInt(select.value);
        const metric = window.METRICS[idx];
        if (!metric) return;

        const startDate = document.getElementById('start-date').value || '2025-01-01';
        const endDate = document.getElementById('end-date').value || '2025-12-31';

        let url = `/api/metric?metric=${idx}&start_date=${startDate}&end_date=${endDate}`;
        const regionId = document.getElementById('region-filter').value || '';
        const managerId = document.getElementById('manager-filter').value || '';
        const networkId = document.getElementById('network-filter').value || '';
        const clientType = document.getElementById('client-type-filter').value || '';

        if (regionId) url += `&region_id=${regionId}`;
        if (managerId) url += `&manager_id=${managerId}`;
        if (networkId) url += `&network_id=${networkId}`;
        if (clientType) url += `&client_type=${clientType}`;

        const chart = card.querySelector('.chart-container');
        if (chart) chart.innerHTML = '<p class="text-muted text-center">Загрузка...</p>';

        fetch(url)
            .then(res => {
                if (!res.ok) return res.json().then(err => { throw new Error(err.error || `HTTP ${res.status}`); });
                return res.json();
            })
            .then(data => {
                const interp = card.querySelector('.interpretation');
                const chart = card.querySelector('.chart-container');

                if (interp) {
                    interp.innerHTML = `<small style="font-size: 1.1rem; line-height: 1.6;">${data.interpretation || 'Нет данных'}</small>`;
                }

                if (!chart) return;
                chart.innerHTML = '';

                if (data.type === 'card') {
                    const value = typeof data.data === 'number' ? data.data : 0;
                    chart.innerHTML = `<h2 class="text-center mt-4" style="color: var(--accent-blue); font-size: 3rem;">${value.toLocaleString('ru-RU')} ${data.unit || ''}</h2>`;
                } else if (data.type === 'bar' || data.type === 'line') {
                    let x = [], y = [];
                    
                    if (Array.isArray(data.data) && data.data.length > 0) {
                        if (data.data[0].x !== undefined && data.data[0].y !== undefined) {
                            x = data.data.map(d => String(d.x || ''));
                            y = data.data.map(d => parseFloat(d.y) || 0);
                        } else if (Array.isArray(data.data[0])) {
                            x = data.data.map(d => String(d[0] || ''));
                            y = data.data.map(d => parseFloat(d[1]) || 0);
                        }
                    }

                    if (x.length === 0 || y.length === 0) {
                        chart.innerHTML = '<p class="text-warning text-center">Нет данных для отображения</p>';
                        return;
                    }

                    // Выбираем тип графика в зависимости от кол-ва элементов
                    let traceType = data.type;
                    let trace;

                    if (y.length <= 5) {
                        // Круговая диаграмма для малого количества данных
                        trace = {
                            values: y,
                            labels: x,
                            type: 'pie',
                            marker: {
                                colors: ['#00d9ff', '#0099ff', '#00ff88', '#ffaa00', '#ff3366']
                            }
                        };
                    } else if (data.type === 'bar') {
                        // Столбчатая диаграмма
                        trace = {
                            x: x,
                            y: y,
                            type: 'bar',
                            marker: {
                                color: 'rgba(0, 153, 255, 0.8)',
                                line: { color: 'rgba(0, 217, 255, 0.5)', width: 1 }
                            },
                            name: metric.name.trim()
                        };
                    } else {
                        // Линейный график
                        trace = {
                            x: x,
                            y: y,
                            type: 'scatter',
                            mode: 'lines+markers',
                            fill: 'tozeroy',
                            line: { color: '#00d9ff', width: 3 },
                            marker: { size: 6, color: '#0099ff' },
                            name: metric.name.trim()
                        };
                    }

                    const layout = {
                        title: metric.name.trim(),
                        xaxis: { title: data.x_label || 'Категории', titlefont: { size: 12 } },
                        yaxis: { title: `${data.unit || ''}`, titlefont: { size: 12 } },
                        margin: { l: 60, r: 20, t: 50, b: 60 },
                        responsive: true,
                        paper_bgcolor: 'rgba(10, 22, 40, 0)',
                        plot_bgcolor: 'rgba(10, 22, 40, 0.3)',
                        font: { color: '#a0aec0', size: 12 }
                    };

                    Plotly.newPlot(chart, [trace], layout, { responsive: true });
                }
            })
            .catch(err => {
                console.error('Ошибка загрузки данных:', err);
                const interp = card.querySelector('.interpretation');
                const chart = card.querySelector('.chart-container');
                
                if (interp) {
                    interp.innerHTML = `<small class="text-danger" style="font-size: 1.1rem;">Ошибка: ${err.message}</small>`;
                }
                
                if (chart) {
                    chart.innerHTML = `<div class="alert alert-danger" role="alert" style="font-size: 1rem;">
                        Ошибка при загрузке данных: ${err.message}
                    </div>`;
                }
            });
    }
});
