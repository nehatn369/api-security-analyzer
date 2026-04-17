<template>
  <div class="app">
    <header class="header">
      <div class="container flex-between">
        <h1>🛡️ API Security Analyzer</h1>
        <div class="nav">
          <button @click="currentView = 'analyzer'" :class="{ active: currentView === 'analyzer' }">
            Analyzer
          </button>
          <button @click="currentView = 'dashboard'" :class="{ active: currentView === 'dashboard' }">
            Dashboard
          </button>
        </div>
      </div>
    </header>

    <main class="container">
      <AnalyzerView v-if="currentView === 'analyzer'" @analysis-complete="handleAnalysisComplete" />
      <DashboardView v-if="currentView === 'dashboard'" :analysis-result="currentAnalysisResult" />
    </main>

    <footer class="footer">
      <p>&copy; 2024 API Security Analyzer | Follow OWASP Top 10 Standards</p>
    </footer>
  </div>
</template>

<script>
import AnalyzerView from './views/AnalyzerView.vue'
import DashboardView from './views/DashboardView.vue'

export default {
  name: 'App',
  components: {
    AnalyzerView,
    DashboardView
  },
  data() {
    return {
      currentView: 'analyzer',
      currentAnalysisResult: null,
      currentVulnerability: null
    }
  },
  methods: {
    handleAnalysisComplete(result) {
      this.currentAnalysisResult = result
      this.currentView = 'dashboard'
    }
  }
}
</script>

<style scoped>
.app {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 1.5rem 0;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.header h1 {
  margin: 0;
}

.nav {
  display: flex;
  gap: 1rem;
}

.nav button {
  background: rgba(255, 255, 255, 0.2);
  color: white;
  border: 2px solid transparent;
  padding: 0.6rem 1.2rem;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.nav button:hover,
.nav button.active {
  background: white;
  color: #667eea;
  border-color: white;
}

main {
  flex: 1;
  padding: 2rem;
}

.footer {
  background: #333;
  color: white;
  text-align: center;
  padding: 2rem;
  margin-top: 2rem;
}

@media (max-width: 768px) {
  .nav {
    flex-direction: column;
    gap: 0.5rem;
  }
  
  .nav button {
    width: 100%;
  }
}
</style>
