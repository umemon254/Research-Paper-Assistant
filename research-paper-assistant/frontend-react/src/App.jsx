import { useState } from 'react'
import Nav from './components/Nav.jsx'
import Upload from './pages/Upload.jsx'
import Chat from './pages/Chat.jsx'
import Compare from './pages/Compare.jsx'
import Clusters from './pages/Clusters.jsx'
import GapFinder from './pages/GapFinder.jsx'
import Export from './pages/Export.jsx'
import './pages/shared.css'
import './pages/Upload.css'
import './App.css'

const PAGES = {
  upload: Upload,
  chat: Chat,
  compare: Compare,
  clusters: Clusters,
  gaps: GapFinder,
  export: Export,
}

export default function App() {
  const [active, setActive] = useState('upload')
  const ActivePage = PAGES[active]

  return (
    <div className="app">
      <Nav active={active} onChange={setActive} />
      <main className="app__main">
        <ActivePage />
      </main>
    </div>
  )
}
