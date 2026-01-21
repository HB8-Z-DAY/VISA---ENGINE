/**
 * GET /api/candidates
 * Get all candidates for the authenticated employer
 *
 * Query params:
 * - status: filter by status (optional)
 * - search: search by name (optional)
 *
 * POST /api/candidates
 * Create a new candidate
 *
 * Request body:
 * {
 *   candidate_name: string
 *   candidate_email?: string
 *   job_title?: string
 * }
 */

import { createClient } from '@/lib/supabase/server'
import { createAdminClient } from '@/lib/supabase/admin'
import { NextResponse } from 'next/server'

export async function GET(request: Request) {
  try {
    const supabase = await createClient()

    // Get current user
    const {
      data: { user },
    } = await supabase.auth.getUser()

    if (!user) {
      return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })
    }

    // Parse query params
    const { searchParams } = new URL(request.url)
    const statusFilter = searchParams.get('status')
    const searchQuery = searchParams.get('search')

    // Build query
    let query = supabase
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

    // Apply filters
    if (statusFilter) {
      query = query.eq('status', statusFilter)
    }

    if (searchQuery) {
      query = query.ilike('candidate_name', `%${searchQuery}%`)
    }

    const { data: candidates, error } = await query

    if (error) {
      console.error('Error fetching candidates:', error)
      return NextResponse.json(
        { error: 'Failed to fetch candidates' },
        { status: 500 }
      )
    }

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

    return NextResponse.json({
      candidates,
      stats,
    })
  } catch (error) {
    console.error('Get candidates error:', error)
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    )
  }
}

export async function POST(request: Request) {
  try {
    const supabase = await createClient()
    const adminSupabase = createAdminClient()

    // Get current user
    const {
      data: { user },
    } = await supabase.auth.getUser()

    if (!user) {
      return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })
    }

    const body = await request.json()
    const { candidate_name, candidate_email, job_title } = body

    if (!candidate_name) {
      return NextResponse.json(
        { error: 'Candidate name is required' },
        { status: 400 }
      )
    }

    // 1. Create a new session first (using admin client to bypass RLS)
    const { data: session, error: sessionError } = await adminSupabase
      .from('sessions')
      .insert({
        status: 'created',
      })
      .select('session_id')
      .single()

    if (sessionError) {
      console.error('Error creating session:', sessionError)
      return NextResponse.json(
        { error: 'Failed to create session' },
        { status: 500 }
      )
    }

    // 2. Create candidate linked to session (using admin client)
    const { data: candidate, error: candidateError } = await adminSupabase
      .from('candidates')
      .insert({
        employer_id: user.id,
        session_id: session.session_id,
        candidate_name,
        candidate_email: candidate_email || null,
        job_title: job_title || null,
        status: 'created',
        display_status: 'Neu erstellt',
      })
      .select()
      .single()

    if (candidateError) {
      console.error('Error creating candidate:', candidateError)
      return NextResponse.json(
        { error: 'Failed to create candidate' },
        { status: 500 }
      )
    }

    return NextResponse.json(
      {
        message: 'Candidate created successfully',
        candidate,
        session_id: session.session_id,
      },
      { status: 201 }
    )
  } catch (error) {
    console.error('Create candidate error:', error)
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    )
  }
}
