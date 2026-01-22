import { useState } from 'react'
import { uploadDocument } from '../api'

function UploadForm() {
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState(null)

  async function handleSubmit(e) {
    e.preventDefault()
    if (!file) return

    try {
      setUploading(true)
      setError(null)
      await uploadDocument(file)
      setFile(null)
      e.target.reset()
      window.location.reload()
    } catch (err) {
      setError(err?.message || 'Failed to upload document')
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="upload-form">
      <h2>Upload Document</h2>
      {error && <div className="error">{error}</div>}
      <form onSubmit={handleSubmit}>
        <input
          type="file"
          accept="application/pdf,.pdf"
          onChange={(e) => {
            const next = e.target.files?.[0] || null
            setError(null)
            setFile(null)
            if (!next) return

            const nameOk = (next.name || '').toLowerCase().endsWith('.pdf')
            const typeOk = (next.type || '').toLowerCase() === 'application/pdf'
            if (!nameOk && !typeOk) {
              setError('Only PDF files are supported')
              e.target.value = ''
              return
            }

            setFile(next)
          }}
          disabled={uploading}
        />
        <button type="submit" disabled={!file || uploading}>
          {uploading ? 'Uploading...' : 'Upload'}
        </button>
      </form>
    </div>
  )
}

export default UploadForm
