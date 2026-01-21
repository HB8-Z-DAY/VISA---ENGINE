/**
 * Database Types
 *
 * TypeScript types for our Supabase database schema
 */

export interface Employer {
  id: string
  company_name: string
  email: string
  betriebsnummer: string | null
  address_street: string | null
  address_city: string | null
  address_postal_code: string | null
  address_country: string
  contact_person: string | null
  contact_phone: string | null
  plan_type: 'per_hire' | 'annual' | 'enterprise'
  plan_status: 'active' | 'suspended' | 'cancelled'
  plan_expires_at: string | null
  created_at: string
  updated_at: string
  last_login_at: string | null
  settings: Record<string, any>
  deleted_at: string | null
}

export interface Session {
  id: string
  session_id: string
  status:
    | 'created'
    | 'upload'
    | 'uploaded'
    | 'extracting'
    | 'extracted'
    | 'validating'
    | 'university_validated'
    | 'eligibility_checking'
    | 'eligibility_checked'
    | 'eligible'
    | 'not_eligible'
    | 'payment_pending'
    | 'paid'
    | 'complete'
    | 'expired'
    | 'failed'
  files_uploaded: string[]
  file_paths: Record<string, string>
  extracted_data: {
    passport?: {
      firstName?: string
      lastName?: string
      nationality?: string
      dateOfBirth?: string
      passportNumber?: string
      email?: string
    }
    diploma?: {
      universityName?: string
      degree?: string
      fieldOfStudy?: string
      graduationDate?: string
    }
    contract?: {
      employer?: string
      jobTitle?: string
      salary?: number
      startDate?: string
    }
  }
  confidence_scores: Record<string, number>
  university_matches: Array<{
    id: number
    name: string
    city: string
    country: string
    status: string
    confidence: number
  }>
  selected_university: {
    id?: number
    name?: string
    city?: string
    country?: string
    status?: string
  } | null
  eligibility_result: {
    eligible?: boolean
    checks?: Array<{
      name: string
      passed: boolean
      message: string
    }>
  } | null
  eligibility_passed: boolean | null
  payment_status: 'unpaid' | 'pending' | 'paid' | 'failed' | 'refunded'
  payment_amount: number
  payment_currency: string
  stripe_session_id: string | null
  stripe_payment_intent_id: string | null
  paid_at: string | null
  pdf_generated: boolean
  pdf_path: string | null
  pdf_generated_at: string | null
  created_at: string
  updated_at: string
  expires_at: string
  metadata: Record<string, any>
  client_ip: string | null
  user_agent: string | null
}

export interface Candidate {
  id: string
  employer_id: string
  session_id: string | null
  candidate_name: string
  candidate_email: string | null
  job_title: string | null
  nationality: string | null
  status:
    | 'created'
    | 'upload'
    | 'uploading'
    | 'extracting'
    | 'validating'
    | 'eligible'
    | 'not_eligible'
    | 'payment_pending'
    | 'paid'
    | 'complete'
    | 'failed'
  display_status: string | null
  university_name: string | null
  university_anabin_status: string | null
  salary_amount: number | null
  eligibility_passed: boolean | null
  created_at: string
  updated_at: string
  completed_at: string | null
  notes: string | null
  internal_metadata: Record<string, any>
  deleted_at: string | null
}

export interface CandidateWithSession extends Candidate {
  session: Session | null
}

export interface EmployerStats {
  total_candidates: number
  complete_candidates: number
  in_progress_candidates: number
  not_eligible_candidates: number
  total_paid: number
}

export type CandidateStatus = Candidate['status']
export type SessionStatus = Session['status']
export type PaymentStatus = Session['payment_status']
