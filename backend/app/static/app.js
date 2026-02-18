const api = axios.create({ baseURL: '/api' })

const companySelect = document.getElementById('companySelect')
const loadBtn = document.getElementById('loadBtn')
const startDate = document.getElementById('startDate')
const endDate = document.getElementById('endDate')
const maWindow = document.getElementById('maWindow')
const metricsDiv = document.getElementById('metrics')

let priceChart = null
let maChart = null

async function init() {
  try {
    const res = await api.get('/companies')
    const companies = res.data.companies
    companies.forEach(c => {
      const opt = document.createElement('option')
      opt.value = c
      opt.textContent = c
      companySelect.appendChild(opt)
    })
    // select first
    if (companies.length) companySelect.value = companies[0]
    // auto-load first company
    if (companies.length) {
      // small delay to allow page to render before loading
      setTimeout(() => loadData(), 50)
    }
  } catch (err) {
    metricsDiv.textContent = 'Error loading companies. Ensure backend has dataset in backend/data/nifty50_all.csv'
  }
}

function buildChart(ctx, label) {
  return new Chart(ctx, {
    type: 'line',
    data: { labels: [], datasets: [{ label, data: [], borderColor: 'rgb(34, 120, 220)', tension: 0.1 }] },
    options: { responsive: true, maintainAspectRatio: false }
  })
}

async function loadData() {
  const symbol = companySelect.value
  const start = startDate.value || undefined
  const end = endDate.value || undefined
  try {
    const [dres, mares, ires] = await Promise.all([
      api.get(`/data/${encodeURIComponent(symbol)}?${start?`start=${start}&` : ''}${end?`end=${end}` : ''}`),
      api.get(`/ma/${encodeURIComponent(symbol)}?window=${maWindow.value}${start?`&start=${start}`: ''}${end?`&end=${end}`: ''}`),
      api.get(`/indicators/${encodeURIComponent(symbol)}${start||end ? `?${start?`start=${start}`:''}${start&&end?'&':''}${end?`end=${end}`:''}` : ''}`)
    ])

    const priceData = dres.data.data
    const maData = mares.data.ma
    const indicators = ires.data.indicators

    const labels = priceData.map(r => r.Date)
    const closes = priceData.map(r => r.Close)
    const maVals = maData.map(r => r.MA)

    // metrics
    metricsDiv.innerHTML = `\n      <div class="card"><strong>Symbol:</strong> ${symbol} &nbsp; <strong>Observations:</strong> ${indicators.observations}</div>\n      <div class="card"><strong>Avg daily return:</strong> ${indicators.avg_daily_return?.toFixed(6) || 'N/A'} &nbsp; <strong>Annual vol:</strong> ${indicators.annual_volatility ? (indicators.annual_volatility*100).toFixed(2)+'%' : 'N/A'}</div>`

    // price chart
    const priceCtx = document.getElementById('priceChart').getContext('2d')
    if (!priceChart) priceChart = buildChart(priceCtx, `${symbol} Close Price`)
    priceChart.data.labels = labels
    priceChart.data.datasets = [
      { label: `${symbol} Close`, data: closes, borderColor: 'rgb(34,120,220)', tension: 0.1 }
    ]
    priceChart.update()

    // MA chart
    const maCtx = document.getElementById('maChart').getContext('2d')
    if (!maChart) maChart = buildChart(maCtx, `${symbol} Moving Average`)
    maChart.data.labels = labels
    maChart.data.datasets = [
      { label: `MA(${maWindow.value})`, data: maVals, borderColor: 'rgb(220,80,34)', tension: 0.1 }
    ]
    maChart.update()

  } catch (err) {
    metricsDiv.textContent = 'Error loading data: ' + (err.response?.data?.detail || err.message)
  }
}

loadBtn.addEventListener('click', loadData)
window.addEventListener('load', init)
