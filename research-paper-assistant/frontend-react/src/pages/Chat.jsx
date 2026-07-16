import { useState, useRef, useEffect } from 'react'
import { askQuestion } from '../api/client'
import { Panel, Button, ErrorBanner } from '../components/ui.jsx'
import PaperSelector from '../components/PaperSelector.jsx'
import Markdown from '../components/Markdown.jsx'
import './Chat.css'

export default function Chat() {
  const [selected, setSelected] = useState([])
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState([])
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  async function handleAsk(e) {
    e.preventDefault()
    const q = question.trim()
    if (!q || selected.length === 0 || busy) return

    setError(null)
    setBusy(true)
    setMessages((prev) => [...prev, { role: 'user', text: q }])
    setQuestion('')

    try {
      const data = await askQuestion(selected, q)
      setMessages((prev) => [...prev, { role: 'assistant', text: data.answer, sources: data.sources }])
    } catch (err) {
      setError(err.message)
      setMessages((prev) => prev.slice(0, -1)) // remove the user message that failed to get an answer
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <Panel
        title="Chat with your papers"
        subtitle="Ask a free-form question — answers are grounded in the actual text of your selected papers, with sources shown below each answer"
      >
        <PaperSelector selected={selected} onChange={setSelected} />
      </Panel>

      <Panel>
        <div className="chat-window">
          {messages.length === 0 && (
            <div className="chat-empty">
              Select paper(s) above, then ask a question below — e.g. "What datasets did these
              papers use?" or "How do the evaluation methods differ?"
            </div>
          )}

          {messages.map((m, i) => (
            <div key={i} className={`chat-message chat-message--${m.role}`}>
              <div className="chat-message__label">{m.role === 'user' ? 'You' : 'Assistant'}</div>
              {m.role === 'assistant' ? <Markdown>{m.text}</Markdown> : <p>{m.text}</p>}
              {m.sources && m.sources.length > 0 && (
                <div className="chat-message__sources">
                  Sources: {m.sources.map((s) => s.title).join(' · ')}
                </div>
              )}
            </div>
          ))}

          {busy && (
            <div className="chat-message chat-message--assistant">
              <div className="chat-message__label">Assistant</div>
              <p className="chat-typing">Reading through the papers…</p>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        <ErrorBanner message={error} />

        <form className="chat-input-row" onSubmit={handleAsk}>
          <input
            type="text"
            placeholder={
              selected.length === 0
                ? 'Select at least one paper above first…'
                : 'Ask a question about the selected paper(s)…'
            }
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            disabled={selected.length === 0 || busy}
          />
          <Button type="submit" disabled={selected.length === 0 || !question.trim() || busy}>
            Ask
          </Button>
        </form>
      </Panel>
    </>
  )
}
