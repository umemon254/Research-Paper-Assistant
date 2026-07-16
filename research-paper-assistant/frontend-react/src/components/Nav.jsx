import './Nav.css'

const TABS = [
  { id: 'upload', label: 'Upload' },
  { id: 'chat', label: 'Chat' },
  { id: 'compare', label: 'Compare' },
  { id: 'clusters', label: 'Common Limitations' },
  { id: 'gaps', label: 'Gap Finder' },
  { id: 'export', label: 'Export' },
]

export default function Nav({ active, onChange }) {
  return (
    <header className="nav">
      <div className="nav__brand">
        <span className="nav__brand-mark">§</span>
        <div>
          <h1 className="nav__title">Research Paper Comparison Assistant</h1>
          <p className="nav__subtitle">Upload, compare, and find gaps across academic papers</p>
        </div>
      </div>
      <nav className="nav__tabs" aria-label="Sections">
        {TABS.map((tab) => (
          <button
            key={tab.id}
            className={`nav__tab ${active === tab.id ? 'nav__tab--active' : ''}`}
            onClick={() => onChange(tab.id)}
          >
            {tab.label}
          </button>
        ))}
      </nav>
    </header>
  )
}
