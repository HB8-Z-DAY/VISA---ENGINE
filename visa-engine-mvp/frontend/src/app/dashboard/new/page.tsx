/**
 * New Candidate Page
 *
 * Form to create a new candidate and start the visa application process
 */

'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'

export default function NewCandidatePage() {
  const router = useRouter()

  const [formData, setFormData] = useState({
    candidate_name: '',
    candidate_email: '',
    job_title: '',
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    })
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      const response = await fetch('/api/candidates', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData),
      })

      if (!response.ok) {
        const data = await response.json()
        throw new Error(data.error || 'Failed to create candidate')
      }

      const data = await response.json()

      // Redirect to upload page with session_id and candidate_id
      router.push(
        `/upload?session=${data.session_id}&candidate=${data.candidate.id}`
      )
    } catch (err: any) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Simple Header */}
      <header className="bg-white border-b border-gray-200 px-6 h-14 flex items-center">
        <div className="flex items-center gap-3 font-medium text-sm">
          <div className="w-5 h-5 bg-blue-600 rounded flex items-center justify-center">
            <div className="w-2.5 h-2.5 border-2 border-white rounded-full"></div>
          </div>
          <span className="text-gray-900">Visa-Engine</span>
        </div>
      </header>

      {/* Main Content */}
      <main className="p-6 max-w-2xl mx-auto">
        {/* Back Link */}
        <Link
          href="/dashboard"
          className="inline-flex items-center gap-2 text-sm text-gray-600 hover:text-gray-900 mb-6 transition-colors"
        >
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
            <path d="m12 19-7-7 7-7" />
            <path d="M19 12H5" />
          </svg>
          Zurück zur Übersicht
        </Link>

        {/* Form Card */}
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-8">
          <div className="mb-6">
            <h1 className="text-2xl font-semibold text-gray-900 mb-2">
              Neuen Kandidaten hinzufügen
            </h1>
            <p className="text-sm text-gray-500">
              Geben Sie die Informationen des Kandidaten ein, um den Blue Card
              Antragsprozess zu starten.
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-5">
            {/* Error Message */}
            {error && (
              <div className="p-3 rounded-lg bg-red-50 border border-red-200">
                <p className="text-sm text-red-700">{error}</p>
              </div>
            )}

            {/* Candidate Name */}
            <div>
              <label
                htmlFor="candidate_name"
                className="block text-sm font-medium text-gray-700 mb-1.5"
              >
                Name des Kandidaten <span className="text-red-500">*</span>
              </label>
              <input
                id="candidate_name"
                name="candidate_name"
                type="text"
                value={formData.candidate_name}
                onChange={handleChange}
                required
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
                placeholder="z.B. Kumar Patel"
                disabled={loading}
              />
            </div>

            {/* Candidate Email */}
            <div>
              <label
                htmlFor="candidate_email"
                className="block text-sm font-medium text-gray-700 mb-1.5"
              >
                E-Mail-Adresse
              </label>
              <input
                id="candidate_email"
                name="candidate_email"
                type="email"
                value={formData.candidate_email}
                onChange={handleChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
                placeholder="kandidat@email.de"
                disabled={loading}
              />
            </div>

            {/* Job Title */}
            <div>
              <label
                htmlFor="job_title"
                className="block text-sm font-medium text-gray-700 mb-1.5"
              >
                Position
              </label>
              <input
                id="job_title"
                name="job_title"
                type="text"
                value={formData.job_title}
                onChange={handleChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
                placeholder="z.B. Software Engineer"
                disabled={loading}
              />
            </div>

            {/* Info Box */}
            <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
              <h4 className="text-sm font-medium text-blue-900 mb-1">
                Nächster Schritt
              </h4>
              <p className="text-sm text-blue-700">
                Nach dem Erstellen werden Sie zur Dokumenten-Upload-Seite
                weitergeleitet, wo der Kandidat Pass, Diplom und Arbeitsvertrag
                hochladen kann.
              </p>
            </div>

            {/* Actions */}
            <div className="flex gap-3 pt-2">
              <Link
                href="/dashboard"
                className="flex-1 px-4 py-2.5 border border-gray-300 text-gray-700 rounded-lg text-sm font-medium hover:bg-gray-50 transition-colors text-center"
              >
                Abbrechen
              </Link>
              <button
                type="submit"
                disabled={loading}
                className="flex-1 bg-blue-600 hover:bg-blue-700 text-white font-medium py-2.5 px-4 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed shadow-sm"
              >
                {loading ? 'Wird erstellt...' : 'Kandidat erstellen'}
              </button>
            </div>
          </form>
        </div>
      </main>
    </div>
  )
}
