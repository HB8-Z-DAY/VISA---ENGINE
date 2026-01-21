/**
 * Candidate Detail Page
 *
 * Shows full details of a candidate including:
 * - Progress status
 * - Extracted data
 * - Eligibility results
 * - Download documents (if complete)
 */

import { redirect } from 'next/navigation'
import Link from 'next/link'
import { createClient } from '@/lib/supabase/server'
import { StatusBadge } from '@/components/dashboard/status-badge'
import { CandidateProgress } from '@/components/dashboard/candidate-progress'
import { CandidateData } from '@/components/dashboard/candidate-data'
import { DocumentDownloads } from '@/components/dashboard/document-downloads'

export default async function CandidateDetailPage({
  params,
}: {
  params: Promise<{ id: string }>
}) {
  const { id } = await params
  const supabase = await createClient()

  // Check authentication
  const {
    data: { user },
  } = await supabase.auth.getUser()

  if (!user) {
    redirect('/login?redirect=/dashboard')
  }

  // Fetch candidate with full session data
  const { data: candidate } = await supabase
    .from('candidates')
    .select(
      `
      *,
      session:sessions(*)
    `
    )
    .eq('id', id)
    .eq('employer_id', user.id)
    .is('deleted_at', null)
    .single()

  if (!candidate) {
    redirect('/dashboard')
  }

  // Fetch employer for header
  const { data: employer } = await supabase
    .from('employers')
    .select('company_name')
    .eq('id', user.id)
    .single()

  const initials = candidate.candidate_name
    .split(' ')
    .map((n) => n[0])
    .join('')
    .toUpperCase()
    .slice(0, 2)

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="border-b border-gray-200 bg-white px-6 py-6">
        <Link
          href="/dashboard"
          className="text-xs font-medium text-gray-500 hover:text-gray-900 flex items-center gap-1 mb-6 transition-colors inline-flex"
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
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="h-14 w-14 rounded-full bg-blue-50 border border-blue-100 flex items-center justify-center text-blue-600 font-semibold text-lg">
              {initials}
            </div>
            <div>
              <h1 className="text-2xl font-semibold tracking-tight text-gray-900">
                {candidate.candidate_name}
              </h1>
              <p className="text-sm text-gray-500">
                {candidate.job_title || 'Position nicht angegeben'}
              </p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <StatusBadge
              status={candidate.status}
              displayStatus={candidate.display_status || undefined}
            />
            {/* Show upload button if candidate hasn't completed upload yet */}
            {candidate.session_id && ['created', 'upload', 'uploading'].includes(candidate.status) && (
              <Link
                href={`/upload?session=${candidate.session_id}&candidate=${candidate.id}`}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-sm font-medium shadow-sm transition-colors inline-flex items-center gap-2"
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
                  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                  <polyline points="17 8 12 3 7 8" />
                  <line x1="12" x2="12" y1="3" y2="15" />
                </svg>
                Dokumente hochladen
              </Link>
            )}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="p-6 grid grid-cols-1 md:grid-cols-3 gap-8 max-w-6xl mx-auto">
        {/* Main Column */}
        <div className="md:col-span-2 space-y-8">
          {/* Progress Bar */}
          <CandidateProgress candidate={candidate} />

          {/* Data Summary */}
          {candidate.session && (
            <CandidateData session={candidate.session} />
          )}
        </div>

        {/* Sidebar */}
        <div className="md:col-span-1">
          <DocumentDownloads
            candidate={candidate}
            session={candidate.session}
          />
        </div>
      </div>
    </div>
  )
}
