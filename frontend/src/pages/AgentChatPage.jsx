import { useState, useEffect } from 'react'
import { useParams, Link, useNavigate } from 'react-router-dom'
import { agentService } from '../services/agentService'
import { emailService } from '../services/emailService'
import ChatUI from '../components/ChatUI'
import Loader from '../components/Loader'
import useStore from '../store/useStore'

function AgentChatPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { setError } = useStore()
  const [email, setEmail] = useState(null)
  const [emails, setEmails] = useState([])
  const [messages, setMessages] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  const [isLoadingEmail, setIsLoadingEmail] = useState(true)
  const [isLoadingEmails, setIsLoadingEmails] = useState(false)

  // Load chat history from localStorage
  useEffect(() => {
    if (id) {
      const savedHistory = localStorage.getItem(`chat_history_${id}`)
      if (savedHistory) {
        try {
          setMessages(JSON.parse(savedHistory))
        } catch (e) {
          console.error('Failed to load chat history', e)
        }
      }
    }
  }, [id])

  // Save chat history to localStorage
  useEffect(() => {
    if (id && messages.length > 0) {
      localStorage.setItem(`chat_history_${id}`, JSON.stringify(messages))
    }
  }, [messages, id])

  // Load emails list if no ID
  useEffect(() => {
    if (!id) {
      loadEmails()
    }
  }, [id])

  // Load email
  useEffect(() => {
    if (id) {
      loadEmail()
    } else {
      setIsLoadingEmail(false)
    }
  }, [id])

  const loadEmails = async () => {
    try {
      setIsLoadingEmails(true)
      const emailsData = await emailService.getAllEmails()
      setEmails(emailsData)
    } catch (error) {
      console.error('Error loading emails:', error)
      setError(error.response?.data?.detail || 'Failed to load emails')
    } finally {
      setIsLoadingEmails(false)
    }
  }

  const loadEmail = async () => {
    try {
      setIsLoadingEmail(true)
      const emailData = await emailService.getEmail(id)
      console.log('Loaded email data:', emailData)
      setEmail(emailData)
    } catch (error) {
      console.error('Error loading email:', error)
      setError(error.response?.data?.detail || 'Failed to load email')
      setEmail(null) // Ensure email is null on error
    } finally {
      setIsLoadingEmail(false)
    }
  }

  const handleSendMessage = async (message) => {
    // Check if this is an inbox-wide query (doesn't require email selection)
    const messageLower = message.toLowerCase()
    const isInboxQuery = !id && (
      messageLower.includes('show') || 
      messageLower.includes('list') || 
      messageLower.includes('all') ||
      messageLower.includes('find') ||
      messageLower.includes('get') ||
      messageLower.includes('display') ||
      messageLower.includes('inbox')
    )
    
    if (!id && !isInboxQuery) {
      setError('Please select an email first, or ask about all emails (e.g., "Show me all urgent emails")')
      return
    }

    // Add user message
    const userMessage = { role: 'user', content: message, timestamp: new Date().toISOString() }
    setMessages((prev) => [...prev, userMessage])

    try {
      setIsLoading(true)
      // Pass null as email_id for inbox-wide queries
      const response = await agentService.query(id || null, message)
      
      // Ensure we have a valid response
      const responseText = response?.response || response?.message || 'No response received'
      
      // Add assistant response
      const assistantMessage = {
        role: 'assistant',
        content: responseText,
        timestamp: new Date().toISOString(),
      }
      setMessages((prev) => [...prev, assistantMessage])
    } catch (error) {
      console.error('Error processing query:', error)
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to process query'
      setError(errorMessage)
      
      // Add error message as assistant response instead of removing user message
      const errorResponse = {
        role: 'assistant',
        content: `Error: ${errorMessage}`,
        timestamp: new Date().toISOString(),
      }
      setMessages((prev) => [...prev, errorResponse])
    } finally {
      setIsLoading(false)
    }
  }

  const handlePresetQuery = (query) => {
    // Check if trying to draft a reply for spam/scam email
    if (query.toLowerCase().includes('draft a reply') || query.toLowerCase().includes('draft reply')) {
      if (email && (email.category?.toLowerCase() === 'spam' || email.category?.toLowerCase() === 'scam')) {
        setError('Cannot generate drafts for spam or scam emails. It is not recommended to reply to suspicious emails.')
        return
      }
    }
    handleSendMessage(query)
  }

  const handleClearChat = () => {
    if (window.confirm('Are you sure you want to clear the chat history?')) {
      setMessages([])
      if (id) {
        localStorage.removeItem(`chat_history_${id}`)
      }
    }
  }

  const getCategoryColor = (category) => {
    const colors = {
      // New categories (assignment format)
      important: 'bg-blue-100 text-blue-800',
      'to-do': 'bg-orange-100 text-orange-800',
      newsletter: 'bg-green-100 text-green-800',
      spam: 'bg-red-100 text-red-800',
      // Legacy categories (for backward compatibility)
      work: 'bg-blue-100 text-blue-800',
      personal: 'bg-purple-100 text-purple-800',
      promotion: 'bg-yellow-100 text-yellow-800',
      other: 'bg-gray-100 text-gray-800',
    }
    return colors[category?.toLowerCase()] || colors.important
  }

  // Show email selection if no ID, but also allow inbox-wide queries
  if (!id) {
    return (
      <div className="max-w-4xl mx-auto">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-gray-900 mb-2">Agent Chat</h1>
          <p className="text-gray-600 mb-2">
            Select an email to chat about it, or ask inbox-wide questions like "Show me all urgent emails"
          </p>
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-3 mb-4">
            <p className="text-sm text-blue-800">
              <strong>Tip:</strong> You can ask questions about your entire inbox without selecting an email. 
              Try: "Show me all urgent emails", "List all spam emails", or "Find all important emails"
            </p>
          </div>
        </div>
        
        {/* Show chat interface for inbox-wide queries */}
        <div className="mb-6 bg-white rounded-lg border p-4">
          <ChatUI
            messages={messages}
            onSendMessage={handleSendMessage}
            isLoading={isLoading}
            onClearChat={handleClearChat}
          />
        </div>
        
        {/* Email selection */}
        <div className="mb-4">
          <h2 className="text-lg font-semibold text-gray-900 mb-3">Or select an email to chat about:</h2>
        </div>

        {isLoadingEmails ? (
          <div className="flex justify-center items-center h-64">
            <Loader size="lg" />
            <p className="ml-4 text-gray-500">Loading emails...</p>
          </div>
        ) : emails.length === 0 ? (
          <div className="text-center py-12 bg-white rounded-lg border">
            <p className="text-gray-500 text-lg mb-4">No emails found</p>
            <Link
              to="/"
              className="text-blue-600 hover:underline inline-block"
            >
              Go to Inbox to load emails
            </Link>
          </div>
        ) : (
          <div className="space-y-3">
            {emails.map((emailItem) => (
              <div
                key={emailItem.id}
                onClick={() => navigate(`/agent/${emailItem.id}`)}
                className="bg-white rounded-lg border border-gray-200 p-4 hover:shadow-md transition-shadow cursor-pointer"
              >
                <div className="flex justify-between items-start mb-2">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <h3 className="font-semibold text-gray-900">{emailItem.subject}</h3>
                      {emailItem.category && (
                        <span className={`px-2 py-1 text-xs font-medium rounded ${getCategoryColor(emailItem.category)}`}>
                          {emailItem.category}
                        </span>
                      )}
                    </div>
                    <p className="text-sm text-gray-600 mb-1">{emailItem.sender}</p>
                    <p className="text-xs text-gray-500">
                      {emailItem.timestamp ? new Date(emailItem.timestamp).toLocaleString() : 'No date'}
                    </p>
                  </div>
                </div>
                <p className="text-sm text-gray-700 line-clamp-2">
                  {emailItem.body?.substring(0, 150)}...
                </p>
                {emailItem.action_items && emailItem.action_items.length > 0 && (
                  <div className="mt-2 flex items-center gap-1 text-xs text-gray-600">
                    <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"
                      />
                    </svg>
                    <span>{emailItem.action_items.length} action item(s)</span>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    )
  }

  if (isLoadingEmail) {
    return (
      <div className="flex justify-center items-center h-64">
        <Loader size="lg" />
        <p className="ml-4 text-gray-500">Loading email...</p>
      </div>
    )
  }

  if (!email) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500 text-lg">Email not found</p>
        <p className="text-gray-400 text-sm mt-2">Email ID: {id}</p>
        <Link to="/" className="text-blue-600 hover:underline mt-4 inline-block">
          Go to Inbox
        </Link>
      </div>
    )
  }

  return (
    <div className="flex flex-col lg:flex-row gap-6 min-h-[600px]">
      {/* Left Panel - Email Preview */}
      <div className="w-full lg:w-1/3 bg-white rounded-lg shadow-sm border p-6 overflow-y-auto" style={{ maxHeight: 'calc(100vh - 12rem)' }}>
        <div className="mb-4">
          <Link to={`/email/${id}`} className="text-blue-600 hover:underline text-sm">
            ← View full email
          </Link>
        </div>
        
        {email && (
          <>
            <div className="mb-4">
              <div className="flex items-start justify-between mb-2">
                <h2 className="text-lg font-bold text-gray-900 flex-1 break-words">{email.subject || 'No Subject'}</h2>
                {email.category && (
                  <span className={`px-2 py-1 text-xs font-medium rounded ${getCategoryColor(email.category)} ml-2 flex-shrink-0`}>
                    {email.category}
                  </span>
                )}
              </div>
              <p className="text-sm text-gray-600 mb-1 break-words">{email.sender || 'Unknown Sender'}</p>
              <p className="text-xs text-gray-500">
                {email.timestamp ? new Date(email.timestamp).toLocaleString() : 'No date'}
              </p>
            </div>

            <div className="border-t border-gray-200 pt-4">
              <p className="text-sm text-gray-700 whitespace-pre-wrap break-words">
                {email.body || 'No email body content'}
              </p>
            </div>

            {email.action_items && Array.isArray(email.action_items) && email.action_items.length > 0 && (
              <div className="mt-4 pt-4 border-t border-gray-200">
                <h3 className="text-sm font-semibold text-gray-900 mb-2">Action Items</h3>
                <ul className="list-disc list-inside space-y-1">
                  {email.action_items.slice(0, 3).map((item, index) => (
                    <li key={index} className="text-xs text-gray-700">{item}</li>
                  ))}
                </ul>
              </div>
            )}
          </>
        )}
      </div>

      {/* Right Panel - Chat */}
      <div className="w-full lg:flex-1 bg-white rounded-lg shadow-sm border flex flex-col" style={{ maxHeight: 'calc(100vh - 12rem)' }}>
        <div className="p-4 border-b border-gray-200 flex-shrink-0">
          <div className="flex items-center justify-between">
            <div>
          <h2 className="text-lg font-semibold text-gray-900">Agent Chat</h2>
          <p className="text-sm text-gray-600">Ask questions about this email</p>
            </div>
            {messages.length > 0 && (
              <button
                onClick={handleClearChat}
                className="flex items-center gap-2 px-3 py-1.5 text-sm text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded-md transition-colors"
                title="Clear chat history"
              >
                <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
                  />
                </svg>
                Clear Chat
              </button>
            )}
          </div>
        </div>

        {/* Preset Queries */}
          <div className="p-4 border-b border-gray-200 flex-shrink-0">
            <p className="text-sm text-gray-600 mb-3">Quick actions:</p>
            <div className="flex flex-wrap gap-2">
              <button
                onClick={() => handlePresetQuery('Summarize this email')}
                disabled={isLoading}
                className="px-3 py-1.5 text-sm bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Summarize
              </button>
              <button
                onClick={() => handlePresetQuery('What tasks do I need to do?')}
                disabled={isLoading}
                className="px-3 py-1.5 text-sm bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                What tasks do I need to do?
              </button>
              <button
                onClick={() => handlePresetQuery('Draft a reply')}
                disabled={isLoading || (email && (email.category?.toLowerCase() === 'spam' || email.category?.toLowerCase() === 'scam'))}
                className={`px-3 py-1.5 text-sm rounded-md transition-colors disabled:opacity-50 disabled:cursor-not-allowed ${
                  email && (email.category?.toLowerCase() === 'spam' || email.category?.toLowerCase() === 'scam')
                    ? 'bg-red-100 text-red-700 hover:bg-red-200'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
                title={email && (email.category?.toLowerCase() === 'spam' || email.category?.toLowerCase() === 'scam') ? 'Cannot draft replies for spam/scam emails' : ''}
              >
                Draft a reply
              </button>
            </div>
            {email && (email.category?.toLowerCase() === 'spam' || email.category?.toLowerCase() === 'scam') && (
              <div className="mt-2 p-2 bg-red-50 border border-red-200 rounded-md">
                <p className="text-xs text-red-700">
                  Warning: This email is marked as spam/scam. Drafting a reply is disabled for your safety.
                </p>
          </div>
        )}
        </div>

        <div className="flex-1 min-h-0">
          <ChatUI
            messages={messages}
            onSendMessage={handleSendMessage}
            isLoading={isLoading}
          />
        </div>
      </div>
    </div>
  )
}

export default AgentChatPage

