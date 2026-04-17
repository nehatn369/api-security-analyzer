<template>
  <div class="analyzer-view">
    <div class="card">
      <h2>🔍 API Security Analysis</h2>
      <p class="subtitle">Enter your API details to start scanning for vulnerabilities</p>

      <div class="tabs">
        <button @click="inputMode = 'url'" :class="{ active: inputMode === 'url' }">API URL</button>
        <button @click="inputMode = 'swagger'" :class="{ active: inputMode === 'swagger' }">Swagger File</button>
      </div>

      <form @submit.prevent="analyzeAPI">
        <div class="form-group">
          <label>API Type</label>
          <select v-model="apiInput.api_type" required>
            <option value="public">Public (no auth, open data)</option>
            <option value="internal">Internal (private, not browser-facing)</option>
            <option value="browser">Browser-facing (requires strict headers)</option>
          </select>
        </div>
        <div v-if="inputMode === 'url'" class="form-group">
          <label>API URL</label>
          <input 
            v-model="apiInput.api_url" 
            type="url" 
            placeholder="https://api.example.com/users"
            required
          />
        </div>

        <div v-else class="form-group">
          <label>Swagger/OpenAPI Content</label>
          <textarea 
            v-model="apiInput.swagger_file_content"
            placeholder="Paste your Swagger/OpenAPI JSON here..."
            rows="8"
            required
          ></textarea>
        </div>

        <div class="checkbox-group">
          <label>
            <input v-model="apiInput.deep_scan" type="checkbox" />
            Deep Scan (checks additional endpoints)
          </label>
          <label>
            <input v-model="apiInput.include_attack_simulation" type="checkbox" checked />
            Include Attack Simulation
          </label>
        </div>

        <button type="submit" :disabled="analyzing" class="btn btn-primary">
          <span v-if="analyzing" class="loading"></span>
          {{ analyzing ? 'Analyzing...' : 'Start Analysis' }}
        </button>
      </form>

      <div v-if="error" class="alert alert-danger">
        {{ error }}
      </div>
    </div>

    <div v-if="analyzing" class="progress-card">
      <h3>⏳ Analysis in Progress</h3>
      <p>Scanning your API for vulnerabilities...</p>
    </div>
  </div>
</template>

<script>
import { analyzeAPI } from '../services/api'

export default {
  name: 'AnalyzerView',
  data() {
    return {
      inputMode: 'url',
      apiInput: {
        api_url: '',
        swagger_file_content: '',
        swagger_file_url: '',
        deep_scan: false,
        include_attack_simulation: true,
        api_type: 'public'
      },
      analyzing: false,
      error: null
    }
  },
  methods: {
    async analyzeAPI() {
      this.error = null
      this.analyzing = true

      try {
        const result = await analyzeAPI(this.apiInput)
        this.$emit('analysis-complete', result)
      } catch (err) {
        this.error = err.detail || err.message || 'Analysis failed'
      } finally {
        this.analyzing = false
      }
    }
  }
}
</script>

<style scoped>
.analyzer-view {
  max-width: 800px;
}

.subtitle {
  color: #666;
  font-size: 1.1rem;
  margin-bottom: 2rem;
}

.tabs {
  display: flex;
  gap: 1rem;
  margin-bottom: 2rem;
  border-bottom: 2px solid #eee;
}

.tabs button {
  padding: 0.8rem 1.5rem;
  background: none;
  border: none;
  border-bottom: 3px solid transparent;
  cursor: pointer;
  font-size: 1rem;
  color: #666;
  transition: all 0.3s ease;
}

.tabs button:hover,
.tabs button.active {
  color: #ff6b6b;
  border-bottom-color: #ff6b6b;
}

.form-group {
  margin-bottom: 1.5rem;
}

label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 600;
  color: #333;
}

.checkbox-group {
  margin-bottom: 1.5rem;
  display: flex;
  gap: 2rem;
  flex-wrap: wrap;
}

.checkbox-group label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  cursor: pointer;
}

.checkbox-group input[type="checkbox"] {
  width: auto;
  margin: 0;
  cursor: pointer;
}

.progress-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 8px;
  padding: 2rem;
  margin-top: 2rem;
  text-align: center;
}

.progress-card h3 {
  margin-bottom: 1rem;
}
</style>
