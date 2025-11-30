import api from './api'

export const agentService = {
  async query(emailId, query) {
    const response = await api.post('/agent/query', {
      email_id: emailId,
      query: query,
    })
    return response.data
  },

  async analyze(emailId, analysisType = 'full') {
    const response = await api.post('/agent/analyze', {
      email_id: emailId,
      analysis_type: analysisType,
    })
    return response.data
  },

  async generateDraft(emailId, tone = 'professional', length = 'medium') {
    const response = await api.post('/agent/generate-draft', {
      email_id: emailId,
      tone: tone,
      length: length,
    })
    return response.data
  },
}

