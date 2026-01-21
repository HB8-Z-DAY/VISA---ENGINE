/**
 * Authentication Helper Functions
 *
 * Convenience functions for common auth operations
 */

import { createClient as createBrowserClient } from './client'
import { createClient as createServerClient } from './server'

// ============================================================
// Server-side Auth Helpers (for Server Components / Route Handlers)
// ============================================================

/**
 * Get the currently authenticated user (server-side)
 * Returns null if not authenticated
 */
export async function getCurrentUser() {
  const supabase = await createServerClient()
  const {
    data: { user },
  } = await supabase.auth.getUser()
  return user
}

/**
 * Get the current employer profile (server-side)
 * Returns null if not authenticated or no employer profile found
 */
export async function getCurrentEmployer() {
  const supabase = await createServerClient()
  const {
    data: { user },
  } = await supabase.auth.getUser()

  if (!user) return null

  const { data: employer } = await supabase
    .from('employers')
    .select('*')
    .eq('id', user.id)
    .single()

  return employer
}

/**
 * Require authentication (server-side)
 * Throws error if not authenticated - use in Server Components/Actions
 */
export async function requireAuth() {
  const user = await getCurrentUser()
  if (!user) {
    throw new Error('Unauthorized')
  }
  return user
}

/**
 * Require employer profile (server-side)
 * Throws error if not authenticated or no employer profile
 */
export async function requireEmployer() {
  const employer = await getCurrentEmployer()
  if (!employer) {
    throw new Error('Employer profile not found')
  }
  return employer
}

// ============================================================
// Client-side Auth Functions (for Client Components)
// ============================================================

/**
 * Sign up a new employer with email and password
 */
export async function signUp(email: string, password: string, companyData: {
  company_name: string
  contact_person?: string
  betriebsnummer?: string
}) {
  const supabase = createBrowserClient()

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
  const supabase = createBrowserClient()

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
  const supabase = createBrowserClient()
  const { error } = await supabase.auth.signOut()
  if (error) throw error
}

/**
 * Send password reset email
 */
export async function resetPassword(email: string) {
  const supabase = createBrowserClient()

  const { error } = await supabase.auth.resetPasswordForEmail(email, {
    redirectTo: `${window.location.origin}/auth/reset-password`,
  })

  if (error) throw error
}

/**
 * Update password
 */
export async function updatePassword(newPassword: string) {
  const supabase = createBrowserClient()

  const { error } = await supabase.auth.updateUser({
    password: newPassword,
  })

  if (error) throw error
}
