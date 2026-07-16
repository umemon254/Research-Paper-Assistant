import { useState } from 'react'
import { comparePapers } from '../api/client'
import { Panel, Button, ErrorBanner, Loading, EmptyState } from '../components/ui.jsx'
import PaperSelector from '../components/PaperSelector.jsx'
import Markdown from '../components/Markdown.jsx'
import ComparisonTable from '../components/ComparisonTable.jsx'

export default function Compare() {
  const [selected, setSelected] = useState([])
  const [result, setResult] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  async function handleCompare() {
    setError(null)
    setBusy(true)
    setResult(null)
    try {
      const data = await comparePapers(selected)
      setResult(data)
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <Panel
        title="Select papers to compare"
        subtitle="Choose 2 or more papers — methodology and limitations will be summarized and compared"
      >
        <PaperSelector selected={selected} onChange={setSelected} />
        <div className="action-row">
          <Button onClick={handleCompare} disabled={selected.length < 2 || busy}>
            Compare {selected.length > 0 ? `(${selected.length} selected)` : ''}
          </Button>
        </div>
        <ErrorBanner message={error} />
        {busy && <Loading label="Summarizing and comparing papers…" />}
      </Panel>

      {result && (
        <>
          <Panel
            title="Comparison table"
            subtitle="Scroll horizontally if you compared more than 2-3 papers"
          >
            <ComparisonTable papers={result.papers} />
          </Panel>

          <Panel title="Comparison analysis">
            <Markdown>{result.comparison}</Markdown>
          </Panel>
        </>
      )}

      {!result && !busy && selected.length === 0 && (
        <EmptyState>Select papers above, then click Compare to see the analysis here.</EmptyState>
      )}
    </>
  )
}


