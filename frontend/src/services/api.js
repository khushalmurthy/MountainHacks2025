import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
})

// Create a separate instance for JSON requests
const apiJson = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Video endpoints
export const uploadVideo = async (file) => {
  const formData = new FormData()
  formData.append('file', file)
  const response = await api.post('/video/upload', formData)
  return response.data
}

export const getVideoStatus = async (jobId) => {
  const response = await api.get(`/video/status/${jobId}`)
  return response.data
}

export const getVideoProgress = async (jobId) => {
  const response = await api.get(`/video/progress/${jobId}`)
  return response.data
}

// Dimensions endpoints
export const createModelFromDimensions = async (dimensions) => {
  const response = await apiJson.post('/dimensions/create-model', dimensions)
  return response.data
}

export const compareBrands = async (dimensions, brand = null) => {
  const params = brand ? { brand } : {}
  const response = await apiJson.post('/dimensions/compare-brands', dimensions, { params })
  return response.data
}

export const getAvailableBrands = async () => {
  const response = await api.get('/dimensions/brands')
  return response.data
}

export const getDimensionProgress = async (jobId) => {
  const response = await api.get(`/dimensions/progress/${jobId}`)
  return response.data
}

// Model endpoints
export const getModel = async (modelId, format = 'obj') => {
  const response = await api.get(`/model/${modelId}?format=${format}`, {
    responseType: 'blob',
  })
  return response.data
}

export const getModelInfo = async (modelId) => {
  const response = await api.get(`/model/${modelId}/info`)
  return response.data
}

export const getBodyDimensions = async (modelId) => {
  const response = await api.get(`/model/${modelId}/dimensions`)
  return response.data
}

// Clothing endpoints
export const uploadClothing = async (file, clothingType, name) => {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('clothing_type', clothingType)
  if (name) formData.append('name', name)
  const response = await api.post('/clothing/upload', formData)
  return response.data
}

export const listClothing = async () => {
  const response = await api.get('/clothing/list')
  return response.data
}

export const tryOnClothing = async (modelId, clothingId, position = 'auto') => {
  const formData = new FormData()
  formData.append('clothing_id', clothingId)
  formData.append('position', position)
  const response = await api.post(`/clothing/try-on/${modelId}`, formData)
  return response.data
}

// Recommendations endpoints
export const getRecommendations = async (modelId, clothingType = null) => {
  const url = clothingType 
    ? `/recommendations/${modelId}/recommendations?clothing_type=${clothingType}`
    : `/recommendations/${modelId}/recommendations`
  const response = await api.get(url)
  return response.data
}

export const getSizeChart = async (modelId) => {
  const response = await api.get(`/recommendations/${modelId}/size-chart`)
  return response.data
}

export default api

