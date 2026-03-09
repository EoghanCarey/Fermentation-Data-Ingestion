<script setup>
import { ref, computed, onMounted } from 'vue'
import FermentorChart from './FermentorChart.vue'
import { fetchReadings, openReadingsWebSocket } from '../api'

const props = defineProps({
  fermentorId: { type: String, required: true },
})

const temperatureData = ref([])
const phData = ref([])
const lastUpdate = ref(null)
const connected = ref(false)

const latestTemp = computed(() => {
  const d = temperatureData.value
  return d.length ? d[d.length - 1].value.toFixed(2) : '—'
})
const latestPh = computed(() => {
  const d = phData.value
  return d.length ? d[d.length - 1].value.toFixed(3) : '—'
})

function addReading(reading) {
  if (reading.fermentor_id !== props.fermentorId) return
  const point = {
    timestamp: reading.timestamp,
    value: reading.value,
  }
  if (reading.metric === 'temperature') {
    temperatureData.value = [...temperatureData.value, point]
  } else if (reading.metric === 'ph') {
    phData.value = [...phData.value, point]
  }
  lastUpdate.value = new Date().toLocaleTimeString()
}

async function loadHistory() {
  try {
    const readings = await fetchReadings({
      fermentorId: props.fermentorId,
      limit: 500,
    })
    temperatureData.value = readings
      .filter((r) => r.metric === 'temperature')
      .map((r) => ({ timestamp: r.timestamp, value: r.value }))
    phData.value = readings
      .filter((r) => r.metric === 'ph')
      .map((r) => ({ timestamp: r.timestamp, value: r.value }))
  } catch (_) {
    temperatureData.value = []
    phData.value = []
  }
}

onMounted(() => {
  loadHistory()
  const ws = openReadingsWebSocket(addReading)
  ws.onopen = () => { connected.value = true }
  ws.onclose = () => { connected.value = false }
})
</script>

<template>
  <section class="panel">
    <header class="panel-header">
      <h2 class="panel-title">{{ fermentorId }}</h2>
      <span class="badge" :class="{ connected }">{{ connected ? 'Live' : 'Offline' }}</span>
      <span v-if="lastUpdate" class="last-update">Updated {{ lastUpdate }}</span>
    </header>
    <div class="metrics-row">
      <div class="metric-card">
        <span class="metric-label">Temperature</span>
        <span class="metric-value">{{ latestTemp }} °C</span>
      </div>
      <div class="metric-card">
        <span class="metric-label">pH</span>
        <span class="metric-value">{{ latestPh }}</span>
      </div>
    </div>
    <div class="charts">
      <div class="chart-block">
        <h3>Temperature</h3>
        <FermentorChart
          :fermentor-id="fermentorId"
          metric="temperature"
          label="°C"
          color="#0ea5e9"
          :data="temperatureData"
        />
      </div>
      <div class="chart-block">
        <h3>pH</h3>
        <FermentorChart
          :fermentor-id="fermentorId"
          metric="ph"
          label="pH"
          color="#22c55e"
          :data="phData"
        />
      </div>
    </div>
  </section>
</template>

<style scoped>
.panel {
  background: var(--panel-bg);
  border-radius: 12px;
  padding: 1.25rem;
  border: 1px solid var(--border);
}
.panel-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
}
.panel-title {
  font-size: 1.25rem;
  font-weight: 700;
  margin: 0;
  color: var(--text);
}
.badge {
  font-size: 0.7rem;
  padding: 0.2rem 0.5rem;
  border-radius: 999px;
  background: var(--muted);
  color: var(--text-muted);
}
.badge.connected {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
}
.last-update {
  font-size: 0.8rem;
  color: var(--text-muted);
  margin-left: auto;
}
.metrics-row {
  display: flex;
  gap: 1rem;
  margin-bottom: 1.25rem;
}
.metric-card {
  flex: 1;
  background: var(--bg);
  padding: 0.75rem 1rem;
  border-radius: 8px;
  border: 1px solid var(--border);
}
.metric-label {
  display: block;
  font-size: 0.75rem;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
.metric-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--text);
}
.charts {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.25rem;
}
.chart-block h3 {
  font-size: 0.85rem;
  color: var(--text-muted);
  margin: 0 0 0.5rem 0;
  font-weight: 600;
}
@media (max-width: 700px) {
  .charts {
    grid-template-columns: 1fr;
  }
}
</style>
