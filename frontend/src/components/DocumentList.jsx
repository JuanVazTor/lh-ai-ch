import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getAvailableTags } from '../api';

function DocumentList({ documents, loading, error }) {
  const [tags, setTags] = useState([]);

  const loadTags = async () => {
    const tags = await getAvailableTags();
    setTags(tags)
  }

  useEffect(() => {
    loadTags()
  }, [])

  if (loading) {
    return <div className="loading">Loading documents...</div>
  }

  if (error) {
    return <div className="error">{error}</div>
  }

  return (
    <div className="document-list">
      <h2>Documents</h2>
      <div className="document-list-filters">
        <h3>Filters</h3>
        {/* <select name="tags-select" id="tag-select" multiple>
          {tags.length && tags.map(tag => <option key={tag.id} value={tag.id}>{tag.label}</option>)}
        </select> */}
      </div>
      {documents.length === 0 ? (
        <div className="empty-state">
          No documents uploaded yet. Upload a PDF to get started.
        </div>
      ) : (
        documents.map(doc => (
          <div key={doc.id} className="document-item">
            <div>
              <Link to={`/documents/${doc.id}`}>{doc.filename}</Link>
              <div className="document-meta">
                {doc.page_count} pages | {formatFileSize(doc.file_size)} | {doc.status}
              </div>
              <div>
                <div className="document-tag-wrapper">
                {doc.tags.length > 0 && 
                    doc.tags.map(tag => <span className="document-tag" key={tag.id}>{tag.label}</span>)
                  }
                <button className="document-tag document-tag-add-btn" onClick={(e) => {console.log(e)}}>+ Add tag</button>
                </div>
              </div>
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
