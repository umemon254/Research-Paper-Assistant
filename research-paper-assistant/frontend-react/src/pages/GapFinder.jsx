import { useState } from 'react'
import { findGaps } from '../api/client'
import { Panel, Button, ErrorBanner, Loading } from '../components/ui.jsx'
import PaperSelector from '../components/PaperSelector.jsx'
import Markdown from '../components/Markdown.jsx'

export default function GapFinder() {
  const [selected, setSelected] = useState([])
  const [result, setResult] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  async function handleRun() {
    setError(null)
    setBusy(true)
    setResult(null)
    try {
      const data = await findGaps(selected)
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
        title="Find a research gap"
        subtitle="Candidate directions worth investigating further — not a guarantee of novelty. Always confirm with a full literature search."
      >
        <PaperSelector selected={selected} onChange={setSelected} />
        <div className="action-row">
          <Button onClick={handleRun} disabled={selected.length === 0 || busy}>
            Suggest directions {selected.length > 0 ? `(${selected.length} selected)` : ''}
          </Button>
        </div>
        <ErrorBanner message={error} />
        {busy && <Loading label="Analyzing limitations and coverage…" />}
      </Panel>

      {result && (
        <>
          {result.common_limitations?.length > 0 && (
            <Panel title="Most common limitations (basis for the suggestions below)">
              <ul className="cluster-row__statements" style={{ paddingLeft: 'var(--space-4)' }}>
                {result.common_limitations.map((c, i) => (
                  <li key={i}>
                    {c.representative}{' '}
                    <span style={{ color: 'var(--accent-brass)', fontFamily: 'var(--font-mono)', fontSize: 11 }}>
                      ({c.count} paper{c.count === 1 ? '' : 's'})
                    </span>
                  </li>
                ))}
              </ul>
            </Panel>
          )}

          <Panel title="Candidate research directions">
            <Markdown>{result.research_gaps}</Markdown>
          </Panel>
        </>
      )}
    </>
  )
}
