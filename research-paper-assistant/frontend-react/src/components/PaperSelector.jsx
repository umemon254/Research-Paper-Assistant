import { useState, useEffect } from 'react'
import { listPapers } from '../api/client'
import PaperCard from './PaperCard.jsx'
import { EmptyState } from './ui.jsx'

export default function PaperSelector({ selected, onChange }) {
  const [papers, setPapers] = useState([])
  const [loaded, setLoaded] = useState(false)

  useEffect(() => {
    listPapers().then((data) => {
      setPapers(data)
      setLoaded(true)
    })
  }, [])

  function toggle(paperId) {
    if (selected.includes(paperId)) {
      onChange(selected.filter((id) => id !== paperId))
    } else {
      onChange([...selected, paperId])
    }
  }

  if (loaded && papers.length === 0) {
    return <EmptyState>No papers uploaded yet — add some on the Upload tab first.</EmptyState>
  }

  return (
    <div className="card-grid">
      {papers.map((p) => (
        <PaperCard key={p.paper_id} paper={p} selected={selected.includes(p.paper_id)} onToggle={toggle} />
      ))}
    </div>
  )
}
