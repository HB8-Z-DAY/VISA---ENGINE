/**
 * CandidateTable Component
 *
 * Displays a table of candidates with status, actions, etc.
 */

'use client'

import { useState } from 'react'
import Link from 'next/link'
import { CandidateWithSession } from '@/lib/supabase/types'
import { StatusBadge } from './status-badge'

interface CandidateTableProps {
  candidates: CandidateWithSession[]
}

export function CandidateTable({ candidates }: CandidateTableProps) {
  const [searchQuery, setSearchQuery] = useState('')

  // Filter candidates by search query
  const filteredCandidates = candidates.filter((candidate) =>
    candidate.candidate_name.toLowerCase().includes(searchQuery.toLowerCase())
  )

  return (
    <div className="space-y-4">
      {/* Header with Search and Actions */}
      <div className="flex flex-col sm:flex-row justify-between items-center gap-4">
        <h1 className="text-lg font-semibold text-gray-900">
          Ihre Kandidaten
        </h1>
        <div className="flex items-center gap-2 w-full sm:w-auto">
          {/* Search */}
          <div className="relative flex-1 sm:w-64 group">
            <div className="absolute left-2.5 top-2.5 text-gray-400 group-hover:text-gray-600 transition-colors">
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
                <circle cx="11" cy="11" r="8" />
                <path d="m21 21-4.3-4.3" />
              </svg>
            </div>
            <input
              placeholder="Suchen..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-9 h-9 rounded-md border border-gray-200 bg-white text-sm outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all placeholder:text-gray-400"
            />
          </div>

          {/* New Candidate Button */}
          <Link
            href="/dashboard/new"
            className="h-9 px-4 bg-blue-600 hover:bg-blue-700 text-white rounded-md text-sm font-medium shadow-sm transition-all flex items-center gap-2 whitespace-nowrap"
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
              <path d="M5 12h14" />
              <path d="M12 5v14" />
            </svg>
            Neuer Kandidat
          </Link>
        </div>
      </div>

      {/* Table */}
      <div className="rounded-xl border border-gray-200 bg-white shadow-sm overflow-hidden">
        <table className="w-full text-sm text-left">
          <thead className="bg-gray-50/50 border-b border-gray-100 text-xs text-gray-500 font-medium uppercase tracking-wider">
            <tr>
              <th className="px-6 py-3 font-medium">Name</th>
              <th className="px-6 py-3 font-medium">Status</th>
              <th className="px-6 py-3 font-medium">Erstellt am</th>
              <th className="px-6 py-3 font-medium text-right">Aktion</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-50">
            {filteredCandidates.length === 0 ? (
              <tr>
                <td colSpan={4} className="px-6 py-12 text-center">
                  <p className="text-gray-500">
                    {searchQuery
                      ? 'Keine Kandidaten gefunden'
                      : 'Noch keine Kandidaten'}
                  </p>
                </td>
              </tr>
            ) : (
              filteredCandidates.map((candidate) => (
                <CandidateRow key={candidate.id} candidate={candidate} />
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}

interface CandidateRowProps {
  candidate: CandidateWithSession
}

function CandidateRow({ candidate }: CandidateRowProps) {
  const initials = candidate.candidate_name
    .split(' ')
    .map((n) => n[0])
    .join('')
    .toUpperCase()
    .slice(0, 2)

  const createdDate = new Date(candidate.created_at).toLocaleDateString(
    'de-DE',
    {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
    }
  )

  return (
    <tr className="group hover:bg-gray-50 cursor-pointer transition-colors">
      <td className="px-6 py-3">
        <Link
          href={`/dashboard/candidate/${candidate.id}`}
          className="flex items-center gap-3"
        >
          <div className="h-8 w-8 rounded-full bg-gradient-to-br from-gray-100 to-gray-200 border border-gray-300 flex items-center justify-center text-xs font-medium text-gray-600">
            {initials}
          </div>
          <div className="flex flex-col">
            <span className="font-medium text-gray-900 group-hover:text-blue-600 transition-colors">
              {candidate.candidate_name}
            </span>
            {candidate.job_title && (
              <span className="text-xs text-gray-500">
                {candidate.job_title}
              </span>
            )}
          </div>
        </Link>
      </td>
      <td className="px-6 py-3">
        <StatusBadge
          status={candidate.status}
          displayStatus={candidate.display_status || undefined}
        />
      </td>
      <td className="px-6 py-3 text-gray-500">{createdDate}</td>
      <td className="px-6 py-3 text-right">
        <Link
          href={`/dashboard/candidate/${candidate.id}`}
          className="text-blue-600 font-medium text-xs hover:underline"
        >
          {candidate.status === 'complete' ? 'Öffnen' : 'Fortsetzen'}
        </Link>
      </td>
    </tr>
  )
}
