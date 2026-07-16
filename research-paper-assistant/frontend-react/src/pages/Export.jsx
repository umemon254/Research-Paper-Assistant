import { useState } from 'react'
import { exportWord, exportExcel, downloadBlob } from '../api/client'
import { Panel, Button, ErrorBanner, Loading } from '../components/ui.jsx'
import PaperSelector from '../components/PaperSelector.jsx'

export default function Export() {
  const [selected, setSelected] = useState([])
  const [busy, setBusy] = useState(null) // 'word' | 'excel' | null
  const [error, setError] = useState(null)

  async function handleExport(format) {
    setError(null)
    setBusy(format)
    try {
      if (format === 'word') {
        const blob = await exportWord(selected)
        downloadBlob(blob, 'literature_review.docx')
      } else {
        const blob = await exportExcel(selected)
        downloadBlob(blob, 'literature_review.xlsx')
      }
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(null)
    }
  }

  return (
    <Panel
      title="Export literature review table"
      subtitle="Generates a table with Title, Authors, Year, Citations, Objective, Methodology, Findings, and Limitations"
    >
      <PaperSelector selected={selected} onChange={setSelected} />
      <ErrorBanner message={error} />
      <div className="export-options action-row">
        <Button
          variant="primary"
          onClick={() => handleExport('word')}
          disabled={selected.length === 0 || busy !== null}
        >
          {busy === 'word' ? 'Generating…' : 'Download as Word (.docx)'}
        </Button>
        <Button
          variant="brass"
          onClick={() => handleExport('excel')}
          disabled={selected.length === 0 || busy !== null}
        >
          {busy === 'excel' ? 'Generating…' : 'Download as Excel (.xlsx)'}
        </Button>
      </div>
      {busy && <Loading label="Generating your literature review table…" />}
    </Panel>
  )
}
