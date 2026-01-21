/**
 * GET /api/auth/user
 *
 * Get current authenticated user and employer profile
 */

import { createClient } from '@/lib/supabase/server'
import { NextResponse } from 'next/server'

export async function GET() {
  try {
    const supabase = await createClient()

    const {
      data: { user },
      error: userError,
    } = await supabase.auth.getUser()

    if (userError || !user) {
      return NextResponse.json({ user: null, employer: null }, { status: 401 })
    }

    // Fetch employer profile
    const { data: employer, error: employerError } = await supabase
      .from('employers')
      .select('*')
      .eq('id', user.id)
      .is('deleted_at', null)
      .single()

    if (employerError) {
      console.error('Error fetching employer:', employerError)
      return NextResponse.json(
        { user, employer: null },
        { status: 200 }
      )
    }

    return NextResponse.json({
      user: {
        id: user.id,
        email: user.email,
      },
      employer,
    })
  } catch (error) {
    console.error('Get user error:', error)
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    )
  }
}
