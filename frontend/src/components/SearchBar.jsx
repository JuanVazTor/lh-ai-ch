import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { searchDocuments } from '../api'

function SearchBar() {
  const containerRef = useRef(null)
  const [query, setQuery] = useState('')
  const [results, setResults] = useState([])
  const [showResults, setShowResults] = useState(false)
  const [searching, setSearching] = useState(false)
  const [hasSearched, setHasSearched] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    function handlePointerDown(e) {
      const el = containerRef.current
      if (!el) return
      if (!el.contains(e.target)) {
        setShowResults(false)
        setHasSearched(false)
        setResults([])
        setError(null)
      }
    }

    document.addEventListener('mousedown', handlePointerDown)
    document.addEventListener('touchstart', handlePointerDown)
    return () => {
      document.removeEventListener('mousedown', handlePointerDown)
      document.removeEventListener('touchstart', handlePointerDown)
    }
  }, [])

  async function handleSearch(e) {
    e.preventDefault()
    if (!query.trim()) return

    try {
      setSearching(true)
      setHasSearched(true)
      setError(null)
      const data = await searchDocuments(query)
      setResults(data)
      setShowResults(true)
    } catch (err) {
      console.error('Search failed:', err)
      setError(err?.message || 'Search failed')
      setShowResults(true)
    } finally {
      setSearching(false)
    }
  }

  return (
    <div className="search-container" ref={containerRef}>
      <form className="search-bar" onSubmit={handleSearch}>
        <input
          type="text"
          placeholder="Search documents..."
          value={query}
          onChange={(e) => {
            const next = e.target.value
            setQuery(next)
            setShowResults(false)
            setHasSearched(false)
            setResults([])
            setError(null)
          }}
          onFocus={() => hasSearched && setShowResults(true)}
        />
        <button type="submit" disabled={searching}>
          {searching ? '...' : 'Search'}
        </button>
      </form>
      {showResults && (
        <div className="search-results">
          {error ? (
            <div className="result-item" style={{ color: '#e74c3c' }}>
              {error}
            </div>
          ) : results.length === 0 ? (
            <div className="result-item">
              No results found for "{query.trim()}"
            </div>
          ) : (
            results.map(result => (
              <div key={result.id} className="result-item">
                <Link
                  to={`/documents/${result.id}`}
                  onClick={() => setShowResults(false)}
                >
                  {result.filename}
                </Link>
                <div className="snippet">{result.snippet}</div>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  )
}

export default SearchBar
