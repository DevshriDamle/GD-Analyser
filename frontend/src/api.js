import axios from 'axios'

function resolveBaseUrl() {
  const raw = (import.meta.env.VITE_BACKEND_URL || '').trim()
  if (!raw) return 'http://localhost:8000'
  // Handle ":8000" style values → use current host with provided port
  if (raw.startsWith(':')) {
    const { protocol, hostname } = window.location
    return `${protocol}//${hostname}${raw}`
  }
  // Handle "/api" style relative base → same origin
  if (raw.startsWith('/')) {
    const { protocol, host } = window.location
    return `${protocol}//${host}${raw}`
  }
  // Handle "localhost:8000" missing protocol
  if (!raw.startsWith('http://') && !raw.startsWith('https://')) {
    return `http://${raw}`
  }
  return raw
}

const BASE_URL = resolveBaseUrl()

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 1200000, // allow up to 20 minutes for large files and first-run model load
  withCredentials: false,
})

export async function uploadAudio(files) {
  const form = new FormData()
  files.forEach(f => form.append('files', f))
  const res = await api.post('/upload_audio', form)
  return res.data
}

export async function processAudio(files, topic, expectedSpeakers = 2) {
  const res = await api.post('/process', { files, topic, expected_speakers: expectedSpeakers })
  return res.data
}

export function reportUrl(filename) {
  return `${BASE_URL}/report/${filename}`
}
