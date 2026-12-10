import { defineStore } from 'pinia'

export const useSessionStore = defineStore('session', {
  state: () => ({
    user: null,
    initialized: false,
    loading: false,
  }),

  getters: {
    isAuthenticated: (state) => state.user !== null,
    isVisitor: (state) => state.user === null,
    isAdmin: (state) => state.user?.isAdmin === true,
    isForecaster: (state) => state.user !== null && state.user?.isAdmin !== true,
  },

  actions: {
    setUser(user) {
      if (!user) {
        this.clearUser()
        return
      }

      this.user = {
        ...user,
        isAdmin: user.isAdmin === true || user.is_admin === true,
      }
      this.initialized = true
    },

    clearUser() {
      this.user = null
      this.initialized = true
    },

    async initializeSession() {
      if (this.initialized) return

      this.loading = true

      try {
        const apiUrl = import.meta.env.VITE_API_URL || '/api/v1'
        const response = await fetch(`${apiUrl}/auth/me`, {
          credentials: 'include',
        })

        if (!response.ok) {
          this.clearUser()
          return
        }

        const payload = await response.json()
        this.setUser(payload.user || payload)
      } catch {
        this.clearUser()
      } finally {
        this.loading = false
        this.initialized = true
      }
    },
  },
})
