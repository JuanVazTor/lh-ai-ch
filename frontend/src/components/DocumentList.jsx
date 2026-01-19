import { useEffect, useState, useMemo } from 'react'
import { Link } from 'react-router-dom'
import Select from 'react-select'
import { getAvailableTags } from '../api';

function DocumentList({ documents, loading, error }) {
  const [tags, setTags] = useState([]);
  const [selectedTags, setSelectedTags] = useState([]);

  const loadTags = async () => {
    try {
      const tags = await getAvailableTags();
      setTags(tags.map(tag => ({
        ...tag,
        value: tag.id,
        label: tag.label,
      })))
    } catch (err) {
      console.error('Failed to load tags:', err);
    }
  }

  useEffect(() => {
    loadTags()
  }, [])

  const filteredDocuments = useMemo(() => {
    if (selectedTags.length === 0) {
      return documents;
    }
    
    const selectedTagIds = selectedTags.map(tag => tag.value);
    return documents.filter(doc => {
      const docTagIds = doc.tags?.map(tag => tag.id) || [];
      return selectedTagIds.some(tagId => docTagIds.includes(tagId));
    });
  }, [documents, selectedTags]);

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
        <Select 
          options={tags}
          isMulti
          value={selectedTags}
          onChange={(tags) => {
            setSelectedTags(tags)
          }}
          placeholder="Select tags to filter..."
          isClearable
        />
      </div>
      {filteredDocuments.length === 0 ? (
        <div className="empty-state">
          {selectedTags.length > 0 
            ? "No documents match the selected tags."
            : "No documents uploaded yet. Upload a PDF to get started."}
        </div>
      ) : (
        filteredDocuments.map(doc => (
          <div key={doc.id} className="document-item">
            <div>
              <Link to={`/documents/${doc.id}`}>{doc.filename}</Link>
              <div className="document-meta">
                {doc.page_count} pages | {formatFileSize(doc.file_size)} | {doc.status}
              </div>
              <div>
                <div className="document-tag-wrapper">
                {doc.tags && doc.tags.length > 0 && 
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
