/**
 * DashboardHeader Component
 *
 * Top navigation bar for the dashboard
 */

'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { signOut } from '@/lib/supabase/auth-client'
import { Employer } from '@/lib/supabase/types'

interface DashboardHeaderProps {
  employer: Employer
}

export function DashboardHeader({ employer }: DashboardHeaderProps) {
  const router = useRouter()
  const [menuOpen, setMenuOpen] = useState(false)

  const handleLogout = async () => {
    try {
      await signOut()
      router.push('/login')
      router.refresh()
    } catch (error) {
      console.error('Logout error:', error)
    }
  }

  const initials = employer.company_name
    .split(' ')
    .map((word) => word[0])
    .join('')
    .toUpperCase()
    .slice(0, 2)

  return (
    <header className="sticky top-0 z-50 bg-white/85 backdrop-blur-sm border-b border-gray-200 px-6 h-14 flex items-center justify-between">
      {/* Logo and Company Name */}
      <div className="flex items-center gap-3 font-medium text-sm">
        <div className="w-5 h-5 bg-blue-600 rounded flex items-center justify-center">
          <div className="w-2.5 h-2.5 border-2 border-white rounded-full"></div>
        </div>
        <span className="text-gray-900">Visa-Engine</span>
        <span className="text-gray-300 text-lg font-light">/</span>
        <span className="text-gray-500">{employer.company_name}</span>
      </div>

      {/* User Menu */}
      <div className="relative">
        <button
          onClick={() => setMenuOpen(!menuOpen)}
          className="h-8 w-8 rounded-full bg-gradient-to-br from-gray-100 to-gray-200 border border-gray-300 flex items-center justify-center text-xs font-medium text-gray-600 hover:border-gray-400 transition-colors"
        >
          {initials}
        </button>

        {/* Dropdown Menu */}
        {menuOpen && (
          <>
            <div
              className="fixed inset-0 z-10"
              onClick={() => setMenuOpen(false)}
            />
            <div className="absolute right-0 mt-2 w-56 bg-white rounded-lg border border-gray-200 shadow-lg z-20">
              <div className="p-3 border-b border-gray-100">
                <p className="text-sm font-medium text-gray-900">
                  {employer.company_name}
                </p>
                <p className="text-xs text-gray-500">{employer.email}</p>
              </div>
              <div className="p-1">
                <button
                  onClick={() => {
                    setMenuOpen(false)
                    router.push('/dashboard/settings')
                  }}
                  className="w-full text-left px-3 py-2 text-sm text-gray-700 hover:bg-gray-50 rounded-md transition-colors"
                >
                  Einstellungen
                </button>
                <button
                  onClick={handleLogout}
                  className="w-full text-left px-3 py-2 text-sm text-red-600 hover:bg-red-50 rounded-md transition-colors"
                >
                  Abmelden
                </button>
              </div>
            </div>
          </>
        )}
      </div>
    </header>
  )
}
