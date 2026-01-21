/**
 * CandidateData Component
 *
 * Shows extracted data summary from session
 */

import { Session } from '@/lib/supabase/types'

interface CandidateDataProps {
  session: Session
}

export function CandidateData({ session }: CandidateDataProps) {
  const { extracted_data, selected_university } = session

  if (!extracted_data || Object.keys(extracted_data).length === 0) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-6">
        <h3 className="text-sm font-medium text-gray-900 mb-4">
          Zusammenfassung
        </h3>
        <p className="text-sm text-gray-500">
          Noch keine Daten verfügbar. Warten auf Dokumenten-Upload.
        </p>
      </div>
    )
  }

  const passport = extracted_data.passport
  const diploma = extracted_data.diploma
  const contract = extracted_data.contract

  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-6">
      <h3 className="text-sm font-medium text-gray-900 mb-6">
        Zusammenfassung
      </h3>
      <div className="grid grid-cols-2 gap-y-8 gap-x-4">
        {/* Nationality */}
        {passport?.nationality && (
          <div>
            <p className="text-[11px] font-medium text-gray-500 uppercase tracking-wider mb-1">
              Nationalität
            </p>
            <div className="flex items-center gap-2">
              <span className="text-lg">
                {getCountryFlag(passport.nationality)}
              </span>
              <span className="font-medium text-gray-900">
                {passport.nationality}
              </span>
            </div>
          </div>
        )}

        {/* University */}
        {(selected_university?.name || diploma?.universityName) && (
          <div>
            <p className="text-[11px] font-medium text-gray-500 uppercase tracking-wider mb-1">
              Universität
            </p>
            <div className="flex items-center gap-2">
              <span className="font-medium text-gray-900">
                {selected_university?.name || diploma?.universityName}
              </span>
              {selected_university?.status && (
                <span className="text-[10px] font-bold bg-emerald-100 text-emerald-700 px-1.5 py-0.5 rounded border border-emerald-200">
                  {selected_university.status}
                </span>
              )}
            </div>
          </div>
        )}

        {/* Salary */}
        {contract?.salary && (
          <div>
            <p className="text-[11px] font-medium text-gray-500 uppercase tracking-wider mb-1">
              Gehalt
            </p>
            <div className="flex items-center gap-2">
              <span className="font-medium text-gray-900">
                €{Number(contract.salary).toLocaleString('de-DE')} / Jahr
              </span>
              {Number(contract.salary) >= 43800 && (
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  width="16"
                  height="16"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  className="text-green-500"
                >
                  <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
                  <polyline points="22 4 12 14.01 9 11.01" />
                </svg>
              )}
            </div>
          </div>
        )}

        {/* Job Title */}
        {contract?.jobTitle && (
          <div>
            <p className="text-[11px] font-medium text-gray-500 uppercase tracking-wider mb-1">
              Position
            </p>
            <span className="font-medium text-gray-900">
              {contract.jobTitle}
            </span>
          </div>
        )}

        {/* Degree */}
        {diploma?.degree && (
          <div>
            <p className="text-[11px] font-medium text-gray-500 uppercase tracking-wider mb-1">
              Abschluss
            </p>
            <span className="font-medium text-gray-900">{diploma.degree}</span>
          </div>
        )}

        {/* Field of Study */}
        {diploma?.fieldOfStudy && (
          <div>
            <p className="text-[11px] font-medium text-gray-500 uppercase tracking-wider mb-1">
              Studienrichtung
            </p>
            <span className="font-medium text-gray-900">
              {diploma.fieldOfStudy}
            </span>
          </div>
        )}
      </div>
    </div>
  )
}

function getCountryFlag(nationality: string): string {
  const flagMap: Record<string, string> = {
    India: '🇮🇳',
    Indien: '🇮🇳',
    USA: '🇺🇸',
    'United States': '🇺🇸',
    China: '🇨🇳',
    Brazil: '🇧🇷',
    Brasilien: '🇧🇷',
    Mexico: '🇲🇽',
    Mexiko: '🇲🇽',
    Russia: '🇷🇺',
    Russland: '🇷🇺',
    Turkey: '🇹🇷',
    Türkei: '🇹🇷',
    Ukraine: '🇺🇦',
    Pakistan: '🇵🇰',
    Nigeria: '🇳🇬',
    Egypt: '🇪🇬',
    Ägypten: '🇪🇬',
  }

  return flagMap[nationality] || '🌍'
}
