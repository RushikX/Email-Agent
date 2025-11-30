import { useState, useEffect } from 'react'
import EmailList from '../components/EmailList'
import { emailService } from '../services/emailService'

function HomePage() {
  const [emails, setEmails] = useState([])
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    loadEmails()
  }, [])

  const loadEmails = async () => {
    try {
      setIsLoading(true)
      const emailsData = await emailService.getAllEmails()
      setEmails(emailsData)
    } catch (error) {
      console.error('Error loading emails:', error)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-900">Inbox</h1>
        <p className="text-gray-600 mt-1">
          {emails.length} {emails.length === 1 ? 'email' : 'emails'}
        </p>
      </div>
      <EmailList emails={emails} isLoading={isLoading} />
    </div>
  )
}

export default HomePage

