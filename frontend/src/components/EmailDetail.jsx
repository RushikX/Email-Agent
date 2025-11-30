import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { emailService } from '../services/emailService'

function EmailDetail() {
  const { id } = useParams()
  const [email, setEmail] = useState(null)
  const [analysis, setAnalysis] = useState(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isAnalyzing, setIsAnalyzing] = useState(false)

  useEffect(() => {
    loadEmail()
  }, [id])

  const loadEmail = async () => {
    try {
      setIsLoading(true)
      const emailData = await emailService.getEmail(id)
      setEmail(emailData)
    } catch (error) {
      console.error('Error loading email:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleAnalyze = async () => {
    try {
      setIsAnalyzing(true)
      const analysisData = await emailService.analyzeEmail(id)
      setAnalysis(analysisData)
    } catch (error) {
      console.error('Error analyzing email:', error)
      alert('Failed to analyze email. Please try again.')
    } finally {
      setIsAnalyzing(false)
    }
  }

  if (isLoading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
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

  return (
    <div className="max-w-4xl mx-auto">
      <Link
        to="/"
        className="text-blue-600 hover:underline mb-4 inline-block"
      >
        ← Back to inbox
      </Link>

      <div className="bg-white rounded-lg shadow-sm border p-6 mb-6">
        <div className="border-b pb-4 mb-4">
          <h1 className="text-2xl font-bold text-gray-900 mb-2">
            {email.subject}
          </h1>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-900 font-medium">
                {email.from_name} &lt;{email.from_email}&gt;
              </p>
              <p className="text-sm text-gray-600">
                To: {email.to.join(', ')}
              </p>
            </div>
            <div className="text-right">
              <p className="text-sm text-gray-600">
                {new Date(email.timestamp).toLocaleString()}
              </p>
              {email.priority && (
                <span
                  className={`mt-1 inline-block px-2 py-1 text-xs rounded ${
                    email.priority === 'urgent'
                      ? 'bg-red-100 text-red-800'
                      : email.priority === 'high'
                      ? 'bg-orange-100 text-orange-800'
                      : email.priority === 'medium'
                      ? 'bg-yellow-100 text-yellow-800'
                      : 'bg-gray-100 text-gray-800'
                  }`}
                >
                  {email.priority}
                </span>
              )}
            </div>
          </div>
        </div>

        <div className="prose max-w-none">
          <p className="text-gray-700 whitespace-pre-wrap">{email.body}</p>
        </div>

        <div className="mt-6 pt-6 border-t">
          <button
            onClick={handleAnalyze}
            disabled={isAnalyzing}
            className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isAnalyzing ? 'Analyzing...' : 'Analyze with AI'}
          </button>
        </div>
      </div>

      {analysis && (
        <div className="bg-white rounded-lg shadow-sm border p-6">
          <h2 className="text-xl font-bold text-gray-900 mb-4">AI Analysis</h2>
          
          <div className="space-y-4">
            <div>
              <h3 className="font-semibold text-gray-900 mb-1">Summary</h3>
              <p className="text-gray-700">{analysis.summary}</p>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <h3 className="font-semibold text-gray-900 mb-1">Priority</h3>
                <span
                  className={`inline-block px-3 py-1 text-sm rounded ${
                    analysis.priority === 'urgent'
                      ? 'bg-red-100 text-red-800'
                      : analysis.priority === 'high'
                      ? 'bg-orange-100 text-orange-800'
                      : analysis.priority === 'medium'
                      ? 'bg-yellow-100 text-yellow-800'
                      : 'bg-gray-100 text-gray-800'
                  }`}
                >
                  {analysis.priority}
                </span>
              </div>
              <div>
                <h3 className="font-semibold text-gray-900 mb-1">Category</h3>
                <span className="inline-block px-3 py-1 text-sm rounded bg-blue-100 text-blue-800">
                  {analysis.category}
                </span>
              </div>
            </div>

            <div>
              <h3 className="font-semibold text-gray-900 mb-1">Sentiment</h3>
              <span
                className={`inline-block px-3 py-1 text-sm rounded ${
                  analysis.sentiment === 'positive'
                    ? 'bg-green-100 text-green-800'
                    : analysis.sentiment === 'negative'
                    ? 'bg-red-100 text-red-800'
                    : 'bg-gray-100 text-gray-800'
                }`}
              >
                {analysis.sentiment}
              </span>
            </div>

            {analysis.action_items && analysis.action_items.length > 0 && (
              <div>
                <h3 className="font-semibold text-gray-900 mb-2">Action Items</h3>
                <ul className="list-disc list-inside space-y-1">
                  {analysis.action_items.map((item, index) => (
                    <li key={index} className="text-gray-700">{item}</li>
                  ))}
                </ul>
              </div>
            )}

            {analysis.suggested_response && (
              <div>
                <h3 className="font-semibold text-gray-900 mb-2">Suggested Response</h3>
                <div className="bg-gray-50 rounded-md p-4">
                  <p className="text-gray-700 whitespace-pre-wrap">
                    {analysis.suggested_response}
                  </p>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

export default EmailDetail

