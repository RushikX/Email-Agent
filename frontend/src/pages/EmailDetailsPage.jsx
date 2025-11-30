import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { emailService } from '../services/emailService'
import { agentService } from '../services/agentService'
import { draftService } from '../services/draftService'
import Loader from '../components/Loader'
import useStore from '../store/useStore'

function EmailDetailsPage() {
  const { id } = useParams()
  const { setError, setLoading } = useStore()
  const [email, setEmail] = useState(null)
  const [analysis, setAnalysis] = useState(null)
  const [draft, setDraft] = useState(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [isGeneratingDraft, setIsGeneratingDraft] = useState(false)

  useEffect(() => {
    loadEmail()
  }, [id])

  const loadEmail = async () => {
    try {
      setIsLoading(true)
      const emailData = await emailService.getEmail(id)
      setEmail(emailData)
    } catch (error) {
      setError(error.response?.data?.detail || 'Failed to load email')
    } finally {
      setIsLoading(false)
    }
  }

  const handleAnalyze = async () => {
    try {
      setIsAnalyzing(true)
      const analysisData = await agentService.analyze(id)
      setAnalysis(analysisData)
    } catch (error) {
      setError(error.response?.data?.detail || 'Failed to analyze email')
    } finally {
      setIsAnalyzing(false)
    }
  }

  const handleGenerateDraft = async () => {
    // Check if email is spam or scam
    if (email && (email.category?.toLowerCase() === 'spam' || email.category?.toLowerCase() === 'scam')) {
      setError('Cannot generate drafts for spam or scam emails. It is not recommended to reply to suspicious emails.')
      return
    }

    try {
      setIsGeneratingDraft(true)
      const draftData = await draftService.generateDraft(id, 'polite')
      setDraft(draftData)
    } catch (error) {
      setError(error.response?.data?.detail || 'Failed to generate draft')
    } finally {
      setIsGeneratingDraft(false)
    }
  }

  const isSpamOrScam = () => {
    return email && (email.category?.toLowerCase() === 'spam' || email.category?.toLowerCase() === 'scam')
  }

  if (isLoading) {
    return (
      <div className="flex justify-center items-center h-64">
        <Loader size="lg" />
      </div>
    )
  }

  if (!email) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500 text-lg">Email not found</p>
        <Link to="/" className="text-blue-600 hover:underline mt-4 inline-block">
          Back to inbox
        </Link>
      </div>
    )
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

  return (
    <div className="max-w-4xl mx-auto">
      <Link to="/" className="text-blue-600 hover:underline mb-4 inline-block">
        ← Back to inbox
      </Link>

      <div className="bg-white rounded-lg shadow-sm border p-6 mb-6">
        <div className="flex items-start justify-between mb-4">
          <h1 className="text-2xl font-bold text-gray-900 flex-1">{email.subject}</h1>
          {email.category && (
            <span className={`px-3 py-1 text-sm font-medium rounded ${getCategoryColor(email.category)} ml-4`}>
              {email.category}
            </span>
          )}
        </div>
        
        <div className="border-b pb-4 mb-4">
          <p className="text-gray-900 font-medium mb-1">{email.sender}</p>
          <p className="text-sm text-gray-600">
            {new Date(email.timestamp).toLocaleString()}
          </p>
        </div>

        <div className="prose max-w-none mb-6">
          <p className="text-gray-700 whitespace-pre-wrap">{email.body}</p>
        </div>

        {email.action_items && email.action_items.length > 0 && (
          <div className="mb-6 p-4 bg-blue-50 rounded-lg">
            <h3 className="font-semibold text-gray-900 mb-2">Action Items</h3>
            <ul className="list-disc list-inside space-y-1">
              {email.action_items.map((item, index) => (
                <li key={index} className="text-gray-700">{item}</li>
              ))}
            </ul>
          </div>
        )}

        <div className="flex gap-3 flex-wrap">
          <Link
            to={`/agent/${id}`}
            className="px-4 py-2 bg-purple-600 text-white rounded-md hover:bg-purple-700"
          >
            Ask Agent
          </Link>
          <button
            onClick={handleAnalyze}
            disabled={isAnalyzing}
            className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50"
          >
            {isAnalyzing ? 'Analyzing...' : 'Analyze with AI'}
          </button>
          <button
            onClick={handleGenerateDraft}
            disabled={isGeneratingDraft || isSpamOrScam()}
            className={`px-4 py-2 rounded-md disabled:opacity-50 ${
              isSpamOrScam()
                ? 'bg-red-600 text-white hover:bg-red-700 cursor-not-allowed'
                : 'bg-green-600 text-white hover:bg-green-700'
            }`}
            title={isSpamOrScam() ? 'Cannot draft replies for spam/scam emails' : ''}
          >
            {isGeneratingDraft ? 'Generating...' : isSpamOrScam() ? 'Cannot Draft (Spam/Scam)' : 'Generate Draft'}
          </button>
          {isSpamOrScam() && (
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
      </div>

      {analysis && (
        <div className="bg-white rounded-lg shadow-sm border p-6 mb-6">
          <h2 className="text-xl font-bold text-gray-900 mb-4">
            AI Analysis
            {analysis.analysis_type && (
              <span className="ml-2 text-sm font-normal text-gray-500">
                ({analysis.analysis_type})
              </span>
            )}
          </h2>
          <div className="prose max-w-none">
            <div className="whitespace-pre-wrap text-sm text-gray-700 bg-gray-50 p-4 rounded-lg border">
              {analysis.analysis?.raw_analysis || 
               (typeof analysis.analysis === 'string' ? analysis.analysis : 
                JSON.stringify(analysis.analysis, null, 2))}
            </div>
          </div>
        </div>
      )}

      {draft && (
        <div className="bg-white rounded-lg shadow-sm border p-6">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Generated Draft</h2>
          <div className="mb-4">
            <h3 className="font-semibold mb-2">Subject:</h3>
            <p className="text-gray-700">{draft.subject}</p>
          </div>
          <div className="mb-4">
            <h3 className="font-semibold mb-2">Body:</h3>
            <p className="text-gray-700 whitespace-pre-wrap">{draft.body}</p>
          </div>
          {draft.followups && draft.followups.length > 0 && (
            <div>
              <h3 className="font-semibold mb-2">Follow-ups:</h3>
              <ul className="list-disc list-inside">
                {draft.followups.map((item, index) => (
                  <li key={index} className="text-gray-700">{item}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default EmailDetailsPage

