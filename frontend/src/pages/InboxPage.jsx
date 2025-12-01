import { useState, useMemo } from 'react'
import { emailService } from '../services/emailService'
import EmailList from '../components/EmailList'
import Loader from '../components/Loader'
import SmartFilters from '../components/SmartFilters'
import BulkActions from '../components/BulkActions'
import useStore from '../store/useStore'

function InboxPage() {
  const { emails, setEmails, loading, setLoading, setError, setSuccess } = useStore()
  const [isLoading, setIsLoading] = useState(false)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedEmails, setSelectedEmails] = useState(new Set())
  const [filters, setFilters] = useState({})

  const loadEmails = async () => {
    try {
      setIsLoading(true)
      setLoading(true)
      const emailsData = await emailService.getAllEmails()
      setEmails(emailsData)
    } catch (error) {
      setError(error.response?.data?.detail || 'Failed to load emails')
    } finally {
      setIsLoading(false)
      setLoading(false)
    }
  }

  const handleLoadMock = async () => {
    try {
      setIsLoading(true)
      setLoading(true)
      await emailService.loadMockInbox()
      await loadEmails()
    } catch (error) {
      setError(error.response?.data?.detail || 'Failed to load mock inbox')
    } finally {
      setIsLoading(false)
      setLoading(false)
    }
  }

  const handleAnalyzeAll = async () => {
    if (emails.length === 0) {
      setError('No emails to analyze. Please load emails first.')
      return
    }

    try {
      setIsAnalyzing(true)
      setLoading(true)
      const result = await emailService.analyzeAllEmails()
      await loadEmails() // Reload emails to show updated categories
      setSuccess(`Successfully analyzed ${result.analyzed || result.updated || emails.length} emails with updated categorization prompt`)
    } catch (error) {
      setError(error.response?.data?.detail || 'Failed to analyze emails')
    } finally {
      setIsAnalyzing(false)
      setLoading(false)
    }
  }

  // Get unique categories for filters
  const categories = useMemo(() => {
    const cats = new Set()
    emails.forEach(email => {
      if (email.category) cats.add(email.category)
    })
    return Array.from(cats)
  }, [emails])

  // Filter emails based on search query and filters
  const filteredEmails = useMemo(() => {
    let filtered = emails
    
    // Apply search query
    if (searchQuery.trim()) {
    const query = searchQuery.toLowerCase()
      filtered = filtered.filter(
      (email) =>
        email.subject?.toLowerCase().includes(query) ||
        email.sender?.toLowerCase().includes(query) ||
        email.body?.toLowerCase().includes(query) ||
        email.category?.toLowerCase().includes(query)
    )
    }

    // Apply filters
    if (filters.category) {
      filtered = filtered.filter(email => email.category === filters.category)
    }

    if (filters.hasActionItems === 'yes') {
      filtered = filtered.filter(email => email.action_items && email.action_items.length > 0)
    } else if (filters.hasActionItems === 'no') {
      filtered = filtered.filter(email => !email.action_items || email.action_items.length === 0)
    }

    if (filters.hasDraft === 'yes') {
      filtered = filtered.filter(email => email.draft)
    } else if (filters.hasDraft === 'no') {
      filtered = filtered.filter(email => !email.draft)
    }

    if (filters.dateRange) {
      const now = new Date()
      filtered = filtered.filter(email => {
        const emailDate = new Date(email.timestamp)
        switch (filters.dateRange) {
          case 'today':
            return emailDate.toDateString() === now.toDateString()
          case 'week':
            const weekAgo = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000)
            return emailDate >= weekAgo
          case 'month':
            const monthAgo = new Date(now.getTime() - 30 * 24 * 60 * 60 * 1000)
            return emailDate >= monthAgo
          default:
            return true
        }
      })
    }

    return filtered
  }, [emails, searchQuery, filters])

  const handleFilterChange = (newFilters) => {
    setFilters(newFilters)
    setSelectedEmails(new Set()) // Clear selection when filters change
  }

  const handleBulkAction = async (action) => {
    if (selectedEmails.size === 0) return

    try {
      setIsLoading(true)
      await emailService.bulkAction(Array.from(selectedEmails), action)
      await loadEmails()
      setSelectedEmails(new Set())
    } catch (error) {
      setError(error.response?.data?.detail || 'Failed to perform bulk action')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div>
      <div className="mb-6">
        <div className="flex justify-between items-center mb-4">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Inbox</h1>
            <p className="text-gray-600 mt-1">
              {filteredEmails.length} of {emails.length} {emails.length === 1 ? 'email' : 'emails'}
            </p>
          </div>
          <div className="flex gap-3">
            <SmartFilters
              onFilterChange={handleFilterChange}
              categories={categories}
            />
            {emails.length > 0 && (
              <button
                onClick={handleAnalyzeAll}
                disabled={isAnalyzing || isLoading}
                className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isAnalyzing ? 'Analyzing...' : 'Analyze All Emails'}
              </button>
            )}
            <button
              onClick={handleLoadMock}
              disabled={isLoading || isAnalyzing}
              className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isLoading ? 'Loading...' : 'Load Mock Inbox'}
            </button>
          </div>
        </div>

        {/* Bulk Actions */}
        {selectedEmails.size > 0 && (
          <BulkActions
            selectedCount={selectedEmails.size}
            onAction={handleBulkAction}
            onClearSelection={() => setSelectedEmails(new Set())}
          />
        )}
        
        {/* Search Bar */}
        <div className="relative">
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
            <svg
              className="h-5 w-5 text-gray-400"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
              />
            </svg>
          </div>
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search emails by subject, sender, or content..."
            className="block w-full pl-10 pr-3 py-2 border border-gray-300 rounded-md leading-5 bg-white placeholder-gray-500 focus:outline-none focus:placeholder-gray-400 focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
          />
        </div>
      </div>
      <EmailList
        emails={filteredEmails}
        isLoading={isLoading}
        selectedEmails={selectedEmails}
        onSelectionChange={setSelectedEmails}
      />
    </div>
  )
}

export default InboxPage

