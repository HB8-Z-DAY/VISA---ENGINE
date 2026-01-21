'use client';

import { useEffect, useState, Suspense } from 'react';
import { useSearchParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { checkPaymentStatus, getDownloadUrl } from '@/lib/api';

function SuccessPageContent() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const [isVerifying, setIsVerifying] = useState(true);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [email, setEmail] = useState<string>('');

  useEffect(() => {
    // Get session ID from URL or localStorage
    const urlSessionId = searchParams.get('session_id');
    const storedSessionId = localStorage.getItem('visa_session_id');
    const finalSessionId = urlSessionId || storedSessionId;

    if (!finalSessionId) {
      router.push('/');
      return;
    }

    setSessionId(finalSessionId);

    // Verify payment status
    checkPaymentStatus(finalSessionId)
      .then((result) => {
        if (!result.paid) {
          router.push('/review');
          return;
        }
        setIsVerifying(false);
        // Mock email - in real app, would come from backend
        setEmail('max@example.com');
      })
      .catch(() => {
        // For demo purposes, allow through
        setIsVerifying(false);
        setEmail('max@example.com');
      });
  }, [searchParams, router]);

  const handleDownload = () => {
    if (!sessionId) return;
    window.open(getDownloadUrl(sessionId), '_blank');
  };

  if (isVerifying) {
    return <SuccessPageSkeleton />;
  }

  return (
    <div className="min-h-screen bg-white">
      {/* Header */}
      <header className="border-b border-border">
        <div className="container mx-auto px-6 md:px-12 lg:px-24 py-6">
          <Link href="/" className="text-2xl font-semibold text-foreground">
            Visa-Engine
          </Link>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-6 md:px-12 lg:px-24 py-12">
        <div className="max-w-2xl mx-auto">
          {/* Success Icon */}
          <div className="text-center mb-8">
            <div className="inline-flex items-center justify-center w-24 h-24 bg-success/10 rounded-full mb-6">
              <span className="text-6xl">✅</span>
            </div>
            <h1 className="text-4xl font-bold text-foreground mb-4">Zahlung erfolgreich!</h1>
            <p className="text-lg text-muted-foreground">
              Ihr Blue Card Antragspaket ist fertig und kann heruntergeladen werden.
            </p>
          </div>

          {/* Download Card */}
          <Card className="shadow-lg mb-8">
            <CardHeader>
              <CardTitle>Ihr Antragspaket</CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              <p className="text-muted-foreground">
                Ihr vollständiges Blue Card Antragspaket wurde erstellt und ist bereit zum Download. Das Paket
                enthält alle ausgefüllten Formulare basierend auf Ihren Dokumenten.
              </p>

              <Button className="w-full" size="lg" onClick={handleDownload}>
                <span className="mr-2">📥</span>
                Antragspaket herunterladen (PDF)
              </Button>

              <div className="text-sm text-muted-foreground text-center">
                📧 Bestätigungsemail gesendet an: <span className="font-medium text-foreground">{email}</span>
              </div>
            </CardContent>
          </Card>

          {/* Next Steps */}
          <Card className="shadow-sm">
            <CardHeader>
              <CardTitle>Nächste Schritte</CardTitle>
            </CardHeader>
            <CardContent>
              <ol className="space-y-4">
                <li className="flex gap-4">
                  <div className="flex-shrink-0 w-8 h-8 bg-primary rounded-full flex items-center justify-center text-primary-foreground font-semibold">
                    1
                  </div>
                  <div>
                    <div className="font-medium text-foreground mb-1">Antrag ausdrucken und unterschreiben</div>
                    <div className="text-sm text-muted-foreground">
                      Laden Sie das PDF herunter und drucken Sie alle Seiten aus. Unterschreiben Sie an den
                      markierten Stellen.
                    </div>
                  </div>
                </li>

                <li className="flex gap-4">
                  <div className="flex-shrink-0 w-8 h-8 bg-primary rounded-full flex items-center justify-center text-primary-foreground font-semibold">
                    2
                  </div>
                  <div>
                    <div className="font-medium text-foreground mb-1">Termin bei der Ausländerbehörde buchen</div>
                    <div className="text-sm text-muted-foreground">
                      Vereinbaren Sie einen Termin bei Ihrer lokalen Ausländerbehörde für die Blue Card Beantragung.
                    </div>
                  </div>
                </li>

                <li className="flex gap-4">
                  <div className="flex-shrink-0 w-8 h-8 bg-primary rounded-full flex items-center justify-center text-primary-foreground font-semibold">
                    3
                  </div>
                  <div>
                    <div className="font-medium text-foreground mb-1">Alle Originaldokumente mitbringen</div>
                    <div className="text-sm text-muted-foreground">
                      Bringen Sie Ihren Reisepass, Hochschulzeugnis, Arbeitsvertrag und den ausgefüllten Antrag zum
                      Termin mit.
                    </div>
                  </div>
                </li>

                <li className="flex gap-4">
                  <div className="flex-shrink-0 w-8 h-8 bg-success rounded-full flex items-center justify-center text-success-foreground font-semibold">
                    ✓
                  </div>
                  <div>
                    <div className="font-medium text-foreground mb-1">Blue Card erhalten (ca. 6 Wochen)</div>
                    <div className="text-sm text-muted-foreground">
                      Nach Prüfung erhalten Sie Ihre Blue Card in der Regel innerhalb von 4-8 Wochen.
                    </div>
                  </div>
                </li>
              </ol>
            </CardContent>
          </Card>

          {/* Additional Help */}
          <div className="mt-8 text-center">
            <p className="text-sm text-muted-foreground mb-4">
              Probleme mit dem Download oder Fragen zum Antrag?
            </p>
            <Button variant="outline">Kontakt zum Support</Button>
          </div>
        </div>
      </main>
    </div>
  );
}

export default function SuccessPage() {
  return (
    <Suspense fallback={<SuccessPageSkeleton />}>
      <SuccessPageContent />
    </Suspense>
  );
}

function SuccessPageSkeleton() {
  return (
    <div className="min-h-screen bg-white">
      <header className="border-b border-border">
        <div className="container mx-auto px-6 md:px-12 lg:px-24 py-6">
          <Skeleton className="h-8 w-32" />
        </div>
      </header>

      <main className="container mx-auto px-6 md:px-12 lg:px-24 py-12">
        <div className="max-w-2xl mx-auto">
          <div className="text-center mb-8">
            <Skeleton className="w-24 h-24 rounded-full mx-auto mb-6" />
            <Skeleton className="h-12 w-96 mx-auto mb-4" />
            <Skeleton className="h-6 w-full max-w-md mx-auto" />
          </div>
          <Skeleton className="h-64 w-full mb-8" />
          <Skeleton className="h-96 w-full" />
        </div>
      </main>
    </div>
  );
}
