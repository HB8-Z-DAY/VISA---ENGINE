/**
 * Server-side Authentication Helper Functions
 *
 * Use these in Server Components, Route Handlers, and Server Actions
 */

import { createClient } from './server'

/**
 * Get the currently authenticated user (server-side)
 * Returns null if not authenticated
 */
export async function getCurrentUser() {
  const supabase = await createClient()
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
  const supabase = await createClient()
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
