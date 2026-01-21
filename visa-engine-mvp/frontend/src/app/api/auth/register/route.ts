/**
 * POST /api/auth/register
 *
 * Register a new employer account
 *
 * Request body:
 * {
 *   email: string
 *   password: string
 *   company_name: string
 *   contact_person?: string
 *   betriebsnummer?: string
 * }
 */

import { createAdminClient } from '@/lib/supabase/admin'
import { NextResponse } from 'next/server'

export async function POST(request: Request) {
  try {
    const body = await request.json()
    const { email, password, company_name, contact_person, betriebsnummer } = body

    // Validation
    if (!email || !password || !company_name) {
      return NextResponse.json(
        { error: 'Email, password, and company name are required' },
        { status: 400 }
      )
    }

    if (password.length < 8) {
      return NextResponse.json(
        { error: 'Password must be at least 8 characters' },
        { status: 400 }
      )
    }

    // Use admin client to bypass RLS
    const supabase = createAdminClient()

    // 1. Create auth user
    const { data: authData, error: authError } = await supabase.auth.admin.createUser({
      email,
      password,
      email_confirm: true, // Auto-confirm for development
      user_metadata: {
        company_name,
        contact_person,
      },
    })

    if (authError) {
      console.error('Auth signup error:', authError)
      return NextResponse.json({ error: authError.message }, { status: 400 })
    }

    if (!authData.user) {
      return NextResponse.json({ error: 'User creation failed' }, { status: 500 })
    }

    // 2. Create employer profile (using admin client bypasses RLS)
    const { data: employer, error: employerError } = await supabase
      .from('employers')
      .insert({
        id: authData.user.id,
        email,
        company_name,
        contact_person: contact_person || null,
        betriebsnummer: betriebsnummer || null,
      })
      .select()
      .single()

    if (employerError) {
      console.error('Employer creation error:', employerError)
      // Rollback: delete auth user if employer creation fails
      await supabase.auth.admin.deleteUser(authData.user.id)
      return NextResponse.json(
        { error: 'Failed to create employer profile' },
        { status: 500 }
      )
    }

    return NextResponse.json(
      {
        message: 'Account created successfully',
        user: {
          id: authData.user.id,
          email: authData.user.email,
        },
        employer: {
          id: employer.id,
          company_name: employer.company_name,
        },
      },
      { status: 201 }
    )
  } catch (error) {
    console.error('Registration error:', error)
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    )
  }
}
