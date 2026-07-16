import './ComparisonTable.css'

const ROWS = [
  { key: 'authors', label: 'Authors', fallback: 'Not detected' },
  { key: 'year', label: 'Year', fallback: 'Unknown' },
  { key: 'citation_count', label: 'Citations', fallback: 'N/A' },
  { key: 'objective', label: 'Objective', fallback: 'Not available' },
  { key: 'methodology_summary', label: 'Methodology', fallback: 'Not available' },
  { key: 'findings', label: 'Findings', fallback: 'Not available' },
  { key: 'limitation_summary', label: 'Limitations', fallback: 'Not available' },
]

export default function ComparisonTable({ papers }) {
  return (
    <div className="comparison-table-wrap">
      <table className="comparison-table">
        <thead>
          <tr>
            <th className="comparison-table__corner">Aspect</th>
            {papers.map((p) => (
              <th key={p.paper_id}>{p.title}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {ROWS.map((row) => (
            <tr key={row.key}>
              <th scope="row">{row.label}</th>
              {papers.map((p) => {
                const value = p[row.key]
                const display = value === null || value === undefined || value === '' ? row.fallback : value
                return <td key={p.paper_id}>{display}</td>
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
