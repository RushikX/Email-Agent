import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import InboxPage from './pages/InboxPage'
import EmailDetailsPage from './pages/EmailDetailsPage'
import PromptConfigPage from './pages/PromptConfigPage'
import AgentChatPage from './pages/AgentChatPage'
import DraftsPage from './pages/DraftsPage'
import AnalyticsPage from './pages/AnalyticsPage'

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<InboxPage />} />
          <Route path="/email/:id" element={<EmailDetailsPage />} />
          <Route path="/analytics" element={<AnalyticsPage />} />
          <Route path="/prompts" element={<PromptConfigPage />} />
          <Route path="/agent/:id" element={<AgentChatPage />} />
          <Route path="/agent" element={<AgentChatPage />} />
          <Route path="/drafts" element={<DraftsPage />} />
        </Routes>
      </Layout>
    </Router>
  )
}

export default App

