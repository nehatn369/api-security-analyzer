<template>
  <div class="dashboard-view">
    <div class="realtime-card card">
      <h2>🛰️ Real-time API Security Monitoring</h2>
      <p>Trust score: <strong>{{ realtimeState.trust_score.toFixed(1) }} / 100</strong></p>
      <p>Total incidents: <strong>{{ realtimeState.incident_count }}</strong></p>
      <p>Last updated: <strong>{{ realtimeState.last_updated }}</strong></p>

      <div class="simulate-form">
        <h3>🚨 Simulate API Request</h3>
        <input v-model="simulatedLog.source_ip" placeholder="Source IP" />
        <input v-model="simulatedLog.path" placeholder="Endpoint path" />
        <select v-model="simulatedLog.method">
          <option>GET</option>
          <option>POST</option>
          <option>PUT</option>
          <option>DELETE</option>
        </select>
        <input v-model="simulatedLog.query_params" placeholder="Query string like id=1" />
        <textarea v-model="simulatedLog.body" placeholder="Request body"></textarea>
        <button @click="pushSimulatedRequest" class="btn btn-secondary">Ingest Request</button>
      </div>

      <div class="alert-count">
        <h3>Latest Alerts</h3>
        <ul>
          <li v-for="(alert, index) in realtimeState.alerts.slice(0, 4)" :key="alert.alert_id">
            <strong>{{ alert.attack_type }}</strong> @ {{ alert.endpoint }}
          </li>
          <li v-if="!realtimeState.alerts.length">No alerts yet.</li>
        </ul>
      </div>
    </div>

    <div v-if="!analysisResult" class="empty-state">
      <p>📊 No analysis results to display. Start by analyzing an API.</p>
    </div>

    <div v-else>
      <!-- Summary Section -->
      <div class="summary-cards">
        <div class="summary-card risk-critical" v-if="analysisResult.risk_level === 'Critical'">
          <h3>🚨 Critical Risk</h3>
          <p class="score">{{ analysisResult.total_risk_score.toFixed(1) }}/100</p>
        </div>
        <div class="summary-card risk-high" v-else-if="analysisResult.risk_level === 'High'">
          <h3>⚠️ High Risk</h3>
          <p class="score">{{ analysisResult.total_risk_score.toFixed(1) }}/100</p>
        </div>
        <div class="summary-card risk-medium" v-else-if="analysisResult.risk_level === 'Medium'">
          <h3>⏱️ Medium Risk</h3>
          <p class="score">{{ analysisResult.total_risk_score.toFixed(1) }}/100</p>
        </div>
        <div class="summary-card risk-low" v-else>
          <h3>✅ Low Risk</h3>
          <p class="score">{{ analysisResult.total_risk_score.toFixed(1) }}/100</p>
        </div>

        <div class="summary-card info">
          <h3>📋 Vulnerabilities</h3>
          <p class="count">{{ analysisResult.vulnerabilities.length }}</p>
        </div>

        <div class="summary-card info">
          <h3>🔍 Endpoints</h3>
          <p class="count">{{ analysisResult.endpoints_analyzed }}</p>
        </div>

        <div class="summary-card info">
          <h3>✓ Passed Checks</h3>
          <p class="count">{{ analysisResult.passed_checks.length }}</p>
        </div>
      </div>

      <!-- Vulnerabilities Section -->
      <div v-if="analysisResult.vulnerabilities.length > 0" class="card">
        <h2>🔴 Detected Vulnerabilities</h2>
        
        <div class="vulnerabilities-list">
          <div 
            v-for="(vuln, index) in analysisResult.vulnerabilities" 
            :key="index"
            class="vulnerability-item"
            :class="'severity-' + vuln.severity.toLowerCase()"
          >
            <div class="flex-between">
              <div class="vuln-header">
                <h3>{{ vuln.type }}</h3>
                <p class="endpoint">{{ vuln.affected_endpoint }}</p>
              </div>
              <span class="badge" :class="'risk-' + vuln.severity.toLowerCase()">
                {{ vuln.severity }}
              </span>
            </div>

            <p class="description">{{ vuln.description }}</p>

            <div class="details">
              <p><strong>OWASP Category:</strong> {{ vuln.owasp_category }}</p>
              <p><strong>Risk Score:</strong> {{ vuln.score.toFixed(1) }}/100</p>
            </div>

            <div class="remediation-box">
              <h4>🔧 Remediation</h4>
              <p>{{ vuln.remediation }}</p>
            </div>

            <button @click="explainVulnerability(vuln)" class="btn btn-primary">
              Get AI Explanation
            </button>
          </div>
        </div>
      </div>

      <!-- Recommendations Section -->
      <div v-if="analysisResult.recommendations.length > 0" class="card">
        <h2>💡 Recommendations</h2>
        <ul class="recommendations-list">
          <li v-for="(rec, index) in analysisResult.recommendations" :key="index">
            {{ rec }}
          </li>
        </ul>
      </div>

      <!-- Security Headers Section -->
      <div v-if="Object.keys(analysisResult.security_headers).length > 0" class="card">
        <h2>🔐 Security Headers</h2>
        <div class="headers-table">
          <div v-for="(value, header) in analysisResult.security_headers" :key="header" class="header-row">
            <span class="header-name">{{ header }}</span>
            <span class="header-value">{{ value }}</span>
          </div>
        </div>
      </div>

      <!-- Export Section -->
      <div class="card">
        <h2>📥 Export Report</h2>
        <div class="export-buttons">
          <button @click="exportReport('json')" class="btn btn-secondary">📄 Export as JSON</button>
          <button @click="exportReport('pdf')" class="btn btn-primary">📕 Export as PDF</button>
        </div>
      </div>
    </div>

    <!-- Explanation Modal -->
    <div v-if="showExplanation" class="modal-overlay" @click.self="showExplanation = false">
      <div class="modal">
        <button @click="showExplanation = false" class="close-btn">✕</button>
        <h2>{{ selectedVulnerability?.type }}</h2>
        
        <div v-if="explanationLoading" class="loading-state">
          <div class="loading"></div>
          <p>Generating AI explanation...</p>
        </div>

        <div v-else>
          <h3>📖 Explanation</h3>
          <p>{{ explanation }}</p>

          <h3>💻 Fix Code Example</h3>
          <pre class="code-block">{{ fixCode }}</pre>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { explainVulnerability, generateReport, ingestRequest, getDashboardState, recommendFix } from '../services/api'

