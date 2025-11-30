import { useState, useEffect } from 'react'

function PromptEditor({ prompt, onSave, onCancel }) {
  const [formData, setFormData] = useState({
    categorization: '',
    action_item: '',
    auto_reply: '',
  })

  useEffect(() => {
    if (prompt) {
      setFormData({
        categorization: prompt.categorization || '',
        action_item: prompt.action_item || '',
        auto_reply: prompt.auto_reply || '',
      })
    }
  }, [prompt])

  const handleChange = (field, value) => {
    setFormData((prev) => ({
      ...prev,
      [field]: value,
    }))
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    onSave(formData)
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Categorization Prompt
        </label>
        <textarea
          value={formData.categorization}
          onChange={(e) => handleChange('categorization', e.target.value)}
          rows={8}
          className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          placeholder="Enter categorization prompt template..."
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Action Item Extraction Prompt
        </label>
        <textarea
          value={formData.action_item}
          onChange={(e) => handleChange('action_item', e.target.value)}
          rows={8}
          className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          placeholder="Enter action item extraction prompt template..."
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Auto-Reply Generation Prompt
        </label>
        <textarea
          value={formData.auto_reply}
          onChange={(e) => handleChange('auto_reply', e.target.value)}
          rows={8}
          className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          placeholder="Enter auto-reply generation prompt template..."
        />
      </div>

      <div className="flex justify-end gap-3">
        {onCancel && (
          <button
            type="button"
            onClick={onCancel}
            className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50"
          >
            Cancel
          </button>
        )}
        <button
          type="submit"
          className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-md hover:bg-blue-700"
        >
          Save Prompts
        </button>
      </div>
    </form>
  )
}

export default PromptEditor

