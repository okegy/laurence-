import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL: `${API_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor for auth token
api.interceptors.request.use(
  (config) => {
    // Get token from localStorage (set by auth store)
    if (typeof window !== 'undefined') {
      try {
        const authData = localStorage.getItem('omnifair-auth')
        if (authData) {
          const parsed = JSON.parse(authData)
          if (parsed.state?.token) {
            config.headers.Authorization = `Bearer ${parsed.state.token}`
          }
        }
      } catch (e) {
        // Ignore errors
      }
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      // The auth store will handle logout
      window.location.href = '/'
    }
    return Promise.reject(error)
  }
)

// API endpoints
export const authAPI = {
  login: (username: string, password: string) => {
    const formData = new FormData()
    formData.append('username', username)
    formData.append('password', password)
    return api.post('/auth/login', formData, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    })
  },
  me: () => api.get('/auth/me'),
  register: (data: any) => api.post('/auth/register', data),
}

export const deliveryAPI = {
  list: (params?: any) => api.get('/deliveries', { params }),
  get: (id: number) => api.get(`/deliveries/${id}`),
  create: (data: any) => api.post('/deliveries', data),
  assign: (id: number, data: any) => api.post(`/deliveries/${id}/assign`, data),
  updateStatus: (id: number, status: string) => 
    api.put(`/deliveries/${id}/status`, { status }),
  getExplanation: (id: number) => api.get(`/deliveries/${id}/explanation`),
}

export const driverAPI = {
  list: (params?: any) => api.get('/drivers', { params }),
  get: (id: number) => api.get(`/drivers/${id}`),
  create: (data: any) => api.post('/drivers', data),
  update: (id: number, data: any) => api.put(`/drivers/${id}`, data),
  getFairnessMetrics: (id: number) => api.get(`/drivers/${id}/fairness-metrics`),
  updateLocation: (id: number, lat: number, lng: number) => 
    api.post(`/drivers/${id}/location`, { lat, lng }),
  toggleAvailability: (id: number, available: boolean) => 
    api.post(`/drivers/${id}/availability`, { available }),
}

export const routeAPI = {
  list: (params?: any) => api.get('/routes', { params }),
  get: (id: number) => api.get(`/routes/${id}`),
  optimize: (data: any) => api.post('/routes/optimize', data),
  updateStatus: (id: number, status: string) => 
    api.put(`/routes/${id}/status`, { status }),
  getExplanation: (id: number) => api.get(`/routes/${id}/explanation`),
}

export const analyticsAPI = {
  getDashboard: () => api.get('/analytics/dashboard'),
  getFairnessReport: (days: number = 7) => 
    api.get('/analytics/fairness-report', { params: { days } }),
  getMLPerformance: () => api.get('/analytics/ml-performance'),
  getAuditTrail: (params?: any) => api.get('/analytics/audit-trail', { params }),
  retrainModel: () => api.post('/analytics/retrain-model'),
}