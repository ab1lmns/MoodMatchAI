import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export const detectEmotion = async (imageBlob) => {
  const form = new FormData()
  form.append('file', imageBlob, 'frame.jpg')
  const { data } = await api.post('/emotions/detect', form)
  return data
}

export const matchMood = async (imageBlob) => {
  const form = new FormData()
  form.append('file', imageBlob, 'frame.jpg')
  const { data } = await api.post('/playlists/match', form)
  return data
}

export const getSessions = async (limit = 20) => {
  const { data } = await api.get(`/sessions/?limit=${limit}`)
  return data
}

export const getStats = async () => {
  const { data } = await api.get('/sessions/stats/summary')
  return data
}

export const deleteSession = async (id) => {
  await api.delete(`/sessions/${id}`)
}