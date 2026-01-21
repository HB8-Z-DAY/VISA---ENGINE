/**
 * EmptyState Component
 *
 * Shown when there are no candidates yet
 */

import Link from 'next/link'

export function EmptyState() {
  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-12 text-center">
      <div className="max-w-sm mx-auto">
        <div className="text-5xl mb-4">📋</div>
        <h3 className="text-lg font-semibold text-gray-900 mb-2">
          Noch keine Kandidaten
        </h3>
        <p className="text-sm text-gray-500 mb-6">
          Fügen Sie Ihren ersten Kandidaten hinzu, um den Blue Card
          Antragsprozess zu starten.
        </p>
        <Link
          href="/dashboard/new"
          className="inline-flex items-center gap-2 px-4 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-sm font-medium shadow-sm transition-colors"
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
          Ersten Kandidaten hinzufügen
        </Link>
      </div>
    </div>
  )
}
