/**
 * DocumentDownloads Component
 *
 * Shows download buttons for generated PDF documents
 */

'use client'

import { Candidate, Session } from '@/lib/supabase/types'

interface DocumentDownloadsProps {
  candidate: Candidate
  session: Session | null
}

export function DocumentDownloads({
  candidate,
  session,
}: DocumentDownloadsProps) {
  const canDownload =
    candidate.status === 'complete' || session?.payment_status === 'paid'

  const handleDownload = async (docType: string) => {
    if (!session?.session_id) return

    try {
      const apiUrl =
        process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(
        `${apiUrl}/api/download/${session.session_id}?type=${docType}`
      )

      if (!response.ok) {
        throw new Error('Download failed')
      }

      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${docType}_${candidate.candidate_name.replace(/\s+/g, '_')}.pdf`
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
    } catch (error) {
      console.error('Download error:', error)
      alert('Download fehlgeschlagen. Bitte versuchen Sie es erneut.')
    }
  }

  const handleDownloadAll = async () => {
    if (!session?.session_id) return

    try {
      const apiUrl =
        process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(
        `${apiUrl}/api/download/${session.session_id}?type=all`
      )

      if (!response.ok) {
        throw new Error('Download failed')
      }

      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `blue_card_${candidate.candidate_name.replace(/\s+/g, '_')}.zip`
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
    } catch (error) {
      console.error('Download error:', error)
      alert('Download fehlgeschlagen. Bitte versuchen Sie es erneut.')
    }
  }

  const documents = [
    { name: 'Blue Card Antrag', type: 'blue_card' },
    { name: 'Erklärung Arbeitsverhältnis', type: 'declaration' },
    { name: 'Vollmacht §81a', type: 'power_of_attorney' },
  ]

  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-5 sticky top-24">
      <h3 className="font-semibold text-gray-900 mb-1">Dokumente</h3>
      <p className="text-xs text-gray-500 mb-5">
        {canDownload ? 'Bereit zum Download' : 'Noch nicht verfügbar'}
      </p>

      {canDownload ? (
        <>
          <div className="space-y-3">
            {documents.map((doc, i) => (
              <button
                key={i}
                onClick={() => handleDownload(doc.type)}
                className="group flex items-center justify-between p-2.5 rounded-lg hover:bg-gray-50 border border-transparent hover:border-gray-200 transition-all cursor-pointer w-full"
              >
                <div className="flex items-center gap-3">
                  <div className="bg-blue-50 p-2 rounded-md text-blue-600">
                    <svg
                      xmlns="http://www.w3.org/2000/svg"
                      width="16"
                      height="16"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="2"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    >
                      <path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z" />
                      <polyline points="14 2 14 8 20 8" />
                    </svg>
                  </div>
                  <span className="text-xs font-medium text-gray-700 group-hover:text-gray-900">
                    {doc.name}
                  </span>
                </div>
                <div className="text-gray-300 group-hover:text-blue-600 transition-colors">
                  <svg
                    xmlns="http://www.w3.org/2000/svg"
                    width="16"
                    height="16"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  >
                    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                    <polyline points="7 10 12 15 17 10" />
                    <line x1="12" x2="12" y1="15" y2="3" />
                  </svg>
                </div>
              </button>
            ))}
          </div>
          <div className="h-px bg-gray-100 my-4"></div>
          <button
            onClick={handleDownloadAll}
            className="w-full h-9 bg-gray-900 text-white hover:bg-gray-800 rounded-md text-sm font-medium transition-colors shadow-sm"
          >
            Alle herunterladen (ZIP)
          </button>
        </>
      ) : (
        <div className="p-4 bg-gray-50 rounded-lg">
          <p className="text-sm text-gray-600">
            Dokumente sind verfügbar, sobald die Zahlung abgeschlossen ist.
          </p>
        </div>
      )}
    </div>
  )
}
