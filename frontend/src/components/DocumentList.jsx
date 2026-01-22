import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { getDocuments, getTags } from '../api'

function DocumentList() {
  const [documents, setDocuments] = useState([])
  const [tags, setTags] = useState([])
  const [selectedTag, setSelectedTag] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    loadTags()
  }, [])

  useEffect(() => {
    loadDocuments()
  }, [selectedTag])

  async function loadTags() {
    try {
      const data = await getTags()
      setTags(data)
    } catch (err) {
      console.error('Failed to load tags:', err)
    }
  }

  async function loadDocuments() {
    try {
      setLoading(true)
      const data = await getDocuments(selectedTag)
      setDocuments(data)
    } catch (err) {
      setError('Failed to load documents')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="loading">Loading documents...</div>
  }

  if (error) {
    return <div className="error">{error}</div>
  }

  return (
    <div className="document-list">
      <div className="document-list-header">
        <h2>Documents</h2>
        {tags.length > 0 && (
          <div className="tag-filter">
            <select
              value={selectedTag || ''}
              onChange={(e) => setSelectedTag(e.target.value || null)}
            >
              <option value="">All tags</option>
              {tags.map(tag => (
                <option key={tag.id} value={tag.name}>{tag.name}</option>
              ))}
            </select>
            {selectedTag && (
              <button
                className="clear-filter-btn"
                onClick={() => setSelectedTag(null)}
              >
                Clear
              </button>
            )}
          </div>
        )}
      </div>
      {documents.length === 0 ? (
        <div className="empty-state">
          {selectedTag
            ? `No documents with tag "${selectedTag}".`
            : 'No documents uploaded yet. Upload a PDF to get started.'}
        </div>
      ) : (
        documents.map(doc => (
          <div key={doc.id} className="document-item">
            <div>
              <Link to={`/documents/${doc.id}`}>{doc.filename}</Link>
              <div className="document-meta">
                {doc.page_count} pages | {formatFileSize(doc.file_size)} | {doc.status}
              </div>
              {doc.tags && doc.tags.length > 0 && (
                <div className="document-tags">
                  {doc.tags.map(tag => (
                    <span
                      key={tag.id}
                      className={`tag ${selectedTag === tag.name ? 'tag-active' : ''}`}
                      onClick={() => setSelectedTag(tag.name)}
                    >
                      {tag.name}
                    </span>
                  ))}
                </div>
              )}
            </div>
            <div className="document-meta">
              {new Date(doc.created_at).toLocaleDateString()}
            </div>
          </div>
        ))
      )}
    </div>
  )
}

function formatFileSize(bytes) {
  if (!bytes) return 'Unknown size'
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

export default DocumentList
