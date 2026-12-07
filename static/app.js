const $ = (id) => document.getElementById(id);
let chart;

function toggleNStep() {
  $('nStepWrap').classList.toggle('hidden', $('algorithm').value !== 'N-STEP');
}
$('algorithm').addEventListener('change', toggleNStep);
toggleNStep();

$('runBtn').addEventListener('click', async () => {
  const button = $('runBtn');
  button.disabled = true;
  $('message').textContent = 'Ejecutando algoritmo y calculando métricas…';
  const payload = {
    algorithm: $('algorithm').value,
    tracks: $('tracks').value,
    head: $('head').value,
    count: $('count').value,
    n_step: $('nStep').value,
    seek_ms: $('seekMs').value,
    direction: $('direction').value
  };
  try {
    const response = await fetch('/api/simulate', {
      method: 'POST', headers: {'Content-Type':'application/json'},
      body: JSON.stringify(payload)
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'No se pudo ejecutar la simulación.');
    showResults(data);
    $('message').textContent = 'Simulación completada correctamente.';
  } catch (error) {
    $('message').textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

function showResults(data) {
  $('results').classList.remove('hidden');
  $('algorithmPill').textContent = data.algorithm;
  $('cost').textContent = data.cost.toLocaleString('es-BO');
  $('average').textContent = data.average.toLocaleString('es-BO');
  $('time').textContent = data.total_time_ms.toLocaleString('es-BO') + ' ms';
  $('std').textContent = data.std_dev.toLocaleString('es-BO');
  $('complexity').textContent = data.complexity;
  $('requestCount').textContent = data.requests.length.toLocaleString('es-BO');
  $('requestPreview').textContent = data.requests.slice(0,30).join(', ') + (data.requests.length > 30 ? ' …' : '');
  $('orderPreview').textContent = data.order.slice(0,30).join(' → ') + (data.order.length > 30 ? ' …' : '');

  const labels = data.positions.map((_, i) => i);
  if (chart) chart.destroy();
  chart = new Chart($('movementChart'), {
    type: 'line',
    data: {labels, datasets: [{
      label: 'Posición del cabezal (pista)',
      data: data.positions,
      borderColor: '#6657e8',
      backgroundColor: 'rgba(102,87,232,.10)',
      borderWidth: 2,
      pointRadius: data.positions.length > 250 ? 0 : 2,
      pointHoverRadius: 4,
      fill: true,
      tension: 0
    }]},
    options: {
      responsive:true, maintainAspectRatio:false,
      interaction:{mode:'index',intersect:false},
      plugins:{legend:{display:true,labels:{usePointStyle:true,boxWidth:7,font:{size:10}}}},
      scales:{
        x:{title:{display:true,text:'Movimiento del cabezal'},ticks:{maxTicksLimit:10}},
        y:{title:{display:true,text:'Número de pista'},min:0,max:data.tracks-1}
      }
    }
  });
  $('results').scrollIntoView({behavior:'smooth',block:'start'});
}
