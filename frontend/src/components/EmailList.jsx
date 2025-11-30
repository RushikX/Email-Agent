import { useState, useEffect } from 'react'
import EmailCard from './EmailCard'
import Loader from './Loader'

function EmailList({ emails, isLoading, selectedEmails = new Set(), onSelectionChange }) {
  const [selectMode, setSelectMode] = useState(false)

  useEffect(() => {
    if (selectedEmails.size === 0) {
      setSelectMode(false)
    }
  }, [selectedEmails])

  const toggleSelectAll = () => {
    if (selectedEmails.size === emails.length) {
      onSelectionChange(new Set())
    } else {
      onSelectionChange(new Set(emails.map(e => e.id)))
    }
  }

  if (isLoading) {
    return (
      <div className="flex justify-center items-center h-64">
        <Loader size="lg" />
      </div>
    )
  }

  if (!emails || emails.length === 0) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500 text-lg">No emails found</p>
        <p className="text-gray-400 text-sm mt-2">Try loading the mock inbox</p>
      </div>
    )
  }

  return (
    <div>
      {emails.length > 0 && (
        <div className="mb-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setSelectMode(!selectMode)}
              className="text-sm text-gray-600 hover:text-gray-900"
            >
              {selectMode ? 'Cancel Selection' : 'Select Emails'}
            </button>
            {selectMode && (
              <button
                onClick={toggleSelectAll}
                className="text-sm text-blue-600 hover:text-blue-700"
              >
                {selectedEmails.size === emails.length ? 'Deselect All' : 'Select All'}
              </button>
            )}
          </div>
        </div>
      )}
      <div className="space-y-4">
        {emails.map((email) => (
          <EmailCard
            key={email.id}
            email={email}
            selectMode={selectMode}
            isSelected={selectedEmails.has(email.id)}
            onToggleSelect={(id) => {
              const newSelection = new Set(selectedEmails)
              if (newSelection.has(id)) {
                newSelection.delete(id)
              } else {
                newSelection.add(id)
              }
              onSelectionChange(newSelection)
            }}
          />
        ))}
      </div>
    </div>
  )
}

export default EmailList
