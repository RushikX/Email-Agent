import api from './api'

export const promptService = {
  async getPrompts() {
    const response = await api.get('/prompts')
    return response.data
  },

  async getPrompt(id) {
    const response = await api.get(`/prompts/${id}`)
    return response.data
  },

  async createPrompt(prompt) {
    const response = await api.post('/prompts', prompt)
    return response.data
  },

  async updatePrompt(id, prompt) {
    const response = await api.put(`/prompts/${id}`, prompt)
    return response.data
  },
}