export default {
  name: 'DashboardView',
  props: {
    analysisResult: Object
  },
  data() {
    return {
      showExplanation: false,
      selectedVulnerability: null,
      explanation: '',
      fixCode: '',
      explanationLoading: false,
      realtimeState: {
        trust_score: 100,
        incident_count: 0,
        alerts: [],
        history: [],
        last_updated: ''
      },
      simulatedLog: {
        method: 'GET',
        path: '/api/v1/citizen',
        query_params: 'id=1',
        body: '',
        source_ip: '127.0.0.1'
      }
    }
  },
  mounted() {
    this.fetchRealtimeState()
    this.polling = setInterval(this.fetchRealtimeState, 4000)
  },
  beforeUnmount() {
    clearInterval(this.polling)
  },
  methods: {
    async fetchRealtimeState() {
      try {
        const state = await getDashboardState()
        this.realtimeState = state
      } catch (err) {
        console.error('Realtime state fetch failed', err)
      }
    },
    async pushSimulatedRequest() {
      try {
        const queryPairs = {}
        this.simulatedLog.query_params.split('&').forEach((pair) => {
          const [k, v] = pair.split('=')
          if (k) queryPairs[k] = v || ''
        })

        const payload = {
          method: this.simulatedLog.method,
          path: this.simulatedLog.path,
          query_params: queryPairs,
          body: this.simulatedLog.body || undefined,
          source_ip: this.simulatedLog.source_ip,
          timestamp: new Date().toISOString()
        }

        const result = await ingestRequest(payload)
        if (result.status === 'alert') {
          alert(`Attack detected: ${result.alert.attack_type}`)
          const fix = await recommendFix({ attack_type: result.alert.attack_type, endpoint: result.alert.endpoint })
          this.explanation = 'Suggested fix: ' + fix.suggestions.join('; ')
          this.showExplanation = true
        } else {
          alert('Request is clean')
        }

        this.fetchRealtimeState()
      } catch (err) {
        alert('Failed to ingest simulated request')
        console.error(err)
      }
    },
    async explainVulnerability(vulnerability) {
      this.selectedVulnerability = vulnerability
      this.showExplanation = true
      this.explanationLoading = true

      try {
        const result = await explainVulnerability(vulnerability)
        this.explanation = result.explanation
        this.fixCode = result.fix_code_example
      } catch (err) {
        this.explanation = 'Failed to generate explanation'
        this.fixCode = 'Error loading code example'
      } finally {
        this.explanationLoading = false
      }
    },
    async exportReport(format = 'json') {
      try {
        const report = await generateReport(this.analysisResult, format)

        if (format === 'pdf') {
          const blob = new Blob([report.content], { type: report.content_type })
          const url = URL.createObjectURL(blob)
          const link = document.createElement('a')
          link.href = url
          link.download = report.filename
          link.click()
          URL.revokeObjectURL(url)
        } else {
          const dataStr = JSON.stringify(report, null, 2)
          const dataBlob = new Blob([dataStr], { type: 'application/json' })
          const url = URL.createObjectURL(dataBlob)
          const link = document.createElement('a')
          link.href = url
          link.download = `security-report-${new Date().getTime()}.json`
          link.click()
        }
      } catch (err) {
        alert('Failed to export report')
      }
    }
  }
}
</script>

