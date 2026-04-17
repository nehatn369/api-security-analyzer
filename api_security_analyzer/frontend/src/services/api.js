import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

export const analyzeAPI = async (input) => {
  try {
    const response = await apiClient.post('/analyze', input)
    return response.data
  } catch (error) {
    throw error.response?.data || error.message
  }
}

export const explainVulnerability = async (vulnerability) => {
  try {
    const response = await apiClient.post('/explain-vulnerability', vulnerability)
    return response.data
  } catch (error) {
    throw error.response?.data || error.message
  }
}

export const generateReport = async (analysisResult, format = 'json') => {
  try {
    const response = await apiClient.post(`/generate-report?format=${format}`, analysisResult, {
      responseType: format === 'pdf' ? 'blob' : 'json'
    })

    if (format === 'pdf') {
      // Return PDF data with filename
      const filename = `security-report-${new Date().getTime()}.pdf`
      return {
        content: response.data,
        content_type: 'application/pdf',
        filename: filename
      }
    }

    return response.data
  } catch (error) {
    throw error.response?.data || error.message
  }
}

export const ingestRequest = async (logEntry) => {
  try {
    const response = await apiClient.post('/ingest-request', logEntry)
    return response.data
  } catch (error) {
    throw error.response?.data || error.message
  }
}

export const getDashboardState = async () => {
  try {
    const response = await apiClient.get('/dashboard-state')
    return response.data
  } catch (error) {
    throw error.response?.data || error.message
  }
}

export const recommendFix = async (fixRequest) => {
  try {
    const response = await apiClient.post('/recommend-fix', fixRequest)
    return response.data
  } catch (error) {
    throw error.response?.data || error.message
  }
}

export const healthCheck = async () => {
  try {
    const response = await apiClient.get('/health')
    return response.data
  } catch (error) {
    throw error.message
  }
}
