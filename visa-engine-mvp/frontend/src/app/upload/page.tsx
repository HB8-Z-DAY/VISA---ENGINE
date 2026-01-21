'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { UploadZone } from '@/components/upload-zone';
import { Progress } from '@/components/ui/progress';
import { uploadDocuments, triggerExtraction } from '@/lib/api';

const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10MB

export default function UploadPage() {
  const router = useRouter();
  const [passport, setPassport] = useState<File | null>(null);
  const [diploma, setDiploma] = useState<File | null>(null);
  const [contract, setContract] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);

  const canProceed = passport && diploma && contract;

  const handleSubmit = async () => {
    if (!canProceed) return;

    setIsUploading(true);
    setError(null);
    setUploadProgress(10);

    try {
      // Step 1: Upload documents
      console.log('Starting upload...');
      const uploadResult = await uploadDocuments(passport, diploma, contract);
      console.log('Upload success:', uploadResult);
      setUploadProgress(100);

      // Store session ID
      localStorage.setItem('visa_session_id', uploadResult.session_id);

      // Step 2: Trigger extraction in background (don't wait)
      console.log('Triggering background extraction...');
      triggerExtraction(uploadResult.session_id);

      // Step 3: Redirect to review page immediately
      console.log('Redirecting to review page...');
      setTimeout(() => {
        router.push('/review');
      }, 500);
    } catch (err) {
      console.error('Upload error:', err);
      setError(
        'Dokumente konnten nicht verarbeitet werden. Bitte überprüfen Sie Ihre Dateien und versuchen Sie es erneut.'
      );
      setUploadProgress(0);
    } finally {
      // Keep button enabled during redirect
      setTimeout(() => {
        setIsUploading(false);
      }, 600);
    }
  };

  return (
    <div className="min-h-screen bg-white">
      {/* Header */}
      <header className="border-b border-border">
        <div className="container mx-auto px-6 md:px-12 lg:px-24 py-6">
          <div className="flex items-center justify-between">
            <Link href="/" className="text-2xl font-semibold text-foreground">
              Visa-Engine
            </Link>
            <div className="text-sm text-muted-foreground">Schritt 1 von 3</div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-6 md:px-12 lg:px-24 py-12">
        <div className="max-w-5xl mx-auto space-y-12">
          {/* Title */}
          <div className="space-y-2">
            <h1 className="text-4xl font-bold text-foreground">Dokumente hochladen</h1>
            <p className="text-lg text-muted-foreground">
              Laden Sie Ihre drei erforderlichen Dokumente hoch. Alle Daten werden verschlüsselt und DSGVO-konform
              verarbeitet.
            </p>
          </div>

          {/* Upload Zones */}
          <div className="grid md:grid-cols-3 gap-6">
            <UploadZone
              title="📄 Reisepass"
              description="PDF, JPG, PNG (max 10MB)"
              accept=".pdf,.jpg,.jpeg,.png,image/jpeg,image/png,application/pdf"
              maxSize={MAX_FILE_SIZE}
              onFileSelect={setPassport}
              selectedFile={passport}
            />

            <UploadZone
              title="🎓 Hochschulzeugnis"
              description="PDF, JPG, PNG (max 10MB)"
              accept=".pdf,.jpg,.jpeg,.png,image/jpeg,image/png,application/pdf"
              maxSize={MAX_FILE_SIZE}
              onFileSelect={setDiploma}
              selectedFile={diploma}
            />

            <UploadZone
              title="📋 Arbeitsvertrag"
              description="PDF, JPG, PNG (max 10MB)"
              accept=".pdf,.jpg,.jpeg,.png,image/jpeg,image/png,application/pdf"
              maxSize={MAX_FILE_SIZE}
              onFileSelect={setContract}
              selectedFile={contract}
            />
          </div>

          {/* Error Message */}
          {error && (
            <div className="bg-destructive/10 border border-destructive text-destructive px-6 py-4 rounded-lg">
              <p className="font-medium">Fehler</p>
              <p className="text-sm">{error}</p>
            </div>
          )}

          {/* Upload Progress */}
          {isUploading && (
            <div className="space-y-2">
              <div className="flex items-center justify-between text-sm">
                <span className="text-muted-foreground">Dokumente werden verarbeitet...</span>
                <span className="font-medium">{uploadProgress}%</span>
              </div>
              <Progress value={uploadProgress} className="h-2" />
            </div>
          )}

          {/* Action Button */}
          <div className="flex justify-end">
            <Button
              size="lg"
              onClick={handleSubmit}
              disabled={!canProceed || isUploading}
              className="px-8"
            >
              {isUploading ? 'Wird verarbeitet...' : 'Weiter zur Prüfung →'}
            </Button>
          </div>

          {/* Help Text */}
          <div className="bg-secondary/30 border border-border rounded-lg p-6">
            <h3 className="font-semibold text-foreground mb-2">Benötigte Dokumente</h3>
            <ul className="space-y-2 text-sm text-muted-foreground">
              <li className="flex gap-2">
                <span>•</span>
                <span>
                  <strong>Reisepass:</strong> Gültige Ausweisseite mit Foto, Name, Geburtsdatum und Passnummer
                </span>
              </li>
              <li className="flex gap-2">
                <span>•</span>
                <span>
                  <strong>Hochschulzeugnis:</strong> Abschlusszeugnis Ihrer Universität (Bachelor oder höher)
                </span>
              </li>
              <li className="flex gap-2">
                <span>•</span>
                <span>
                  <strong>Arbeitsvertrag:</strong> Unterschriebener Vertrag mit Gehalt, Position und Startdatum
                </span>
              </li>
            </ul>
          </div>
        </div>
      </main>
    </div>
  );
}
