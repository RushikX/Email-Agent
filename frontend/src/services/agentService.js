import api from './api'

export const agentService = {
  async query(emailId, query) {
    const requestBody = {
      query: query,
    }
    // Only include email_id if it's provided (for inbox-wide queries, it can be null)
    if (emailId) {
      requestBody.email_id = emailId
    }
    const response = await api.post('/agent/query', requestBody)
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

