/**
 * CandidateProgress Component
 *
 * Shows visual progress bar for candidate's visa application
 */

import { Candidate } from '@/lib/supabase/types'

interface CandidateProgressProps {
  candidate: Candidate
}

export function CandidateProgress({ candidate }: CandidateProgressProps) {
  const { progress, steps } = getProgressData(candidate.status)

  return (
    <div className="bg-white rounded-xl p-6 border border-gray-200 shadow-sm">
      <h3 className="text-sm font-medium text-gray-900 mb-4">Fortschritt</h3>
      <div className="relative pt-1">
        {/* Progress Bar */}
        <div className="overflow-hidden h-2 mb-4 text-xs flex rounded bg-gray-100">
          <div
            style={{ width: `${progress}%` }}
            className="shadow-none flex flex-col text-center whitespace-nowrap text-white justify-center bg-blue-600 transition-all duration-500"
          ></div>
        </div>

        {/* Step Labels */}
        <div className="flex justify-between text-[11px] font-medium uppercase tracking-wide">
          {steps.map((step, index) => (
            <span
              key={index}
              className={
                step.completed
                  ? 'text-blue-600'
                  : step.current
                  ? 'text-blue-500'
                  : 'text-gray-400'
              }
            >
              {step.label}
            </span>
          ))}
        </div>
      </div>

      {/* Status Message */}
      <div className="mt-4 p-3 bg-gray-50 rounded-lg">
        <p className="text-sm text-gray-700">
          {getStatusMessage(candidate.status)}
        </p>
      </div>

      {/* Upload CTA for new candidates */}
      {candidate.status === 'created' && candidate.session_id && (
        <div className="mt-4">
          <a
            href={`/upload?session=${candidate.session_id}&candidate=${candidate.id}`}
            className="block w-full text-center px-4 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-sm font-medium shadow-sm transition-colors"
          >
            Jetzt Dokumente hochladen →
          </a>
        </div>
      )}
    </div>
  )
}

function getProgressData(status: string) {
  const allSteps = [
    { label: 'Upload', key: 'upload' },
    { label: 'Extraktion', key: 'extract' },
    { label: 'Prüfung', key: 'validate' },
    { label: 'Zahlung', key: 'payment' },
    { label: 'Fertig', key: 'complete' },
  ]

  let currentStep = 0
  let progress = 0

  switch (status) {
    case 'created':
    case 'upload':
    case 'uploading':
      currentStep = 0
      progress = 0
      break
    case 'extracting':
    case 'extracted':
      currentStep = 1
      progress = 20
      break
    case 'validating':
    case 'eligible':
      currentStep = 2
      progress = 40
      break
    case 'not_eligible':
    case 'failed':
      currentStep = 2
      progress = 40
      break
    case 'payment_pending':
      currentStep = 3
      progress = 60
      break
    case 'paid':
      currentStep = 4
      progress = 80
      break
    case 'complete':
      currentStep = 5
      progress = 100
      break
    default:
      currentStep = 0
      progress = 0
  }

  const steps = allSteps.map((step, index) => ({
    ...step,
    completed: index < currentStep,
    current: index === currentStep,
  }))

  return { progress, steps }
}

function getStatusMessage(status: string): string {
  switch (status) {
    case 'created':
    case 'upload':
      return 'Warten auf Dokumenten-Upload. Der Kandidat kann nun seine Dokumente (Pass, Diplom, Arbeitsvertrag) hochladen.'
    case 'uploading':
      return 'Dokumente werden hochgeladen...'
    case 'extracting':
      return 'Dokumente werden analysiert. Unsere KI extrahiert die relevanten Daten aus den hochgeladenen Dokumenten.'
    case 'extracted':
    case 'validating':
      return 'Daten werden geprüft. Die Universität wird in der Anabin-Datenbank validiert und die Berechtigung wird überprüft.'
    case 'eligible':
      return 'Berechtigung bestätigt! Der Kandidat erfüllt alle Voraussetzungen für die Blue Card.'
    case 'not_eligible':
      return 'Leider erfüllt der Kandidat nicht alle Voraussetzungen für die Blue Card.'
    case 'payment_pending':
      return 'Warten auf Zahlung. Die Berechtigung wurde bestätigt, nun muss die Gebühr von €500 bezahlt werden.'
    case 'paid':
      return 'Zahlung erfolgreich! Die Dokumente werden nun generiert.'
    case 'complete':
      return 'Antrag abgeschlossen! Alle Dokumente sind bereit zum Download.'
    case 'failed':
      return 'Ein Fehler ist aufgetreten. Bitte kontaktieren Sie den Support.'
    default:
      return 'Status unbekannt.'
  }
}
