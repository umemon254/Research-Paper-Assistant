import './PaperCard.css'

function callNumber(paperId) {
  return `P-${String(paperId).padStart(3, '0')}`
}

export default function PaperCard({ paper, selected, onToggle }) {
  const sourceLabel = paper.source_type === 'link' ? 'Link' : 'Upload'

  return (
    <button
      type="button"
      className={`paper-card ${selected ? 'paper-card--selected' : ''}`}
      onClick={() => onToggle && onToggle(paper.paper_id)}
      aria-pressed={selected}
    >
      <div className="paper-card__fold" aria-hidden="true" />
      <div className="paper-card__top">
        <span className="paper-card__callnumber">{callNumber(paper.paper_id)}</span>
        <span className={`paper-card__tab paper-card__tab--${paper.source_type || 'upload'}`}>
          {sourceLabel}
        </span>
      </div>
      <h3 className="paper-card__title">{paper.title}</h3>
      <div className="paper-card__meta">
        <span>{paper.authors || 'Authors not detected'}</span>
        <span className="paper-card__dot">·</span>
        <span>{paper.year || 'Year unknown'}</span>
      </div>
      {paper.citation_count != null && (
        <div className="paper-card__citations">{paper.citation_count} citations</div>
      )}
      {onToggle && (
        <div className="paper-card__check" aria-hidden="true">
          {selected ? '✓' : ''}
        </div>
      )}
    </button>
  )
}
