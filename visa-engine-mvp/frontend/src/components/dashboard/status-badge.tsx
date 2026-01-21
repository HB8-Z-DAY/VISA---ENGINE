/**
 * StatusBadge Component
 *
 * Displays a colored status badge for candidate status
 */

import { CandidateStatus } from '@/lib/supabase/types'

interface StatusBadgeProps {
  status: CandidateStatus
  displayStatus?: string
}

export function StatusBadge({ status, displayStatus }: StatusBadgeProps) {
  const config = getStatusConfig(status)

  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${config.className}`}
    >
      <span className="w-1.5 h-1.5 rounded-full mr-1.5 bg-current opacity-60"></span>
      {displayStatus || config.label}
    </span>
  )
}

function getStatusConfig(status: CandidateStatus) {
  switch (status) {
    case 'created':
    case 'upload':
    case 'uploading':
      return {
        label: 'Upload ausstehend',
        className: 'bg-gray-100 text-gray-600 border-gray-200',
      }

    case 'extracting':
    case 'validating':
      return {
        label: 'In Prüfung',
        className: 'bg-blue-50 text-blue-700 border-blue-200',
      }

    case 'eligible':
    case 'payment_pending':
      return {
        label: 'Bereit zur Zahlung',
        className: 'bg-yellow-50 text-yellow-700 border-yellow-200',
      }

    case 'paid':
      return {
        label: 'Bezahlt',
        className: 'bg-green-50 text-green-700 border-green-200',
      }

    case 'complete':
      return {
        label: 'Fertig',
        className: 'bg-emerald-50 text-emerald-700 border-emerald-200',
      }

    case 'not_eligible':
    case 'failed':
      return {
        label: 'Nicht berechtigt',
        className: 'bg-red-50 text-red-700 border-red-200',
      }

    default:
      return {
        label: 'Unbekannt',
        className: 'bg-gray-100 text-gray-600 border-gray-200',
      }
  }
}
