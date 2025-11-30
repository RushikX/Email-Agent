import { useState } from 'react'
import Sidebar from './Sidebar'
import ErrorToast from './ErrorToast'
import SuccessToast from './SuccessToast'
import useStore from '../store/useStore'

function Layout({ children }) {
  const { sidebarOpen, setSidebarOpen } = useStore()

  return (
    <div className="min-h-screen bg-gray-50">
      <Sidebar />
      <div className={`lg:pl-64 transition-all duration-300`}>
        {/* Mobile header */}
        <div className="lg:hidden bg-white border-b border-gray-200 p-4 flex items-center">
          <button
            onClick={() => setSidebarOpen(true)}
            className="text-gray-500 hover:text-gray-700"
          >
            <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M4 6h16M4 12h16M4 18h16"
              />
            </svg>
          </button>
          <h1 className="ml-4 text-lg font-semibold text-gray-900">Email Agent</h1>
        </div>

        {/* Main content */}
        <main className="p-4 lg:p-8">
          {children}
        </main>
      </div>
      <ErrorToast />
      <SuccessToast />
    </div>
  )
}

export default Layout
