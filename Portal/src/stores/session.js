import { defineStore } from 'pinia'
import { ApiError, apiRequest } from '../api/http'

export const useSessionStore = defineStore('session', {
  state: () => ({
    user: null,
    csrfToken: null,
    initialized: false,
    loading: false,
    error: null,
  }),

  getters: {
    isAuthenticated: (state) => state.user !== null,
    isVisitor: (state) => state.user === null,
    isAdmin: (state) => state.user?.role === 'ADMIN',
    isForecaster: (state) => state.user?.role === 'PRONOSTICADOR',
    requiresPasswordChange: (state) => state.user?.must_change_password === true,
    fullName: (state) => [state.user?.first_name, state.user?.last_name]
      .filter(Boolean)
      .join(' '),
    initials: (state) => [state.user?.first_name, state.user?.last_name]
      .filter(Boolean)
      .map((name) => name.charAt(0).toUpperCase())
      .join('')
      .slice(0, 2),
    roleLabel: (state) => state.user?.role === 'ADMIN'
      ? 'Administrador'
      : state.user?.role === 'PRONOSTICADOR'
        ? 'Pronosticador'
        : '',
  },

  actions: {
    setUser(user) {
      if (!user) {
        this.clearUser()
        return
      }

      this.user = {
        ...user,
        role: user.role || (user.isAdmin === true || user.is_admin === true ? 'ADMIN' : 'PRONOSTICADOR'),
      }
      this.csrfToken = user.csrf_token || null
      this.initialized = true
      this.error = null
    },

    clearUser() {
      this.user = null
      this.csrfToken = null
      this.initialized = true
    },

    async initializeSession() {
      if (this.initialized) return

      this.loading = true
      this.error = null

      try {
        const user = await apiRequest('/auth/me')
        this.setUser(user)
      } catch (error) {
        if (error instanceof ApiError && error.status === 401) {
          this.clearUser()
          return
        }

        this.clearUser()
      } finally {
        this.loading = false
      }
    },

    async login(credentials) {
      this.loading = true
      this.error = null

      try {
        const user = await apiRequest('/auth/login', {
          method: 'POST',
          body: credentials,
        })
        this.setUser(user)
      } finally {
        this.loading = false
      }
    },

    async updateProfile(profile) {
      this.loading = true
      this.error = null

      try {
        const user = await apiRequest('/auth/me', {
          method: 'PATCH',
          body: profile,
          csrfToken: this.csrfToken,
        })
        this.setUser(user)
      } finally {
        this.loading = false
      }
    },

    async changePassword(passwords) {
      this.loading = true
      this.error = null

      try {
        const user = await apiRequest('/auth/password', {
          method: 'PATCH',
          body: passwords,
          csrfToken: this.csrfToken,
        })
        this.setUser(user)
      } finally {
        this.loading = false
      }
    },

    async logout() {
      if (!this.isAuthenticated) {
        this.clearUser()
        return true
      }

      this.loading = true
      this.error = null

      try {
        await apiRequest('/auth/logout', {
          method: 'POST',
          csrfToken: this.csrfToken,
        })
        this.clearUser()
        return true
      } catch (error) {
        if (error instanceof ApiError && error.status === 401) {
          this.clearUser()
          return true
        }
        this.error = error instanceof ApiError
          ? error.message
          : 'No pudimos cerrar la sesión.'
        return false
      } finally {
        this.loading = false
      }
    },
  },
})
