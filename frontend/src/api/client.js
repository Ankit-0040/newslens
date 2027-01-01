import axios from 'axios'

// In development Vite proxies /api to FastAPI; in production set
// VITE_API_URL if the API is hosted on a different domain.
const api = axios.create({
  baseURL: `${import.meta.env.VITE_API_URL ?? ''}/api`,
  timeout: 15000,
})

export const getHealth = () => api.get('/health').then((res) => res.data)

export default api
