import { useEffect, useState } from 'react'
import { askResearch, fetchArtists } from './services/api'
import './styles.css'

function App() {
  const [artists, setArtists] = useState([])
  const [search, setSearch] = useState('')
  const [question, setQuestion] = useState('What is distinctive about the early mixtape era of The Weeknd?')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    fetchArtists().then(setArtists).catch(() => setError('Could not connect to the API. Is Flask running?'))
  }, [])

  async function handleSearch(event) {
    event.preventDefault()
    try {
      setArtists(await fetchArtists(search))
    } catch (err) {
      setError(err.message)
    }
  }

  async function handleAsk(event) {
    event.preventDefault()
    if (!question.trim()) return
    setLoading(true)
    setError('')
    setResult(null)
    try {
      setResult(await askResearch(question.trim()))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <a className="brand" href="#top"><span className="brand-mark">S</span> SONORA<span className="brand-sub">/ MUSIC INTELLIGENCE</span></a>
        <span className="status"><i /> PROTOTYPE / 001</span>
      </header>

      <section className="hero" id="top">
        <p className="eyebrow">A RESEARCH ENGINE FOR THE MUSIC OBSESSED</p>
        <h1>Go beyond<br /><em>the track.</em></h1>
        <p className="hero-copy">Explore the people, sounds, histories and hidden connections behind the music you love.</p>
      </section>

      <section className="workspace">
        <div className="section-heading"><span>01 / ARTIST INDEX</span><span>START EXPLORING</span></div>
        <form className="search-row" onSubmit={handleSearch}>
          <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search an artist..." aria-label="Search artists" />
          <button type="submit">SEARCH ↗</button>
        </form>
        <div className="artist-grid">
          {artists.map((artist, index) => (
            <article className="artist-card" key={artist.id}>
              <span className="card-index">0{index + 1}</span>
              <h3>{artist.name}</h3>
              <p>{artist.description}</p>
              <span className="card-foot">ARTIST PROFILE <b>↗</b></span>
            </article>
          ))}
        </div>
      </section>

      <section className="research-section">
        <div className="section-heading"><span>02 / ASK THE ARCHIVE</span><span>GROUNDED AI RESEARCH</span></div>
        <div className="research-panel">
          <div className="research-intro"><span className="spark">✳</span><h2>What do you want<br />to uncover?</h2><p>Ask a question. Sonora searches its music knowledge base and returns an answer with source references.</p></div>
          <form className="ask-form" onSubmit={handleAsk}>
            <textarea value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="Ask about an artist, album, sound, influence..." rows={4} />
            <button type="submit" disabled={loading}>{loading ? 'RESEARCHING…' : 'ASK SONORA ↗'}</button>
          </form>
          {error && <p className="error-message">{error}</p>}
          {result && <div className="answer-block"><div className="answer-label">RESEARCH RESPONSE</div><p className="answer-text">{result.answer}</p><div className="sources"><h3>SOURCES</h3>{result.sources.map((source) => <a href={source.url} target="_blank" rel="noreferrer" key={source.id}><span>[{source.id}] {source.title}</span><small>{source.source_name} ↗</small></a>)}</div></div>}
        </div>
      </section>
      <footer><span>SONORA / MUSIC INTELLIGENCE</span><span>BUILT FOR THE CURIOUS.</span></footer>
    </main>
  )
}

export default App