<style scoped>
.dashboard-view {
  padding: 1rem 0;
}

.realtime-card {
  background: #f8fbff;
  border: 1px solid #dbe5f7;
  border-radius: 8px;
  padding: 1.5rem;
  margin-bottom: 1.5rem;
}

.realtime-card h2 {
  margin-top: 0;
}

.simulate-form input,
.simulate-form textarea,
.simulate-form select {
  width: 100%;
  margin: 0.4rem 0;
  padding: 0.5rem;
  border-radius: 4px;
  border: 1px solid #c1c7cf;
}

.simulate-form button {
  margin-top: 0.8rem;
}

.alert-count ul {
  list-style: none;
  padding: 0;
  margin: 0.8rem 0 0 0;
}

.alert-count li {
  margin-bottom: 0.4rem;
}

.empty-state {
  text-align: center;
  padding: 3rem;
  background: white;
  border-radius: 8px;
  color: #666;
}

.summary-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.summary-card {
  border-radius: 8px;
  padding: 1.5rem;
  color: white;
  text-align: center;
}

.summary-card h3 {
  margin-bottom: 0.5rem;
  font-size: 1rem;
}

.score, .count {
  font-size: 2rem;
  font-weight: 700;
  margin: 0;
}

.risk-critical {
  background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
}

.risk-high {
  background: linear-gradient(135deg, #ff8c42 0%, #ff8a42 100%);
}

.risk-medium {
  background: linear-gradient(135deg, #ffd93d 0%, #ffc107 100%);
}

.risk-low {
  background: linear-gradient(135deg, #51cf66 0%, #37b24d 100%);
}

.info {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.vulnerabilities-list {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.vulnerability-item {
  border-radius: 8px;
  padding: 1.5rem;
  border-left: 4px solid;
  background: white;
}

.severity-critical { border-color: #ff6b6b; }
.severity-high { border-color: #ff8c42; }
.severity-medium { border-color: #ffd93d; }
.severity-low { border-color: #51cf66; }

.vuln-header h3 {
  margin: 0;
  margin-bottom: 0.3rem;
}

.endpoint {
  color: #666;
  font-size: 0.9rem;
  margin: 0;
}

.description {
  margin: 1rem 0;
  color: #555;
}

.details {
  background: #f9f9f9;
  padding: 1rem;
  border-radius: 4px;
  margin: 1rem 0;
  font-size: 0.95rem;
}

.details p {
  margin: 0.5rem 0;
}

.remediation-box {
  background: #fffbf0;
  border-left: 4px solid #ffd93d;
  padding: 1rem;
  border-radius: 4px;
  margin: 1rem 0;
}

.remediation-box h4 {
  margin: 0 0 0.5rem 0;
}

.remediation-box p {
  margin: 0;
  color: #555;
}

.recommendations-list {
  list-style: none;
  padding: 0;
}

.recommendations-list li {
  padding: 0.8rem 1rem;
  margin: 0.5rem 0;
  background: #f9f9f9;
  border-left: 4px solid #667eea;
  border-radius: 4px;
}

.headers-table {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.header-row {
  display: flex;
  gap: 1rem;
  padding: 0.8rem;
  background: #f9f9f9;
  border-radius: 4px;
}

.header-name {
  font-weight: 600;
  color: #667eea;
  min-width: 200px;
}

.header-value {
  color: #666;
  word-break: break-all;
  flex: 1;
}

/* Modal */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal {
  background: white;
  border-radius: 8px;
  padding: 2rem;
  max-width: 700px;
  width: 90%;
  max-height: 80vh;
  overflow-y: auto;
  position: relative;
}

.close-btn {
  position: absolute;
  top: 1rem;
  right: 1rem;
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: #666;
}

.loading-state {
  text-align: center;
  padding: 2rem;
}

.export-buttons {
  display: flex;
  gap: 1rem;
  justify-content: center;
}

.code-block {
  background: #f5f5f5;
  padding: 1rem;
  border-radius: 4px;
  overflow-x: auto;
  border: 1px solid #ddd;
}

@media (max-width: 768px) {
  .summary-cards {
    grid-template-columns: 1fr;
  }
  
  .header-row {
    flex-direction: column;
  }
  
  .header-name {
    min-width: auto;
  }
}
</style>
