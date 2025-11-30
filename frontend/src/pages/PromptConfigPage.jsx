import { useEffect, useState } from 'react'
import { promptService } from '../services/promptService'
import Loader from '../components/Loader'
import useStore from '../store/useStore'

function PromptConfigPage() {
  const { setError, setSuccess } = useStore()
  const [formData, setFormData] = useState({
    categorization: '',
    action_item: '',
    auto_reply: '',
  })
  const [currentPromptId, setCurrentPromptId] = useState(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isSaving, setIsSaving] = useState(false)

  useEffect(() => {
    loadPrompts()
  }, [])

  const loadPrompts = async () => {
    try {
      setIsLoading(true)
      const promptsData = await promptService.getPrompts()
      if (promptsData.length > 0) {
        const prompt = promptsData[0]
        setCurrentPromptId(prompt.id)
        setFormData({
          categorization: prompt.categorization || '',
          action_item: prompt.action_item || '',
          auto_reply: prompt.auto_reply || '',
        })
      }
    } catch (error) {
      setError(error.response?.data?.detail || 'Failed to load prompts')
    } finally {
      setIsLoading(false)
    }
  }

  const handleChange = (field, value) => {
    setFormData((prev) => ({
      ...prev,
      [field]: value,
    }))
  }

  const handleSave = async (e) => {
    e.preventDefault()
    try {
      setIsSaving(true)
      if (currentPromptId) {
        await promptService.updatePrompt(currentPromptId, formData)
        setSuccess('Prompts updated successfully')
      } else {
        const newPrompt = await promptService.createPrompt(formData)
        setCurrentPromptId(newPrompt.id)
        setSuccess('Prompts created successfully')
      }
    } catch (error) {
      setError(error.response?.data?.detail || 'Failed to save prompts')
    } finally {
      setIsSaving(false)
    }
  }

  if (isLoading) {
    return (
      <div className="flex justify-center items-center h-64">
        <Loader size="lg" />
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Prompt Brain</h1>
        <p className="text-gray-600 mt-2">
          Configure AI prompts for email processing
        </p>
      </div>

      <form onSubmit={handleSave} className="bg-white rounded-lg shadow-sm border p-6 space-y-6">
        {/* Categorization Prompt */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Categorization Prompt
          </label>
          <textarea
            value={formData.categorization}
            onChange={(e) => handleChange('categorization', e.target.value)}
            rows={10}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-y font-mono text-sm"
            placeholder="Enter categorization prompt template..."
          />
          <p className="mt-1 text-xs text-gray-500">
            Used to categorize emails into work, personal, spam, newsletter, promotion, or other
          </p>
        </div>

        {/* Action Item Prompt */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Action Item Prompt
          </label>
          <textarea
            value={formData.action_item}
            onChange={(e) => handleChange('action_item', e.target.value)}
            rows={10}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-y font-mono text-sm"
            placeholder="Enter action item extraction prompt template..."
          />
          <p className="mt-1 text-xs text-gray-500">
            Used to extract action items and tasks from emails
          </p>
        </div>

        {/* Auto-Reply Prompt */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Auto-Reply Prompt
          </label>
          <textarea
            value={formData.auto_reply}
            onChange={(e) => handleChange('auto_reply', e.target.value)}
            rows={10}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-y font-mono text-sm"
            placeholder="Enter auto-reply generation prompt template..."
          />
          <p className="mt-1 text-xs text-gray-500">
            Used to generate email draft responses
          </p>
        </div>

        {/* Save Button */}
        <div className="flex justify-end pt-4 border-t border-gray-200">
          <button
            type="submit"
            disabled={isSaving}
            className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {isSaving ? 'Saving...' : 'Save Prompts'}
          </button>
        </div>
      </form>
    </div>
  )
}

export default PromptConfigPage

