import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { draftService } from '../services/draftService'
import { emailService } from '../services/emailService'
import Loader from '../components/Loader'
import useStore from '../store/useStore'

function DraftsPage() {
  const { setError, setSuccess } = useStore()
  const [drafts, setDrafts] = useState([])
  const [emails, setEmails] = useState([])
  const [selectedDraft, setSelectedDraft] = useState(null)
  const [generatedDraft, setGeneratedDraft] = useState(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isGenerating, setIsGenerating] = useState(false)
  const [isSaving, setIsSaving] = useState(false)
  
  // Form state for generating new draft
  const [formData, setFormData] = useState({
    emailId: '',
    tone: 'polite',
  })
  
  // Editable draft state
  const [editableDraft, setEditableDraft] = useState({
    subject: '',
    body: '',
  })

  useEffect(() => {
    loadDrafts()
    loadEmails()
  }, [])

  const loadDrafts = async () => {
    try {
      setIsLoading(true)
      const draftsData = await draftService.getDrafts()
      setDrafts(draftsData)
    } catch (error) {
      setError(error.response?.data?.detail || 'Failed to load drafts')
    } finally {
      setIsLoading(false)
    }
  }

  const loadEmails = async () => {
    try {
      const emailsData = await emailService.getAllEmails()
      setEmails(emailsData)
    } catch (error) {
      // Silently fail - emails might not be loaded yet
      console.error('Failed to load emails:', error)
    }
  }

  const isSpamOrScam = (email) => {
    if (!email) return false
    const category = email.category?.toLowerCase()
    return category === 'spam' || category === 'scam'
  }

  const getSelectedEmail = () => {
    return emails.find(e => e.id === formData.emailId)
  }

  const handleGenerate = async (e) => {
    e.preventDefault()
    if (!formData.emailId) {
      setError('Please select an email')
      return
    }

    const selectedEmail = getSelectedEmail()
    if (isSpamOrScam(selectedEmail)) {
      setError('Cannot generate drafts for spam or scam emails. It is not recommended to reply to suspicious emails.')
      return
    }

    try {
      setIsGenerating(true)
      const draft = await draftService.generateDraft(formData.emailId, formData.tone)
      setGeneratedDraft(draft)
      setEditableDraft({
        subject: draft.subject,
        body: draft.body,
      })
      setSelectedDraft(null) // Clear selected draft when generating new one
    } catch (error) {
      setError(error.response?.data?.detail || 'Failed to generate draft')
    } finally {
      setIsGenerating(false)
    }
  }

  const handleSaveDraft = async () => {
    if (!formData.emailId) {
      setError('Please select an email first')
      return
    }

    if (!editableDraft.subject.trim() || !editableDraft.body.trim()) {
      setError('Subject and body are required')
      return
    }

    try {
      setIsSaving(true)
      await draftService.saveDraft({
        email_id: formData.emailId,
        subject: editableDraft.subject,
        body: editableDraft.body,
        metadata: generatedDraft?.metadata || {},
      })
      setSuccess('Draft saved successfully')
      setGeneratedDraft(null)
      setEditableDraft({ subject: '', body: '' })
      setFormData({ emailId: '', tone: 'polite' })
      await loadDrafts()
    } catch (error) {
      setError(error.response?.data?.detail || 'Failed to save draft')
    } finally {
      setIsSaving(false)
    }
  }

  const handleSelectDraft = (draft) => {
    setSelectedDraft(draft)
    setGeneratedDraft(null)
    setEditableDraft({
      subject: draft.subject,
      body: draft.body,
    })
    // Try to find the email ID from metadata or drafts
    if (draft.email_id) {
      setFormData((prev) => ({ ...prev, emailId: draft.email_id }))
    }
  }

  const handleUpdateDraft = async () => {
    if (!selectedDraft) {
      setError('No draft selected')
      return
    }

    try {
      setIsSaving(true)
      await draftService.updateDraft(selectedDraft.id, {
        subject: editableDraft.subject,
        body: editableDraft.body,
      })
      setSuccess('Draft updated successfully')
      await loadDrafts()
      // Refresh selected draft
      const updated = await draftService.getDraft(selectedDraft.id)
      setSelectedDraft(updated)
    } catch (error) {
      setError(error.response?.data?.detail || 'Failed to update draft')
    } finally {
      setIsSaving(false)
    }
  }

  const handleDelete = async (id) => {
    if (!confirm('Are you sure you want to delete this draft?')) return
    
    try {
      await draftService.deleteDraft(id)
      setSuccess('Draft deleted successfully')
      await loadDrafts()
      if (selectedDraft?.id === id) {
        setSelectedDraft(null)
        setEditableDraft({ subject: '', body: '' })
      }
    } catch (error) {
      setError(error.response?.data?.detail || 'Failed to delete draft')
    }
  }

  const handleClear = () => {
    setGeneratedDraft(null)
    setSelectedDraft(null)
    setEditableDraft({ subject: '', body: '' })
    setFormData({ emailId: '', tone: 'polite' })
  }

  if (isLoading) {
    return (
      <div className="flex justify-center items-center h-64">
        <Loader size="lg" />
      </div>
    )
  }

  return (
    <div className="max-w-7xl mx-auto">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-900">Drafts</h1>
        <p className="text-gray-600 mt-1">
          Generate and manage your email drafts
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column - Generate Form & Drafts List */}
        <div className="lg:col-span-1 space-y-6">
          {/* Generate Draft Form */}
          <div className="bg-white rounded-lg shadow-sm border p-4">
            <h2 className="font-semibold text-gray-900 mb-4">Generate New Draft</h2>
            <form onSubmit={handleGenerate} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Select Email
                </label>
                <select
                  value={formData.emailId}
                  onChange={(e) => setFormData({ ...formData, emailId: e.target.value })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                  required
                >
                  <option value="">Choose an email...</option>
                  {emails.map((email) => (
                    <option key={email.id} value={email.id}>
                      {email.subject} {isSpamOrScam(email) ? '(Spam/Scam - No Draft)' : ''}
                    </option>
                  ))}
                </select>
                {formData.emailId && isSpamOrScam(getSelectedEmail()) && (
                  <div className="mt-2 p-3 bg-red-50 border border-red-200 rounded-md">
                    <div className="flex items-start gap-2">
                      <svg className="h-5 w-5 text-red-600 flex-shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                      </svg>
                      <div>
                        <p className="text-sm font-medium text-red-800">Spam/Scam Email Detected</p>
                        <p className="text-xs text-red-700 mt-1">
                          Drafting a reply to spam or scam emails is not recommended. These emails are often phishing attempts or malicious.
                        </p>
                      </div>
                    </div>
                  </div>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Tone
                </label>
                <select
                  value={formData.tone}
                  onChange={(e) => setFormData({ ...formData, tone: e.target.value })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                >
                  <option value="polite">Polite</option>
                  <option value="professional">Professional</option>
                  <option value="casual">Casual</option>
                  <option value="friendly">Friendly</option>
                </select>
              </div>

              <button
                type="submit"
                disabled={isGenerating || !formData.emailId || isSpamOrScam(getSelectedEmail())}
                className="w-full px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isGenerating ? 'Generating...' : isSpamOrScam(getSelectedEmail()) ? 'Cannot Draft Spam/Scam' : 'Generate Draft'}
              </button>
            </form>
          </div>

          {/* Saved Drafts List */}
          <div className="bg-white rounded-lg shadow-sm border p-4">
            <h2 className="font-semibold text-gray-900 mb-4">Saved Drafts</h2>
            {drafts.length === 0 ? (
              <p className="text-gray-500 text-sm">No saved drafts yet</p>
            ) : (
              <div className="space-y-2 max-h-96 overflow-y-auto">
                {drafts.map((draft) => (
                  <div
                    key={draft.id}
                    className={`p-3 rounded-lg cursor-pointer border ${
                      selectedDraft?.id === draft.id
                        ? 'border-blue-500 bg-blue-50'
                        : 'border-gray-200 hover:border-gray-300'
                    }`}
                    onClick={() => handleSelectDraft(draft)}
                  >
                    <h3 className="font-medium text-sm text-gray-900 truncate">
                      {draft.subject}
                    </h3>
                    <p className="text-xs text-gray-500 mt-1">
                      {new Date(draft.created_at).toLocaleDateString()}
                    </p>
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        handleDelete(draft.id)
                      }}
                      className="mt-2 text-xs text-red-600 hover:text-red-800"
                    >
                      Delete
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Right Column - Draft Editor */}
        <div className="lg:col-span-2">
          <div className="bg-white rounded-lg shadow-sm border p-6">
            {(generatedDraft || selectedDraft) ? (
              <div className="space-y-6">
                <div className="flex justify-between items-center">
                  <h2 className="text-xl font-bold text-gray-900">
                    {selectedDraft ? 'Edit Draft' : 'Generated Draft'}
                  </h2>
                  <button
                    onClick={handleClear}
                    className="text-sm text-gray-600 hover:text-gray-800"
                  >
                    Clear
                  </button>
                </div>

                {/* Subject Field */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Subject
                  </label>
                  <input
                    type="text"
                    value={editableDraft.subject}
                    onChange={(e) => setEditableDraft({ ...editableDraft, subject: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                    placeholder="Email subject..."
                  />
                </div>

                {/* Body Field */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Body
                  </label>
                  <textarea
                    value={editableDraft.body}
                    onChange={(e) => setEditableDraft({ ...editableDraft, body: e.target.value })}
                    rows={12}
                    className="w-full px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-blue-500 focus:border-blue-500 resize-y"
                    placeholder="Email body..."
                  />
                </div>

                {/* Follow-ups (if generated) */}
                {generatedDraft?.followups && generatedDraft.followups.length > 0 && (
                  <div className="p-4 bg-blue-50 rounded-lg">
                    <h3 className="text-sm font-semibold text-gray-900 mb-2">Follow-ups</h3>
                    <ul className="list-disc list-inside space-y-1">
                      {generatedDraft.followups.map((item, index) => (
                        <li key={index} className="text-sm text-gray-700">{item}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Save Button */}
                <div className="flex justify-end gap-3 pt-4 border-t border-gray-200">
                  <button
                    onClick={handleClear}
                    className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50"
                  >
                    Cancel
                  </button>
                  <button
                    onClick={selectedDraft ? handleUpdateDraft : handleSaveDraft}
                    disabled={isSaving || !editableDraft.subject.trim() || !editableDraft.body.trim()}
                    className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {isSaving ? 'Saving...' : selectedDraft ? 'Update Draft' : 'Save Draft'}
                  </button>
                </div>
              </div>
            ) : (
              <div className="text-center py-12">
                <p className="text-gray-500">Generate a new draft or select an existing one to edit</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default DraftsPage

