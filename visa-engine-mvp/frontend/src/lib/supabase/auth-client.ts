/**
 * Client-side Authentication Helper Functions
 *
 * Use these in Client Components (pages with 'use client')
 */

'use client'

import { createClient } from './client'

/**
 * Sign up a new employer with email and password
 */
export async function signUp(
  email: string,
  password: string,
  companyData: {
    company_name: string
    contact_person?: string
    betriebsnummer?: string
  }
) {
  const supabase = createClient()

  // 1. Create auth user
  const { data: authData, error: authError } = await supabase.auth.signUp({
    email,
    password,
    options: {
      emailRedirectTo: `${window.location.origin}/auth/callback`,
    },
  })

  if (authError) throw authError
  if (!authData.user) throw new Error('User creation failed')

  // 2. Create employer profile
  const { data: employer, error: employerError } = await supabase
    .from('employers')
    .insert({
      id: authData.user.id,
      email,
      ...companyData,
    })
    .select()
    .single()

  if (employerError) throw employerError

  return { user: authData.user, employer }
}

/**
 * Sign in with email and password
 */
export async function signIn(email: string, password: string) {
  const supabase = createClient()

  const { data, error } = await supabase.auth.signInWithPassword({
    email,
    password,
  })

  if (error) throw error

  // Update last login
  await supabase
    .from('employers')
    .update({ last_login_at: new Date().toISOString() })
    .eq('id', data.user.id)

  return data
}

/**
 * Sign out
 */
export async function signOut() {
  const supabase = createClient()
  const { error } = await supabase.auth.signOut()
  if (error) throw error
}

/**
 * Send password reset email
 */
export async function resetPassword(email: string) {
  const supabase = createClient()

  const { error } = await supabase.auth.resetPasswordForEmail(email, {
    redirectTo: `${window.location.origin}/auth/reset-password`,
  })

  if (error) throw error
}

/**
 * Update password
 */
export async function updatePassword(newPassword: string) {
  const supabase = createClient()

  const { error } = await supabase.auth.updateUser({
    password: newPassword,
  })

  if (error) throw error
}
