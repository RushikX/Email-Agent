import api from './api'

export const draftService = {
  async generateDraft(emailId, tone = 'polite') {
    const response = await api.post('/drafts/generate', {
      email_id: emailId,
      tone: tone,
    })
    return response.data
  },

  async saveDraft(draft) {
    const response = await api.post('/drafts/save', draft)
    return response.data
  },

  async getDrafts(emailId = null, status = null) {
    const params = {}
    if (emailId) params.email_id = emailId
    if (status) params.status = status
    const response = await api.get('/drafts', { params })
    return response.data
  },

  async getDraft(id) {
    const response = await api.get(`/drafts/${id}`)
    return response.data
  },

  async updateDraft(id, updates) {
    const response = await api.put(`/drafts/${id}`, updates)
    return response.data
  },

  async deleteDraft(id) {
    const response = await api.delete(`/drafts/${id}`)
    return response.data
  },
}

