import { useState } from 'react'
import { getClusters } from '../api/client'
import { Panel, Button, ErrorBanner, Loading, EmptyState } from '../components/ui.jsx'
import PaperSelector from '../components/PaperSelector.jsx'

export default function Clusters() {
  const [selected, setSelected] = useState([])
  const [clusters, setClusters] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  async function handleRun() {
    setError(null)
    setBusy(true)
    setClusters(null)
    try {
      const data = await getClusters(selected)
      setClusters(data.clusters)
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <Panel
        title="Find common limitations"
        subtitle="Groups similar limitation statements across your selected papers, ranked by how many papers share them"
      >
        <PaperSelector selected={selected} onChange={setSelected} />
        <div className="action-row">
          <Button onClick={handleRun} disabled={selected.length === 0 || busy}>
            Analyze {selected.length > 0 ? `(${selected.length} selected)` : ''}
          </Button>
        </div>
        <ErrorBanner message={error} />
        {busy && <Loading label="Clustering limitation statements…" />}
      </Panel>

      {clusters && (
        <Panel
          title={`${clusters.length} distinct limitation${clusters.length === 1 ? '' : 's'} found`}
          subtitle="Most commonly shared limitations appear first"
        >
          {clusters.length === 0 ? (
            <EmptyState>No limitation statements were detected in the selected papers.</EmptyState>
          ) : (
            <div className="cluster-list">
              {clusters.map((c, i) => (
                <div className="cluster-row" key={i}>
                  <div className="cluster-row__count">
                    {c.count}
                    <span className="cluster-row__count-label">
                      paper{c.count === 1 ? '' : 's'}
                    </span>
                  </div>
                  <div className="cluster-row__body">
                    <h4>{c.representative}</h4>
                    {c.statements.length > 1 && (
                      <ul className="cluster-row__statements">
                        {c.statements.map((s, j) => (
                          <li key={j}>{s}</li>
                        ))}
                      </ul>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </Panel>
      )}
    </>
  )
}
