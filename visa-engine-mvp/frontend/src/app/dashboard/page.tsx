/**
 * Dashboard Page (Main HR Dashboard)
 *
 * Shows:
 * - Stats overview
 * - List of all candidates
 * - Search and filter
 */

import { redirect } from 'next/navigation'
import { createClient } from '@/lib/supabase/server'
import { StatsCards } from '@/components/dashboard/stats-cards'
import { CandidateTable } from '@/components/dashboard/candidate-table'
import { EmptyState } from '@/components/dashboard/empty-state'
import { DashboardHeader } from '@/components/dashboard/dashboard-header'

export default async function DashboardPage() {
  const supabase = await createClient()

  // Check authentication
  const {
    data: { user },
  } = await supabase.auth.getUser()

  if (!user) {
    redirect('/login?redirect=/dashboard')
  }

  // Fetch employer profile
  const { data: employer } = await supabase
    .from('employers')
    .select('*')
    .eq('id', user.id)
    .is('deleted_at', null)
    .single()

  if (!employer) {
    redirect('/login?redirect=/dashboard')
  }

  // Fetch candidates with sessions
  const { data: candidates } = await supabase
    .from('candidates')
    .select(
      `
      *,
      session:sessions(
        session_id,
        status,
        extracted_data,
        selected_university,
        eligibility_result,
        eligibility_passed,
        payment_status,
        paid_at,
        created_at,
        updated_at
      )
    `
    )
    .eq('employer_id', user.id)
    .is('deleted_at', null)
    .order('created_at', { ascending: false })

  // Get stats
  const { data: statsData } = await supabase.rpc('get_employer_stats', {
    employer_uuid: user.id,
  })

  const stats = statsData?.[0] || {
    total_candidates: 0,
    complete_candidates: 0,
    in_progress_candidates: 0,
    not_eligible_candidates: 0,
    total_paid: 0,
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <DashboardHeader employer={employer} />

      {/* Main Content */}
      <main className="p-6 max-w-6xl mx-auto space-y-8">
        {/* Stats Cards */}
        <StatsCards stats={stats} />

        {/* Candidates List or Empty State */}
        {candidates && candidates.length > 0 ? (
          <CandidateTable candidates={candidates} />
        ) : (
          <EmptyState />
        )}
      </main>
    </div>
  )
}
