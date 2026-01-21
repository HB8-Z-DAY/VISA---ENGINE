const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface UploadDocumentsResponse {
  session_id: string;
  message: string;
}

export interface ExtractedData {
  personal_data: {
    name: string;
    nationality: string;
    passport_number: string;
    passport_expiry: string;
  };
  education: {
    university: string;
    degree: string;
    anabin_status: string;
  };
  employment: {
    employer: string;
    position: string;
    salary: number;
    start_date: string;
  };
}

export interface EligibilityResponse {
  eligible: boolean;
  reasons: string[];
  checks: {
    salary_meets_threshold: boolean;
    anabin_recognized: boolean;
    passport_valid: boolean;
  };
}

export interface CheckoutResponse {
  checkout_url: string;
}

export interface PaymentStatusResponse {
  paid: boolean;
  session_id: string;
}

export interface SessionData {
  session_id: string;
  status: 'uploaded' | 'extracting' | 'extracted' | 'validated' | 'eligible';
  files_uploaded: string[];
  extracted_data?: {
    passport: {
      name: string | null;
      date_of_birth: string | null;
      nationality: string | null;
      passport_number: string | null;
      expiry_date: string | null;
      error?: string;
    };
    diploma: {
      university_name: string | null;
      degree_level: string | null;
      field_of_study: string | null;
      graduation_year: number | null;
      country: string | null;
      error?: string;
    };
    contract: {
      employer: string | null;
      salary_annual: number | null;
      job_title: string | null;
      start_date: string | null;
      contract_duration_months: number | null;
      error?: string;
    };
  };
  confidence_scores?: {
    passport: number;
    diploma: number;
    contract: number;
  };
  created_at: string;
  expires_at: string;
}

export async function uploadDocuments(
  passport: File,
  diploma: File,
  contract: File
): Promise<UploadDocumentsResponse> {
  const formData = new FormData();
  formData.append('passport', passport);
  formData.append('diploma', diploma);
  formData.append('contract', contract);

  const response = await fetch(`${API_URL}/api/upload/documents`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    throw new Error('Failed to upload documents');
  }

  return response.json();
}

export async function extractData(sessionId: string): Promise<ExtractedData> {
  const response = await fetch(`${API_URL}/api/extract`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ session_id: sessionId }),
  });

  if (!response.ok) {
    throw new Error('Failed to extract data');
  }

  return response.json();
}

export async function checkEligibility(sessionId: string): Promise<EligibilityResponse> {
  const response = await fetch(`${API_URL}/api/validate/eligibility`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ session_id: sessionId }),
  });

  if (!response.ok) {
    throw new Error('Failed to check eligibility');
  }

  return response.json();
}

export async function createCheckoutSession(sessionId: string): Promise<CheckoutResponse> {
  const response = await fetch(`${API_URL}/api/payment/create-checkout`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ session_id: sessionId }),
  });

  if (!response.ok) {
    throw new Error('Failed to create checkout session');
  }

  return response.json();
}

export async function checkPaymentStatus(sessionId: string): Promise<PaymentStatusResponse> {
  const response = await fetch(`${API_URL}/api/payment/status?session_id=${sessionId}`);

  if (!response.ok) {
    throw new Error('Failed to check payment status');
  }

  return response.json();
}

export function getDownloadUrl(sessionId: string): string {
  return `${API_URL}/api/download/${sessionId}`;
}

export async function getSession(sessionId: string): Promise<SessionData> {
  const response = await fetch(`${API_URL}/api/session/${sessionId}`);

  if (!response.ok) {
    throw new Error('Failed to fetch session data');
  }

  return response.json();
}

export function triggerExtraction(sessionId: string): void {
  // Fire-and-forget - trigger extraction in background without waiting
  fetch(`${API_URL}/api/extract`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ session_id: sessionId }),
  }).catch((error) => {
    console.error('Background extraction failed:', error);
    // Don't throw - this is fire-and-forget
  });
}

// University validation types
export interface UniversityMatch {
  id: number;
  name: string;
  city: string | null;
  country: string;
  status: string;
}

export interface UniversityValidationResponse {
  session_id: string;
  matches: UniversityMatch[];
  requires_manual_review: boolean;
  status: string;
  warnings: string[];
}

export async function validateUniversity(
  sessionId: string,
  universityName?: string,
  country?: string
): Promise<UniversityValidationResponse> {
  const response = await fetch(`${API_URL}/api/validate/university`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      session_id: sessionId,
      university_name: universityName,
      country: country,
    }),
  });

  if (!response.ok) {
    throw new Error('Failed to validate university');
  }

  return response.json();
}
