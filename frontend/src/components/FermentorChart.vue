<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { Line } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
)

const props = defineProps({
  fermentorId: { type: String, required: true },
  metric: { type: String, required: true },
  label: { type: String, default: '' },
  color: { type: String, default: '#0ea5e9' },
  maxPoints: { type: Number, default: 60 },
  data: { type: Array, default: () => [] },
})

const chartData = computed(() => {
  const points = props.data.slice(-props.maxPoints)
  return {
    labels: points.map((d) => {
      const t = d.timestamp
      return t ? new Date(t).toLocaleTimeString() : ''
    }),
    datasets: [
      {
        label: props.label || props.metric,
        data: points.map((d) => d.value),
        borderColor: props.color,
        backgroundColor: props.color + '20',
        fill: true,
        tension: 0.3,
      },
    ],
  }
})

const options = {
  responsive: true,
  maintainAspectRatio: false,
  animation: false,
  scales: {
    x: {
      display: true,
      ticks: { maxTicksLimit: 8 },
    },
    y: {
      display: true,
      beginAtZero: false,
    },
  },
  plugins: {
    legend: { display: false },
  },
}

const key = computed(() => `${props.fermentorId}-${props.metric}`)
</script>

<template>
  <div class="chart-wrap">
    <Line :key="key" :data="chartData" :options="options" />
  </div>
</template>

<style scoped>
.chart-wrap {
  height: 200px;
  position: relative;
}
</style>
