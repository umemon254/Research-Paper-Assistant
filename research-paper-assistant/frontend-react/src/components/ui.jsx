import './ui.css'

export function Panel({ title, subtitle, children }) {
  return (
    <section className="panel">
      {title && (
        <div className="panel__header">
          <h2 className="panel__title">{title}</h2>
          {subtitle && <p className="panel__subtitle">{subtitle}</p>}
        </div>
      )}
      {children}
    </section>
  )
}

export function Button({ children, variant = 'primary', ...props }) {
  return (
    <button className={`btn btn--${variant}`} {...props}>
      {children}
    </button>
  )
}

export function ErrorBanner({ message }) {
  if (!message) return null
  return (
    <div className="banner banner--error" role="alert">
      <strong>Something went wrong.</strong> {message}
    </div>
  )
}

export function EmptyState({ children }) {
  return <div className="empty-state">{children}</div>
}

export function Loading({ label = 'Working…' }) {
  return (
    <div className="loading" role="status">
      <span className="loading__spinner" aria-hidden="true" />
      {label}
    </div>
  )
}
