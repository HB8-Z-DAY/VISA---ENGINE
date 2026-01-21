/**
 * StatsCards Component
 *
 * Displays overview statistics for the employer dashboard
 */

import { EmployerStats } from '@/lib/supabase/types'

interface StatsCardsProps {
  stats: EmployerStats
}

export function StatsCards({ stats }: StatsCardsProps) {
  const cards = [
    {
      label: 'Gesamt',
      value: stats.total_candidates.toString(),
      sub: 'Kandidaten total',
    },
    {
      label: 'Fertig',
      value: stats.complete_candidates.toString(),
      sub: 'Abgeschlossen',
    },
    {
      label: 'In Arbeit',
      value: stats.in_progress_candidates.toString(),
      sub: 'Benötigt Aktion',
    },
  ]

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      {cards.map((card, i) => (
        <div
          key={i}
          className="bg-white p-4 rounded-xl border border-gray-200 shadow-sm hover:shadow-md transition-all cursor-default"
        >
          <p className="text-[11px] font-semibold text-gray-500 uppercase tracking-wider">
            {card.label}
          </p>
          <div className="mt-2 flex items-baseline gap-2">
            <span className="text-2xl font-semibold tracking-tight text-gray-900">
              {card.value}
            </span>
            <span className="text-xs text-gray-500">{card.sub}</span>
          </div>
        </div>
      ))}
    </div>
  )
}
