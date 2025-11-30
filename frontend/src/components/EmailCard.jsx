import { Link } from 'react-router-dom'
import { useState, useEffect } from 'react'
import { emailService } from '../services/emailService'

function EmailCard({ email, selectMode = false, isSelected = false, onToggleSelect }) {
  const [priorityScore, setPriorityScore] = useState(null)
  const [loadingScore, setLoadingScore] = useState(false)

  useEffect(() => {
    // Load priority score on mount
    loadPriorityScore()
  }, [email.id])

  const loadPriorityScore = async () => {
    try {
      setLoadingScore(true)
      const score = await emailService.getPriorityScore(email.id)
      setPriorityScore(score)
    } catch (error) {
      // Silently fail - priority score is optional
    } finally {
      setLoadingScore(false)
    }
  }

  const getPriorityColor = (level) => {
    const colors = {
      urgent: 'bg-red-100 text-red-800',
      high: 'bg-orange-100 text-orange-800',
      medium: 'bg-yellow-100 text-yellow-800',
      low: 'bg-green-100 text-green-800'
    }
    return colors[level] || colors.medium
  }
  const formatDate = (dateString) => {
    const date = new Date(dateString)
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: date.getFullYear() !== new Date().getFullYear() ? 'numeric' : undefined,
    })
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

  const cardContent = (
    <div className={`flex gap-3 ${selectMode ? 'cursor-pointer' : ''}`}>
      {selectMode && (
        <div className="flex items-start pt-1">
          <input
            type="checkbox"
            checked={isSelected}
            onChange={() => onToggleSelect(email.id)}
            onClick={(e) => e.stopPropagation()}
            className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
          />
        </div>
      )}
      <div className="flex-1">
      <div className="flex justify-between items-start mb-2">
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-1 flex-wrap">
            <h3 className="font-semibold text-gray-900 truncate">{email.subject}</h3>
            {email.category && (
              <span className={`px-2 py-1 text-xs font-medium rounded ${getCategoryColor(email.category)}`}>
                {email.category}
              </span>
            )}
              {priorityScore && (
                <span className={`px-2 py-1 text-xs font-medium rounded ${getPriorityColor(priorityScore.priority_level)}`}>
                  {priorityScore.priority_level} ({Math.round(priorityScore.priority_score)})
                </span>
              )}
          </div>
          <p className="text-sm text-gray-600 mb-2">{email.sender}</p>
        </div>
        <span className="text-xs text-gray-500 ml-2 whitespace-nowrap">{formatDate(email.timestamp)}</span>
      </div>
      
      <p className="text-sm text-gray-700 line-clamp-2 mb-3">
        {email.body?.substring(0, 150)}...
      </p>

      {email.action_items && email.action_items.length > 0 && (
        <div className="flex items-center gap-1 text-xs text-gray-600">
          <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"
            />
          </svg>
          <span>{email.action_items.length} action item(s)</span>
        </div>
      )}
      </div>
    </div>
  )

  if (selectMode) {
    return (
      <div
        onClick={() => onToggleSelect(email.id)}
        className={`block bg-white rounded-lg border-2 p-4 transition-all ${
          isSelected ? 'border-blue-500 bg-blue-50' : 'border-gray-200 hover:shadow-md'
        }`}
      >
        {cardContent}
      </div>
    )
  }

  return (
    <Link
      to={`/email/${email.id}`}
      className="block bg-white rounded-lg border border-gray-200 p-4 hover:shadow-md transition-shadow"
    >
      {cardContent}
    </Link>
  )
}

export default EmailCard

