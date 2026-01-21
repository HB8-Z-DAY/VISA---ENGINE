/**
 * Supabase Client for Browser (Client Components)
 *
 * Use this in Client Components where you need authentication state
 * or want to interact with Supabase from the browser.
 *
 * Example usage:
 *
 * 'use client'
 * import { createClient } from '@/lib/supabase/client'
 *
 * const supabase = createClient()
 * const { data, error } = await supabase.auth.getUser()
 */

import { createBrowserClient } from '@supabase/ssr'

export function createClient() {
  return createBrowserClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!
  )
}
