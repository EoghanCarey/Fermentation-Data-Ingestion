<script setup>
import FermentorPanel from './components/FermentorPanel.vue'

const fermentors = ['fermentor-1', 'fermentor-2', 'fermentor-3']
</script>

<template>
  <div class="app">
    <header class="header">
      <h1>Fermentation Dashboard</h1>
      <p class="subtitle">Live sensor data from Colorifix fermentors</p>
    </header>
    <main class="main">
      <FermentorPanel
        v-for="id in fermentors"
        :key="id"
        :fermentor-id="id"
      />
    </main>
  </div>
</template>

<style>
:root {
  --bg: #0f1419;
  --panel-bg: #1a2129;
  --text: #e6edf3;
  --text-muted: #8b949e;
  --border: #30363d;
}

* {
  box-sizing: border-box;
}
body {
  margin: 0;
  font-family: 'DM Sans', system-ui, sans-serif;
  background: var(--bg);
  color: var(--text);
  min-height: 100vh;
}
#app {
  min-height: 100vh;
}
.app {
  max-width: 1200px;
  margin: 0 auto;
  padding: 1.5rem;
}
.header {
  margin-bottom: 2rem;
}
.header h1 {
  font-size: 1.75rem;
  font-weight: 700;
  margin: 0 0 0.25rem 0;
  letter-spacing: -0.02em;
}
.subtitle {
  margin: 0;
  color: var(--text-muted);
  font-size: 0.95rem;
}
.main {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}
</style>
