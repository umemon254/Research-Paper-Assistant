import { useState, useEffect, useCallback } from 'react'
import { uploadFile, uploadLink, listPapers } from '../api/client'
import { Panel, Button, ErrorBanner, Loading, EmptyState } from '../components/ui.jsx'
import PaperCard from '../components/PaperCard.jsx'

export default function Upload() {
  const [papers, setPapers] = useState([])
  const [linkUrl, setLinkUrl] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)
  const [statusLines, setStatusLines] = useState([])

  const refreshPapers = useCallback(async () => {
    try {
      const data = await listPapers()
      setPapers(data)
    } catch (e) {
      setError(e.message)
    }
  }, [])

  useEffect(() => {
    refreshPapers()
  }, [refreshPapers])

  async function handleFiles(fileList) {
    setError(null)
    setBusy(true)
    setStatusLines([])
    const files = Array.from(fileList)
    for (const file of files) {
      try {
        const result = await uploadFile(file)
        setStatusLines((prev) => [
          ...prev,
          `✓ ${file.name} → "${result.title}" (${result.sections_found.length} sections, ${result.limitations_extracted} limitations detected)`,
        ])
      } catch (e) {
        setStatusLines((prev) => [...prev, `✗ ${file.name}: ${e.message}`])
      }
    }
    setBusy(false)
    refreshPapers()
  }

  async function handleLinkSubmit(e) {
    e.preventDefault()
    if (!linkUrl.trim()) return
    setError(null)
    setBusy(true)
    setStatusLines([])
    try {
      const result = await uploadLink(linkUrl.trim())
      setStatusLines([`✓ Fetched "${result.title}" from link`])
      setLinkUrl('')
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
      refreshPapers()
    }
  }

  return (
    <>
      <Panel
        title="Add a paper"
        subtitle="Upload a PDF directly, or paste a direct link to a PDF"
      >
        <ErrorBanner message={error} />

        <div className="upload-row">
          <label className="dropzone">
            <input
              type="file"
              accept="application/pdf"
              multiple
              hidden
              onChange={(e) => handleFiles(e.target.files)}
            />
            <span className="dropzone__icon" aria-hidden="true">⤒</span>
            <span>Click to choose PDF file(s)</span>
          </label>

          <form className="link-form" onSubmit={handleLinkSubmit}>
            <label htmlFor="link-input" className="link-form__label">
              Or paste a direct PDF link
            </label>
            <div className="link-form__row">
              <input
                id="link-input"
                type="url"
                placeholder="https://example.com/paper.pdf"
                value={linkUrl}
                onChange={(e) => setLinkUrl(e.target.value)}
              />
              <Button type="submit" disabled={busy || !linkUrl.trim()}>
                Fetch
              </Button>
            </div>
          </form>
        </div>

        {busy && <Loading label="Processing paper(s)…" />}

        {statusLines.length > 0 && (
          <ul className="status-list">
            {statusLines.map((line, i) => (
              <li key={i}>{line}</li>
            ))}
          </ul>
        )}
      </Panel>

      <Panel title={`Papers in your library (${papers.length})`}>
        {papers.length === 0 ? (
          <EmptyState>No papers yet — upload one above to get started.</EmptyState>
        ) : (
          <div className="card-grid">
            {papers.map((p) => (
              <PaperCard key={p.paper_id} paper={p} />
            ))}
          </div>
        )}
      </Panel>
    </>
  )
}
