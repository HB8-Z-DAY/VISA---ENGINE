'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { createCheckoutSession, getSession, validateUniversity, type SessionData, type ExtractedData, type EligibilityResponse } from '@/lib/api';

export default function ReviewPage() {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(true);
  const [isAnalyzing, setIsAnalyzing] = useState(true);
  const [extractedData, setExtractedData] = useState<ExtractedData | null>(null);
  const [eligibility, setEligibility] = useState<EligibilityResponse | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [isProcessingPayment, setIsProcessingPayment] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [pollingAttempts, setPollingAttempts] = useState(0);

  const MAX_POLLING_ATTEMPTS = 30; // 30 attempts * 2 seconds = 60 seconds
  const POLLING_INTERVAL = 2000; // 2 seconds

  useEffect(() => {
    // Get session ID from localStorage
    const storedSessionId = localStorage.getItem('visa_session_id');
    if (!storedSessionId) {
      router.push('/upload');
      return;
    }

    setSessionId(storedSessionId);

    // Start polling for extraction data
    let attempts = 0;
    const pollInterval = setInterval(async () => {
      attempts++;
      setPollingAttempts(attempts);

      try {
        console.log(`[Review] Polling attempt ${attempts}/${MAX_POLLING_ATTEMPTS}`);
        const sessionData = await getSession(storedSessionId);

        // Check if extraction is complete
        if (sessionData.extracted_data) {
          console.log('[Review] Extraction data received!', sessionData);
          clearInterval(pollInterval);

          // STEP 1: Validate university against Anabin database
          console.log('[Review] Validating university against Anabin database...');
          let anabinStatus = 'Prüfung erforderlich'; // Default fallback

          try {
            const universityValidation = await validateUniversity(
              storedSessionId,
              sessionData.extracted_data.diploma.university_name,
              sessionData.extracted_data.diploma.country
            );

            console.log('[Review] University validation result:', universityValidation);

            // Get the real Anabin status from the database
            if (universityValidation.matches && universityValidation.matches.length > 0) {
              const topMatch = universityValidation.matches[0];
              anabinStatus = topMatch.status; // Real H+/H- status from database
              console.log(`[Review] ✅ University matched: ${topMatch.name} (${topMatch.status})`);
            } else {
              anabinStatus = 'Nicht gefunden in Anabin';
              console.log('[Review] ⚠️ No university match found in Anabin database');
            }
          } catch (error) {
            console.error('[Review] University validation failed:', error);
            anabinStatus = 'Validierung fehlgeschlagen';
          }

          // STEP 2: Transform backend data to frontend format
          const transformedData: ExtractedData = {
            personal_data: {
              name: sessionData.extracted_data.passport.name || 'Unbekannt',
              nationality: sessionData.extracted_data.passport.nationality || 'Unbekannt',
              passport_number: sessionData.extracted_data.passport.passport_number || 'Unbekannt',
              passport_expiry: sessionData.extracted_data.passport.expiry_date || 'Unbekannt',
            },
            education: {
              university: sessionData.extracted_data.diploma.university_name || 'Unbekannt',
              degree: sessionData.extracted_data.diploma.degree_level || 'Unbekannt',
              anabin_status: anabinStatus, // Real status from Anabin database
            },
            employment: {
              employer: sessionData.extracted_data.contract.employer || 'Unbekannt',
              position: sessionData.extracted_data.contract.job_title || 'Unbekannt',
              salary: sessionData.extracted_data.contract.salary_annual || 0,
              start_date: sessionData.extracted_data.contract.start_date || 'Unbekannt',
            },
          };

          setExtractedData(transformedData);

          // STEP 3: REAL eligibility validation
          const salary = sessionData.extracted_data.contract.salary_annual || 0;
          const passportExpiry = sessionData.extracted_data.passport.expiry_date;

          // Check 1: Salary validation
          let salaryPass = false;
          let salaryReason = '';
          if (salary === null || salary === 0) {
            salaryReason = 'Gehalt nicht angegeben';
          } else if (salary < 45300) {
            salaryReason = `Gehalt zu niedrig (min. €45.300, aktuell: €${salary.toLocaleString('de-DE')})`;
          } else {
            salaryPass = true;
          }

          // Check 2: Passport expiry validation
          let passportPass = false;
          let passportReason = '';
          if (passportExpiry) {
            const expiryDate = new Date(passportExpiry);
            const today = new Date();
            if (expiryDate < today) {
              passportReason = `Pass abgelaufen (gültig bis ${expiryDate.toLocaleDateString('de-DE')})`;
            } else {
              passportPass = true;
            }
          } else {
            passportReason = 'Passgültigkeit nicht angegeben';
          }

          // Check 3: Anabin validation (using REAL database status)
          let anabinPass = false;
          let anabinReason = '';
          if (anabinStatus && anabinStatus.includes('H+')) {
            anabinPass = true;
            console.log('[Review] ✅ Anabin check passed: H+ status confirmed');
          } else if (anabinStatus === 'Nicht gefunden in Anabin') {
            anabinReason = 'Hochschule nicht in Anabin-Datenbank gefunden';
            console.log('[Review] ❌ Anabin check failed: University not found');
          } else if (anabinStatus.includes('H-')) {
            anabinReason = 'Hochschule nicht anerkannt (H- Status)';
            console.log('[Review] ❌ Anabin check failed: H- status');
          } else {
            anabinReason = 'Anerkennung erforderlich (H+ Status nicht bestätigt)';
            console.log(`[Review] ❌ Anabin check failed: Status = ${anabinStatus}`);
          }

          // Calculate overall eligibility
          const allChecksPass = salaryPass && passportPass && anabinPass;
          const failureReasons: string[] = [];
          if (!salaryPass) failureReasons.push(salaryReason);
          if (!passportPass) failureReasons.push(passportReason);
          if (!anabinPass) failureReasons.push(anabinReason);

          setEligibility({
            eligible: allChecksPass,
            reasons: failureReasons,
            checks: {
              salary_meets_threshold: salaryPass,
              anabin_recognized: anabinPass,
              passport_valid: passportPass,
            },
          });

          setIsAnalyzing(false);
          setIsLoading(false);
        } else if (attempts >= MAX_POLLING_ATTEMPTS) {
          // Timeout after 60 seconds
          console.error('[Review] Polling timeout - extraction taking too long');
          clearInterval(pollInterval);
          setError('Die Dokumentenanalyse dauert länger als erwartet. Bitte versuchen Sie es erneut.');
          setIsAnalyzing(false);
          setIsLoading(false);
        }
      } catch (err) {
        console.error('[Review] Polling error:', err);
        if (attempts >= MAX_POLLING_ATTEMPTS) {
          clearInterval(pollInterval);
          setError('Fehler beim Laden der Daten. Bitte versuchen Sie es erneut.');
          setIsAnalyzing(false);
          setIsLoading(false);
        }
      }
    }, POLLING_INTERVAL);

    // Cleanup on unmount
    return () => clearInterval(pollInterval);
  }, [router]);

  const handleProceedToPayment = async () => {
    if (!sessionId) return;

    setIsProcessingPayment(true);
    try {
      const { checkout_url } = await createCheckoutSession(sessionId);
      window.location.href = checkout_url;
    } catch (error) {
      alert('Fehler beim Erstellen der Zahlungssitzung. Bitte versuchen Sie es erneut.');
      setIsProcessingPayment(false);
    }
  };

  const handleRetry = () => {
    // Reload the page to restart the polling process
    window.location.reload();
  };

  // Show analyzing state
  if (isAnalyzing && !error) {
    return (
      <div className="min-h-screen bg-white">
        <header className="border-b border-border">
          <div className="container mx-auto px-6 md:px-12 lg:px-24 py-6">
            <div className="flex items-center justify-between">
              <Link href="/" className="text-2xl font-semibold text-foreground">
                Visa-Engine
              </Link>
              <div className="text-sm text-muted-foreground">Schritt 2 von 3</div>
            </div>
          </div>
        </header>

        <main className="container mx-auto px-6 md:px-12 lg:px-24 py-12">
          <div className="max-w-3xl mx-auto text-center space-y-8">
            <div className="space-y-4">
              <div className="inline-flex items-center justify-center w-20 h-20 rounded-full bg-primary/10 mb-4">
                <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary"></div>
              </div>
              <h1 className="text-4xl font-bold text-foreground">Dokumente werden analysiert...</h1>
              <p className="text-lg text-muted-foreground">
                Unsere KI extrahiert Ihre Daten aus den hochgeladenen Dokumenten. Dies dauert etwa 30 Sekunden.
              </p>
            </div>

            <div className="bg-secondary/30 border border-border rounded-lg p-6">
              <div className="space-y-3">
                <div className="flex items-center gap-3 text-sm">
                  <div className="w-2 h-2 rounded-full bg-success animate-pulse"></div>
                  <span className="text-muted-foreground">Reisepass wird gelesen...</span>
                </div>
                <div className="flex items-center gap-3 text-sm">
                  <div className="w-2 h-2 rounded-full bg-success animate-pulse"></div>
                  <span className="text-muted-foreground">Hochschulzeugnis wird analysiert...</span>
                </div>
                <div className="flex items-center gap-3 text-sm">
                  <div className="w-2 h-2 rounded-full bg-success animate-pulse"></div>
                  <span className="text-muted-foreground">Arbeitsvertrag wird geprüft...</span>
                </div>
              </div>
            </div>

            <p className="text-sm text-muted-foreground">
              Versuch {pollingAttempts} von {MAX_POLLING_ATTEMPTS}
            </p>
          </div>
        </main>
      </div>
    );
  }

  // Show error state
  if (error) {
    return (
      <div className="min-h-screen bg-white">
        <header className="border-b border-border">
          <div className="container mx-auto px-6 md:px-12 lg:px-24 py-6">
            <div className="flex items-center justify-between">
              <Link href="/" className="text-2xl font-semibold text-foreground">
                Visa-Engine
              </Link>
              <div className="text-sm text-muted-foreground">Schritt 2 von 3</div>
            </div>
          </div>
        </header>

        <main className="container mx-auto px-6 md:px-12 lg:px-24 py-12">
          <div className="max-w-2xl mx-auto text-center space-y-8">
            <div className="space-y-4">
              <div className="inline-flex items-center justify-center w-20 h-20 rounded-full bg-destructive/10 mb-4">
                <span className="text-4xl">⚠️</span>
              </div>
              <h1 className="text-4xl font-bold text-foreground">Fehler bei der Analyse</h1>
              <p className="text-lg text-muted-foreground">{error}</p>
            </div>

            <div className="flex gap-4 justify-center">
              <Button size="lg" onClick={handleRetry}>
                Erneut versuchen
              </Button>
              <Button size="lg" variant="outline" onClick={() => router.push('/upload')}>
                Zurück zum Upload
              </Button>
            </div>
          </div>
        </main>
      </div>
    );
  }

  if (isLoading) {
    return <ReviewPageSkeleton />;
  }

  if (!extractedData || !eligibility) {
    return null;
  }

  return (
    <div className="min-h-screen bg-white">
      {/* Header */}
      <header className="border-b border-border">
        <div className="container mx-auto px-6 md:px-12 lg:px-24 py-6">
          <div className="flex items-center justify-between">
            <Link href="/" className="text-2xl font-semibold text-foreground">
              Visa-Engine
            </Link>
            <div className="text-sm text-muted-foreground">Schritt 2 von 3</div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-6 md:px-12 lg:px-24 py-12">
        <div className="max-w-6xl mx-auto">
          {/* Title */}
          <div className="mb-12">
            <h1 className="text-4xl font-bold text-foreground mb-2">Datenprüfung</h1>
            <p className="text-lg text-muted-foreground">
              Überprüfen Sie die extrahierten Daten und Ihre Blue Card Berechtigung.
            </p>
          </div>

          <div className="grid lg:grid-cols-3 gap-8">
            {/* Left Column - Data Cards */}
            <div className="lg:col-span-2 space-y-6">
              {/* Personal Data Card */}
              <Card className="shadow-sm">
                <CardHeader>
                  <CardTitle className="text-xl">Persönliche Daten</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <div className="text-sm text-muted-foreground mb-1">Name</div>
                      <div className="font-medium">{extractedData.personal_data.name}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground mb-1">Nationalität</div>
                      <div className="font-medium">{extractedData.personal_data.nationality}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground mb-1">Passnummer</div>
                      <div className="font-medium font-mono">{extractedData.personal_data.passport_number}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground mb-1">Pass gültig bis</div>
                      <div className="font-medium">
                        {new Date(extractedData.personal_data.passport_expiry).toLocaleDateString('de-DE')}
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Education Card */}
              <Card className="shadow-sm">
                <CardHeader>
                  <CardTitle className="text-xl">Ausbildung</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <div className="text-sm text-muted-foreground mb-1">Universität</div>
                      <div className="font-medium">{extractedData.education.university}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground mb-1">Abschluss</div>
                      <div className="font-medium">{extractedData.education.degree}</div>
                    </div>
                    <div className="col-span-2">
                      <div className="text-sm text-muted-foreground mb-1">Anabin Status</div>
                      <div className="flex items-center gap-2">
                        {extractedData.education.anabin_status.includes('H+') ? (
                          <>
                            <Badge className="bg-green-600 hover:bg-green-700 text-white">
                              ✅ {extractedData.education.anabin_status}
                            </Badge>
                            <span className="text-sm text-muted-foreground">(Anerkannt)</span>
                          </>
                        ) : extractedData.education.anabin_status.includes('H-') ? (
                          <>
                            <Badge className="bg-yellow-600 hover:bg-yellow-700 text-white">
                              ⚠️ {extractedData.education.anabin_status}
                            </Badge>
                            <span className="text-sm text-muted-foreground">(Nicht anerkannt)</span>
                          </>
                        ) : extractedData.education.anabin_status === 'Nicht gefunden in Anabin' ? (
                          <>
                            <Badge className="bg-red-600 hover:bg-red-700 text-white">
                              ❌ {extractedData.education.anabin_status}
                            </Badge>
                            <span className="text-sm text-muted-foreground">(Nicht gefunden)</span>
                          </>
                        ) : (
                          <>
                            <Badge className="bg-gray-600 hover:bg-gray-700 text-white">
                              ℹ️ {extractedData.education.anabin_status}
                            </Badge>
                            <span className="text-sm text-muted-foreground">(Prüfung erforderlich)</span>
                          </>
                        )}
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Employment Card */}
              <Card className="shadow-sm">
                <CardHeader>
                  <CardTitle className="text-xl">Beschäftigung</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <div className="text-sm text-muted-foreground mb-1">Arbeitgeber</div>
                      <div className="font-medium">{extractedData.employment.employer}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground mb-1">Position</div>
                      <div className="font-medium">{extractedData.employment.position}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground mb-1">Jahresgehalt</div>
                      <div className="font-medium text-lg">
                        €{extractedData.employment.salary.toLocaleString('de-DE')}
                      </div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground mb-1">Startdatum</div>
                      <div className="font-medium">
                        {new Date(extractedData.employment.start_date).toLocaleDateString('de-DE')}
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Right Column - Summary */}
            <div className="space-y-6">
              {/* Eligibility Card */}
              {eligibility.eligible ? (
                <Card className="shadow-sm border-2 border-success/20 bg-success/5">
                  <CardHeader>
                    <div className="flex items-center gap-2 mb-2">
                      <span className="text-3xl">✅</span>
                      <CardTitle className="text-xl text-success">Berechtigt</CardTitle>
                    </div>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <p className="text-sm text-muted-foreground">
                      Sie erfüllen alle Voraussetzungen für die Blue Card!
                    </p>

                    <div className="space-y-2">
                      <div className="text-sm font-semibold mb-2">Prüfungen:</div>
                      <div className="flex items-center gap-2 text-sm">
                        <span className="text-success">✓</span>
                        <span>Gehalt über €45.300</span>
                      </div>
                      <div className="flex items-center gap-2 text-sm">
                        <span className="text-success">✓</span>
                        <span>Anabin: H+ (Anerkannt)</span>
                      </div>
                      <div className="flex items-center gap-2 text-sm">
                        <span className="text-success">✓</span>
                        <span>Pass gültig</span>
                      </div>
                    </div>

                    <div className="pt-4 border-t border-border">
                      <div className="text-sm text-muted-foreground mb-1">Gebühr</div>
                      <div className="text-3xl font-bold text-foreground mb-4">€500</div>

                      <Button
                        className="w-full"
                        size="lg"
                        onClick={handleProceedToPayment}
                        disabled={isProcessingPayment}
                      >
                        {isProcessingPayment ? 'Wird weitergeleitet...' : 'Zur Zahlung →'}
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              ) : (
                <Card className="shadow-sm border-2 border-warning/20 bg-warning/5">
                  <CardHeader>
                    <div className="flex items-center gap-2 mb-2">
                      <span className="text-3xl">⚠️</span>
                      <CardTitle className="text-xl text-warning">Nicht berechtigt</CardTitle>
                    </div>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="space-y-2">
                      {eligibility.reasons.map((reason, index) => (
                        <Alert key={index} className="bg-warning/10 border-warning">
                          <AlertDescription>{reason}</AlertDescription>
                        </Alert>
                      ))}
                    </div>

                    <Button variant="outline" className="w-full" onClick={() => router.push('/upload')}>
                      Dokumente ändern
                    </Button>
                  </CardContent>
                </Card>
              )}
            </div>
          </div>

          {/* Back Button */}
          <div className="mt-12">
            <Button variant="outline" onClick={() => router.push('/upload')}>
              ← Zurück zu Dokumenten
            </Button>
          </div>
        </div>
      </main>
    </div>
  );
}

function ReviewPageSkeleton() {
  return (
    <div className="min-h-screen bg-white">
      <header className="border-b border-border">
        <div className="container mx-auto px-6 md:px-12 lg:px-24 py-6">
          <div className="flex items-center justify-between">
            <Skeleton className="h-8 w-32" />
            <Skeleton className="h-5 w-24" />
          </div>
        </div>
      </header>

      <main className="container mx-auto px-6 md:px-12 lg:px-24 py-12">
        <div className="max-w-6xl mx-auto">
          <Skeleton className="h-12 w-64 mb-2" />
          <Skeleton className="h-6 w-96 mb-12" />

          <div className="grid lg:grid-cols-3 gap-8">
            <div className="lg:col-span-2 space-y-6">
              <Skeleton className="h-48 w-full" />
              <Skeleton className="h-48 w-full" />
              <Skeleton className="h-48 w-full" />
            </div>
            <div>
              <Skeleton className="h-96 w-full" />
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
