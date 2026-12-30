const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000'

export async function fetchArtists(query = '') {
  const response = await fetch(`${API_URL}/api/artists?q=${encodeURIComponent(query)}`)
  if (!response.ok) throw new Error('Could not load artists')
  return response.json()
}

export async function askResearch(question) {
  const response = await fetch(`${API_URL}/api/research/ask`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question }),
  })
  const data = await response.json()
  if (!response.ok) throw new Error(data.error || 'Research request failed')
  return data
}
