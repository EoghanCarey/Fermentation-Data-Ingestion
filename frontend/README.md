# Frontend - Fermentation Dashboard

## Overview

Modern Vue 3 + Vite dashboard for real-time monitoring of fermentation processes. Displays live temperature and pH data for each fermentor with interactive charts and status updates.

## Features

- **Real-time Charts** - Live temperature and pH visualization using Chart.js
- **Multi-Fermentor Support** - Dedicated panel for each fermentor
- **WebSocket Updates** - Real-time data streaming as readings arrive
- **Responsive Design** - Works on desktop and tablet
- **REST API Integration** - Initial data load from backend
- **Latest Values Display** - Current fermentor metrics at a glance

## Prerequisites

- Node.js 16+ and npm
- Backend server running at `http://localhost:8000`

## Installation & Setup

```bash
# Install dependencies
npm install
```

## Running Locally

```bash
# Start development server
npm run dev
```

Open **http://localhost:5173** in your browser.

## Build for Production

```bash
# Build optimized bundle
npm run build

# Preview production build locally
npm run preview
```

## Project Structure

```
src/
├── main.js              # Vue app entry point
├── App.vue              # Root component
├── api.js               # REST API and WebSocket client
└── components/
    ├── FermentorPanel.vue   # Individual fermentor card
    └── FermentorChart.vue   # Chart visualization
```

## Core Modules

### `main.js`
- Initializes Vue 3 application
- Mounts the app to DOM

### `App.vue`
- Root component
- Manages list of fermentors and WebSocket connection
- Displays fermentor panels in grid layout

### `api.js`
- Establishes REST API connection to fetch initial data
- Creates WebSocket connection for real-time updates
- Handles data parsing and state management

### `FermentorPanel.vue`
- Displays individual fermentor information
- Shows current temperature and pH values
- Renders charts via FermentorChart component

### `FermentorChart.vue`
- Chart.js wrapper component
- Displays temperature/pH trends over time
- Auto-updates with new readings

## Configuration

Edit `api.js` to change the backend API URL:

```javascript
const API_URL = 'http://localhost:8000';
const WS_URL = 'ws://localhost:8000/ws';
```

## Dependencies

- **vue** - Progressive JavaScript framework
- **vite** - Build tool and dev server
- **chart.js** - JavaScript charting library
- **vue-chartjs** - Vue wrapper for Chart.js

## Development

### Hot Module Reload
Changes to `.vue` files automatically refresh in the browser.

### Build Artifacts
Production build output goes to `dist/`

## Troubleshooting

- **Cannot connect to backend**: Verify backend is running at `http://localhost:8000`
- **Charts not updating**: Check WebSocket connection in browser DevTools
- **Port 5173 already in use**: Run `npm run dev -- --port 3000` to use different port

## Deployment

Build the frontend and serve the `dist/` directory with a static file server or reverse proxy.