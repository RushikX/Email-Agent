import { create } from 'zustand'

const useStore = create((set) => ({
  // UI State
  sidebarOpen: true,
  setSidebarOpen: (open) => set({ sidebarOpen: open }),

  // Email State
  emails: [],
  selectedEmail: null,
  setEmails: (emails) => set({ emails }),
  setSelectedEmail: (email) => set({ selectedEmail: email }),

  // Loading State
  loading: false,
  setLoading: (loading) => set({ loading }),

  // Error State
  error: null,
  setError: (error) => set({ error }),
  clearError: () => set({ error: null }),

  // Success State
  success: null,
  setSuccess: (success) => set({ success }),
  clearSuccess: () => set({ success: null }),

  // Prompts State
  prompts: [],
  setPrompts: (prompts) => set({ prompts }),

  // Drafts State
  drafts: [],
  setDrafts: (drafts) => set({ drafts }),

  // Chat State
  chatHistory: [],
  addChatMessage: (message) =>
    set((state) => ({
      chatHistory: [...state.chatHistory, message],
    })),
  clearChatHistory: () => set({ chatHistory: [] }),
}))

export default useStore

