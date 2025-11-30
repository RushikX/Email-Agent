import api from './api'

export const emailService = {
  async getAllEmails() {
    const response = await api.get('/emails')
    return response.data
  },

  async getEmail(id) {
    const response = await api.get(`/emails/${id}`)
    return response.data
  },

  async loadMockInbox(clearExisting = true) {
    const response = await api.post(`/emails/load_mock?clear_existing=${clearExisting}`)
    return response.data
  },

  async analyzeEmail(id) {
    const response = await api.post(`/emails/${id}/analyze`)
    return response.data
  },

  async analyzeAllEmails() {
    const response = await api.post('/emails/analyze_all')
    return response.data
  },

  async getAnalytics() {
    const response = await api.get('/emails/analytics')
    return response.data
  },

  async bulkAction(emailIds, action) {
    const response = await api.post('/emails/bulk-action', {
      email_ids: emailIds,
      action: action
    })
    return response.data
  },

  async getPriorityScore(emailId) {
    const response = await api.post(`/emails/${emailId}/priority-score`)
    return response.data
  },
}
