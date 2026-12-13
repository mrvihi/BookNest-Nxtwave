import axios from 'axios'
const api = axios.create({ baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api' })
api.interceptors.request.use(config => {
  const token = localStorage.getItem('booknest_access')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})
api.interceptors.response.use(r => r, async error => {
  const original = error.config
  const refresh = localStorage.getItem('booknest_refresh')
  if (error.response?.status === 401 && refresh && !original?._retry && !original?.url?.includes('/auth/login/')) {
    original._retry = true
    try {
      const response = await axios.post(`${api.defaults.baseURL}/auth/refresh/`, { refresh })
      localStorage.setItem('booknest_access', response.data.access)
      original.headers.Authorization = `Bearer ${response.data.access}`
      return api(original)
    } catch { localStorage.removeItem('booknest_access'); localStorage.removeItem('booknest_refresh') }
  }
  return Promise.reject(error)
})
export default api
