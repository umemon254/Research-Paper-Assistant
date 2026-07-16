import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import './Markdown.css'

/**
 * Renders LLM output as proper HTML - including GitHub-flavored-markdown
 * tables, which the LLM frequently returns for comparison-style prompts.
 * Without this, markdown table syntax (| a | b |) was showing up as raw
 * pipe-delimited text instead of an actual table.
 */
export default function Markdown({ children }) {
  return (
    <div className="markdown-body">
      <ReactMarkdown remarkPlugins={[remarkGfm]}>{children}</ReactMarkdown>
    </div>
  )
}
