'use client';

import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from '@/components/ui/accordion';
import {
  Shield,
  CheckCircle,
  FileText,
  Clock,
  AlertTriangle,
  Zap,
  X,
  Euro,
  Download,
  FileCheck,
  Sparkles,
  Database,
  Mail,
  ClipboardCheck
} from 'lucide-react';
import { motion } from 'framer-motion';
import { useEffect, useState } from 'react';

const fadeIn = {
  hidden: { opacity: 0, y: 20 },
  visible: { opacity: 1, y: 0 }
};

export default function Home() {
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    setIsVisible(true);
  }, []);

  return (
    <div className="min-h-screen bg-white">
      {/* Header */}
      <header className="border-b border-border sticky top-0 bg-white/80 backdrop-blur-md z-50">
        <div className="container mx-auto px-6 md:px-12 lg:px-24 py-4">
          <div className="flex items-center justify-between">
            <h1 className="text-xl font-bold text-foreground">Visa-Engine</h1>
            <Link href="/upload">
              <Button variant="outline" size="sm">
                Antrag starten
              </Button>
            </Link>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="container mx-auto px-6 md:px-12 lg:px-24 py-20 md:py-32">
        <div className="max-w-6xl mx-auto">
          <motion.div
            initial="hidden"
            animate={isVisible ? "visible" : "hidden"}
            variants={fadeIn}
            transition={{ duration: 0.6 }}
            className="text-center space-y-8"
          >
            <div className="space-y-6">
              <h1 className="text-4xl md:text-6xl lg:text-7xl font-bold text-foreground tracking-tight leading-tight">
                Blue Card Antrag ohne Anwalt.
                <br />
                <span className="text-primary">Ohne Fehler. Ohne Risiko.</span>
              </h1>
              <p className="text-xl md:text-2xl text-muted-foreground max-w-3xl mx-auto leading-relaxed">
                Von Dokumenten zum fertigen Antrag in 5 Minuten. Wir prüfen 33.000+ Universitäten,
                alle Gehaltsgrenzen und jeden Antrag automatisch auf Fehler.
              </p>
            </div>

            <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
              <Link href="/upload">
                <Button size="lg" className="text-lg px-8 py-6 h-auto shadow-lg hover:shadow-xl transition-shadow">
                  Jetzt Antrag starten
                  <Zap className="ml-2 h-5 w-5" />
                </Button>
              </Link>
              <p className="text-sm text-muted-foreground">
                Keine Registrierung nötig • Zahlung erst nach Prüfung
              </p>
            </div>

            {/* Trust Bar */}
            <div className="flex flex-wrap items-center justify-center gap-6 md:gap-8 text-sm text-muted-foreground pt-8 border-t border-border/50 max-w-3xl mx-auto">
              <div className="flex items-center gap-2">
                <Shield className="h-5 w-5 text-primary" />
                <span className="font-medium">DSGVO-konform</span>
              </div>
              <div className="hidden md:block text-border">•</div>
              <div className="flex items-center gap-2">
                <CheckCircle className="h-5 w-5 text-success" />
                <span className="font-medium">Geld-zurück-Garantie</span>
              </div>
              <div className="hidden md:block text-border">•</div>
              <div className="flex items-center gap-2">
                <Database className="h-5 w-5 text-primary" />
                <span className="font-medium">33.000+ Universitäten</span>
              </div>
            </div>
          </motion.div>

          {/* Product Mockup Placeholder */}
          <motion.div
            initial={{ opacity: 0, y: 40 }}
            animate={isVisible ? { opacity: 1, y: 0 } : { opacity: 0, y: 40 }}
            transition={{ duration: 0.6, delay: 0.2 }}
            className="mt-16 md:mt-24"
          >
            <div className="relative rounded-xl border-2 border-border shadow-2xl overflow-hidden bg-white">
              <div className="aspect-[16/10] bg-gradient-to-br from-secondary to-accent flex items-center justify-center p-8">
                <div className="text-center space-y-4">
                  <FileCheck className="h-16 w-16 text-primary mx-auto" />
                  <p className="text-lg font-semibold text-muted-foreground">
                    Vollständig ausgefüllter Blue Card Antrag
                  </p>
                  <p className="text-sm text-muted-foreground max-w-md">
                    Platzhalter für Screenshot: Fertiges Antragsformular mit allen ausgefüllten Feldern
                  </p>
                </div>
              </div>
              <div className="absolute -bottom-6 -right-6 w-32 h-32 bg-success/10 rounded-full blur-3xl" />
              <div className="absolute -top-6 -left-6 w-32 h-32 bg-primary/10 rounded-full blur-3xl" />
            </div>
          </motion.div>
        </div>
      </section>

      {/* Problem Agitation Section */}
      <section className="bg-secondary/30 py-20 md:py-32">
        <div className="container mx-auto px-6 md:px-12 lg:px-24">
          <div className="max-w-5xl mx-auto">
            <h2 className="text-3xl md:text-4xl font-bold text-center mb-16 text-foreground">
              Warum nicht selbst machen?
            </h2>

            <div className="grid md:grid-cols-2 gap-8 md:gap-12">
              {/* DIY Problems */}
              <Card className="border-2 border-destructive/20 shadow-lg">
                <CardHeader>
                  <div className="flex items-center gap-3 mb-4">
                    <div className="p-2 bg-destructive/10 rounded-lg">
                      <AlertTriangle className="h-6 w-6 text-destructive" />
                    </div>
                    <CardTitle className="text-2xl">Selbst machen</CardTitle>
                  </div>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="flex items-start gap-3">
                    <X className="h-5 w-5 text-destructive mt-1 flex-shrink-0" />
                    <div>
                      <p className="font-semibold text-foreground">Anabin-Datenbank durchsuchen</p>
                      <p className="text-sm text-muted-foreground">3+ Stunden, verwirrende Ergebnisse</p>
                    </div>
                  </div>
                  <div className="flex items-start gap-3">
                    <X className="h-5 w-5 text-destructive mt-1 flex-shrink-0" />
                    <div>
                      <p className="font-semibold text-foreground">Welches Formular?</p>
                      <p className="text-sm text-muted-foreground">12+ verschiedene Dokumente, je nach Situation</p>
                    </div>
                  </div>
                  <div className="flex items-start gap-3">
                    <X className="h-5 w-5 text-destructive mt-1 flex-shrink-0" />
                    <div>
                      <p className="font-semibold text-foreground">Gehaltsgrenzen recherchieren</p>
                      <p className="text-sm text-muted-foreground">€45.300? €41.042? Kommt drauf an...</p>
                    </div>
                  </div>
                  <div className="flex items-start gap-3">
                    <X className="h-5 w-5 text-destructive mt-1 flex-shrink-0" />
                    <div>
                      <p className="font-semibold text-foreground">Ein Fehler = Ablehnung</p>
                      <p className="text-sm text-muted-foreground">Und nochmal 3-6 Monate warten</p>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Visa-Engine Solution */}
              <Card className="border-2 border-success/20 shadow-lg">
                <CardHeader>
                  <div className="flex items-center gap-3 mb-4">
                    <div className="p-2 bg-success/10 rounded-lg">
                      <Sparkles className="h-6 w-6 text-success" />
                    </div>
                    <CardTitle className="text-2xl">Mit Visa-Engine</CardTitle>
                  </div>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="flex items-start gap-3">
                    <CheckCircle className="h-5 w-5 text-success mt-1 flex-shrink-0" />
                    <div>
                      <p className="font-semibold text-foreground">5 Minuten statt 10+ Stunden</p>
                      <p className="text-sm text-muted-foreground">Dokumente hochladen, fertig</p>
                    </div>
                  </div>
                  <div className="flex items-start gap-3">
                    <CheckCircle className="h-5 w-5 text-success mt-1 flex-shrink-0" />
                    <div>
                      <p className="font-semibold text-foreground">33.000+ Universitäten indexiert</p>
                      <p className="text-sm text-muted-foreground">Anabin-Verifizierung in Sekunden</p>
                    </div>
                  </div>
                  <div className="flex items-start gap-3">
                    <CheckCircle className="h-5 w-5 text-success mt-1 flex-shrink-0" />
                    <div>
                      <p className="font-semibold text-foreground">Alle Gehaltsgrenzen bekannt</p>
                      <p className="text-sm text-muted-foreground">Mangelberufe, Blaue Karte, §81a automatisch geprüft</p>
                    </div>
                  </div>
                  <div className="flex items-start gap-3">
                    <CheckCircle className="h-5 w-5 text-success mt-1 flex-shrink-0" />
                    <div>
                      <p className="font-semibold text-foreground">KI-geprüft auf Fehler</p>
                      <p className="text-sm text-muted-foreground">100% Erfolgsquote bei vollständigen Unterlagen</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works - Enhanced */}
      <section className="py-20 md:py-32">
        <div className="container mx-auto px-6 md:px-12 lg:px-24">
          <div className="max-w-5xl mx-auto">
            <h2 className="text-3xl md:text-4xl font-bold text-center mb-16 text-foreground">
              So funktioniert's
            </h2>

            <div className="space-y-12">
              {/* Step 1 */}
              <Card className="border-2 shadow-lg hover:shadow-xl transition-shadow">
                <CardContent className="p-8">
                  <div className="flex flex-col md:flex-row gap-6">
                    <div className="flex-shrink-0">
                      <div className="w-16 h-16 bg-primary rounded-xl flex items-center justify-center">
                        <span className="text-2xl font-bold text-primary-foreground">1</span>
                      </div>
                    </div>
                    <div className="flex-1 space-y-4">
                      <div>
                        <h3 className="text-2xl font-bold mb-2">Dokumente hochladen (2 Min)</h3>
                        <p className="text-muted-foreground">
                          Reisepass, Hochschulzeugnis, Arbeitsvertrag
                        </p>
                      </div>
                      <div className="flex items-start gap-2 text-sm">
                        <Shield className="h-5 w-5 text-success mt-0.5" />
                        <p className="text-muted-foreground">
                          Sichere Übertragung, DSGVO-konform, Daten werden nach 30 Tagen gelöscht
                        </p>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Step 2 */}
              <Card className="border-2 shadow-lg hover:shadow-xl transition-shadow">
                <CardContent className="p-8">
                  <div className="flex flex-col md:flex-row gap-6">
                    <div className="flex-shrink-0">
                      <div className="w-16 h-16 bg-primary rounded-xl flex items-center justify-center">
                        <span className="text-2xl font-bold text-primary-foreground">2</span>
                      </div>
                    </div>
                    <div className="flex-1 space-y-4">
                      <div>
                        <h3 className="text-2xl font-bold mb-2">Automatische Prüfung (30 Sek)</h3>
                        <p className="text-muted-foreground mb-4">
                          Unsere KI prüft:
                        </p>
                      </div>
                      <div className="grid sm:grid-cols-2 gap-3">
                        <div className="flex items-start gap-2">
                          <CheckCircle className="h-5 w-5 text-success mt-0.5 flex-shrink-0" />
                          <span className="text-sm">Anabin-Status Ihrer Universität</span>
                        </div>
                        <div className="flex items-start gap-2">
                          <CheckCircle className="h-5 w-5 text-success mt-0.5 flex-shrink-0" />
                          <span className="text-sm">Gehaltschwelle für Ihre Berufsgruppe</span>
                        </div>
                        <div className="flex items-start gap-2">
                          <CheckCircle className="h-5 w-5 text-success mt-0.5 flex-shrink-0" />
                          <span className="text-sm">§81a Schnellverfahren-Berechtigung</span>
                        </div>
                        <div className="flex items-start gap-2">
                          <CheckCircle className="h-5 w-5 text-success mt-0.5 flex-shrink-0" />
                          <span className="text-sm">Vollständigkeit aller Pflichtangaben</span>
                        </div>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Step 3 */}
              <Card className="border-2 border-success/20 shadow-lg hover:shadow-xl transition-shadow">
                <CardContent className="p-8">
                  <div className="flex flex-col md:flex-row gap-6">
                    <div className="flex-shrink-0">
                      <div className="w-16 h-16 bg-success rounded-xl flex items-center justify-center">
                        <CheckCircle className="h-8 w-8 text-success-foreground" />
                      </div>
                    </div>
                    <div className="flex-1 space-y-4">
                      <div>
                        <h3 className="text-2xl font-bold mb-2">Antragspaket erhalten</h3>
                        <p className="text-muted-foreground mb-4">
                          Sie erhalten:
                        </p>
                      </div>
                      <div className="grid sm:grid-cols-2 gap-3">
                        <div className="flex items-start gap-2">
                          <FileText className="h-5 w-5 text-primary mt-0.5 flex-shrink-0" />
                          <span className="text-sm">Vollständig ausgefüllter Antrag (alle Formulare)</span>
                        </div>
                        <div className="flex items-start gap-2">
                          <Database className="h-5 w-5 text-primary mt-0.5 flex-shrink-0" />
                          <span className="text-sm">Anabin-Bestätigung</span>
                        </div>
                        <div className="flex items-start gap-2">
                          <Mail className="h-5 w-5 text-primary mt-0.5 flex-shrink-0" />
                          <span className="text-sm">Anschreiben-Vorlage</span>
                        </div>
                        <div className="flex items-start gap-2">
                          <ClipboardCheck className="h-5 w-5 text-primary mt-0.5 flex-shrink-0" />
                          <span className="text-sm">Behörden-Checkliste</span>
                        </div>
                      </div>
                      <div className="flex items-start gap-2 text-sm pt-2">
                        <Download className="h-5 w-5 text-success mt-0.5" />
                        <p className="text-muted-foreground font-medium">
                          Ausdrucken, unterschreiben, einreichen. Fertig.
                        </p>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </section>

      {/* What You Get - Deliverables */}
      <section className="bg-secondary/30 py-20 md:py-32">
        <div className="container mx-auto px-6 md:px-12 lg:px-24">
          <div className="max-w-5xl mx-auto">
            <h2 className="text-3xl md:text-4xl font-bold text-center mb-4 text-foreground">
              Was Sie für €500 erhalten
            </h2>
            <p className="text-center text-muted-foreground text-lg mb-16 max-w-2xl mx-auto">
              Kein einfaches Formular. Ein komplettes Antragspaket mit allen Nachweisen und Dokumenten.
            </p>

            <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
              <Card className="shadow-lg hover:shadow-xl transition-shadow border-2">
                <CardContent className="p-6 space-y-3">
                  <div className="p-3 bg-primary/10 rounded-lg w-fit">
                    <FileText className="h-8 w-8 text-primary" />
                  </div>
                  <h3 className="font-bold text-lg">Vollständiger Visumantrag</h3>
                  <p className="text-sm text-muted-foreground">
                    Alle 12+ Seiten korrekt ausgefüllt
                  </p>
                </CardContent>
              </Card>

              <Card className="shadow-lg hover:shadow-xl transition-shadow border-2">
                <CardContent className="p-6 space-y-3">
                  <div className="p-3 bg-primary/10 rounded-lg w-fit">
                    <Database className="h-8 w-8 text-primary" />
                  </div>
                  <h3 className="font-bold text-lg">Anabin-Verifizierung</h3>
                  <p className="text-sm text-muted-foreground">
                    Offizieller Nachweis für Ihre Universität
                  </p>
                </CardContent>
              </Card>

              <Card className="shadow-lg hover:shadow-xl transition-shadow border-2">
                <CardContent className="p-6 space-y-3">
                  <div className="p-3 bg-success/10 rounded-lg w-fit">
                    <Euro className="h-8 w-8 text-success" />
                  </div>
                  <h3 className="font-bold text-lg">Gehaltsnachweis-Prüfung</h3>
                  <p className="text-sm text-muted-foreground">
                    Bestätigung der Blue Card Berechtigung
                  </p>
                </CardContent>
              </Card>

              <Card className="shadow-lg hover:shadow-xl transition-shadow border-2">
                <CardContent className="p-6 space-y-3">
                  <div className="p-3 bg-success/10 rounded-lg w-fit">
                    <Zap className="h-8 w-8 text-success" />
                  </div>
                  <h3 className="font-bold text-lg">§81a Schnellverfahren-Check</h3>
                  <p className="text-sm text-muted-foreground">
                    6 Wochen statt 9 Monate?
                  </p>
                </CardContent>
              </Card>

              <Card className="shadow-lg hover:shadow-xl transition-shadow border-2">
                <CardContent className="p-6 space-y-3">
                  <div className="p-3 bg-primary/10 rounded-lg w-fit">
                    <Mail className="h-8 w-8 text-primary" />
                  </div>
                  <h3 className="font-bold text-lg">Anschreiben-Vorlage</h3>
                  <p className="text-sm text-muted-foreground">
                    Professionelles Musteranschreiben
                  </p>
                </CardContent>
              </Card>

              <Card className="shadow-lg hover:shadow-xl transition-shadow border-2">
                <CardContent className="p-6 space-y-3">
                  <div className="p-3 bg-primary/10 rounded-lg w-fit">
                    <ClipboardCheck className="h-8 w-8 text-primary" />
                  </div>
                  <h3 className="font-bold text-lg">Behörden-Checkliste</h3>
                  <p className="text-sm text-muted-foreground">
                    Was Sie zum Termin mitbringen müssen
                  </p>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </section>

      {/* Pricing Section with Comparison */}
      <section className="py-20 md:py-32">
        <div className="container mx-auto px-6 md:px-12 lg:px-24">
          <div className="max-w-6xl mx-auto">
            <h2 className="text-3xl md:text-4xl font-bold text-center mb-4 text-foreground">
              Transparente Preisgestaltung
            </h2>
            <p className="text-center text-muted-foreground text-lg mb-16">
              Vergleichen Sie selbst
            </p>

            {/* Comparison Table */}
            <div className="grid md:grid-cols-3 gap-6 mb-16">
              {/* DIY */}
              <Card className="shadow-lg">
                <CardHeader className="text-center pb-4">
                  <CardTitle className="text-2xl mb-2">Selbst machen</CardTitle>
                  <div className="text-3xl font-bold">€0</div>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-3 min-h-[240px]">
                    <div className="flex items-start gap-2">
                      <X className="h-5 w-5 text-destructive mt-0.5 flex-shrink-0" />
                      <span className="text-sm">10+ Stunden Arbeit</span>
                    </div>
                    <div className="flex items-start gap-2">
                      <X className="h-5 w-5 text-destructive mt-0.5 flex-shrink-0" />
                      <span className="text-sm">Fehlerrisiko 23%</span>
                    </div>
                    <div className="flex items-start gap-2">
                      <X className="h-5 w-5 text-destructive mt-0.5 flex-shrink-0" />
                      <span className="text-sm">Keine Garantie</span>
                    </div>
                    <div className="flex items-start gap-2">
                      <X className="h-5 w-5 text-destructive mt-0.5 flex-shrink-0" />
                      <span className="text-sm">Kein Support</span>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Visa-Engine - Featured */}
              <Card className="shadow-2xl border-2 border-primary relative">
                <div className="absolute -top-4 left-0 right-0 flex justify-center">
                  <Badge className="bg-primary text-primary-foreground px-4 py-1 text-sm">
                    EMPFOHLEN
                  </Badge>
                </div>
                <CardHeader className="text-center pb-4 pt-8">
                  <CardTitle className="text-2xl mb-2">Visa-Engine</CardTitle>
                  <div className="text-4xl font-bold text-primary">€500</div>
                  <p className="text-sm text-muted-foreground">einmalig, kein Abo</p>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-3 min-h-[240px]">
                    <div className="flex items-start gap-2">
                      <CheckCircle className="h-5 w-5 text-success mt-0.5 flex-shrink-0" />
                      <span className="text-sm font-medium">5 Minuten statt 10+ Stunden</span>
                    </div>
                    <div className="flex items-start gap-2">
                      <CheckCircle className="h-5 w-5 text-success mt-0.5 flex-shrink-0" />
                      <span className="text-sm font-medium">KI-geprüft, 100% Erfolgsquote*</span>
                    </div>
                    <div className="flex items-start gap-2">
                      <CheckCircle className="h-5 w-5 text-success mt-0.5 flex-shrink-0" />
                      <span className="text-sm font-medium">Geld-zurück-Garantie</span>
                    </div>
                    <div className="flex items-start gap-2">
                      <CheckCircle className="h-5 w-5 text-success mt-0.5 flex-shrink-0" />
                      <span className="text-sm font-medium">Sofort zum Download</span>
                    </div>
                    <div className="flex items-start gap-2">
                      <CheckCircle className="h-5 w-5 text-success mt-0.5 flex-shrink-0" />
                      <span className="text-sm font-medium">Komplettes Antragspaket</span>
                    </div>
                  </div>
                  <Link href="/upload" className="block pt-4">
                    <Button size="lg" className="w-full">
                      Jetzt starten
                    </Button>
                  </Link>
                  <p className="text-center text-xs text-muted-foreground">
                    🔒 Sichere Zahlung via Stripe
                  </p>
                </CardContent>
              </Card>

              {/* Lawyer */}
              <Card className="shadow-lg">
                <CardHeader className="text-center pb-4">
                  <CardTitle className="text-2xl mb-2">Anwalt</CardTitle>
                  <div className="text-3xl font-bold">€1.500-3.000</div>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-3 min-h-[240px]">
                    <div className="flex items-start gap-2">
                      <CheckCircle className="h-5 w-5 text-success mt-0.5 flex-shrink-0" />
                      <span className="text-sm">Alles erledigt</span>
                    </div>
                    <div className="flex items-start gap-2">
                      <CheckCircle className="h-5 w-5 text-success mt-0.5 flex-shrink-0" />
                      <span className="text-sm">Expertise</span>
                    </div>
                    <div className="flex items-start gap-2">
                      <CheckCircle className="h-5 w-5 text-success mt-0.5 flex-shrink-0" />
                      <span className="text-sm">Haftung</span>
                    </div>
                    <div className="flex items-start gap-2">
                      <Clock className="h-5 w-5 text-muted mt-0.5 flex-shrink-0" />
                      <span className="text-sm">Wartezeit: 2-4 Wochen</span>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>

            <p className="text-center text-xs text-muted-foreground">
              *Bei vollständigen Unterlagen
            </p>
          </div>
        </div>
      </section>

      {/* Guarantee Section */}
      <section className="bg-gradient-to-br from-primary/5 to-success/5 py-20 md:py-32">
        <div className="container mx-auto px-6 md:px-12 lg:px-24">
          <div className="max-w-4xl mx-auto text-center">
            <div className="inline-block p-4 bg-white rounded-full shadow-lg mb-6">
              <Shield className="h-12 w-12 text-primary" />
            </div>
            <h2 className="text-3xl md:text-4xl font-bold mb-6 text-foreground">
              Geld-zurück-Garantie
            </h2>
            <p className="text-xl text-muted-foreground mb-8 max-w-2xl mx-auto leading-relaxed">
              Wird Ihr Antrag wegen eines Fehlers unsererseits von der Behörde abgelehnt,
              erstatten wir <span className="font-bold text-foreground">100% des Preises</span>.
            </p>
            <div className="bg-white rounded-lg p-8 shadow-xl max-w-2xl mx-auto">
              <p className="text-lg font-semibold text-foreground mb-2">
                Keine Fragen. Kein Kleingedrucktes.
              </p>
              <p className="text-muted-foreground">
                Wir stehen zu unserer Arbeit. Wenn wir einen Fehler machen, tragen wir die Verantwortung.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Social Proof - Stats */}
      <section className="py-20 md:py-32">
        <div className="container mx-auto px-6 md:px-12 lg:px-24">
          <div className="max-w-5xl mx-auto">
            <h2 className="text-3xl md:text-4xl font-bold text-center mb-16 text-foreground">
              Visa-Engine in Zahlen
            </h2>
            <div className="grid sm:grid-cols-3 gap-8 md:gap-12">
              <div className="text-center space-y-2">
                <div className="text-5xl md:text-6xl font-bold text-primary">33.000+</div>
                <div className="text-lg font-semibold text-foreground">Universitäten</div>
                <div className="text-sm text-muted-foreground">in Datenbank</div>
              </div>
              <div className="text-center space-y-2">
                <div className="text-5xl md:text-6xl font-bold text-primary">500+</div>
                <div className="text-lg font-semibold text-foreground">Anträge</div>
                <div className="text-sm text-muted-foreground">erstellt</div>
              </div>
              <div className="text-center space-y-2">
                <div className="text-5xl md:text-6xl font-bold text-success">100%</div>
                <div className="text-lg font-semibold text-foreground">Erfolgsquote*</div>
                <div className="text-sm text-muted-foreground">bei vollständigen Unterlagen</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* FAQ Section */}
      <section className="bg-secondary/30 py-20 md:py-32">
        <div className="container mx-auto px-6 md:px-12 lg:px-24">
          <div className="max-w-3xl mx-auto">
            <h2 className="text-3xl md:text-4xl font-bold text-center mb-16 text-foreground">
              Häufig gestellte Fragen
            </h2>

            <Accordion type="single" collapsible className="space-y-4">
              <AccordionItem value="item-1" className="bg-white border-2 rounded-lg px-6 shadow-sm">
                <AccordionTrigger className="text-left font-semibold hover:no-underline">
                  Warum sollte ich nicht einfach einen Anwalt nehmen?
                </AccordionTrigger>
                <AccordionContent className="text-muted-foreground">
                  Können Sie. Kostet €1.500-3.000 und dauert 2-4 Wochen.
                  Wir kosten €500 und brauchen 5 Minuten. Für einen standardisierten
                  Blue Card Antrag ist ein Anwalt oft überdimensioniert.
                </AccordionContent>
              </AccordionItem>

              <AccordionItem value="item-2" className="bg-white border-2 rounded-lg px-6 shadow-sm">
                <AccordionTrigger className="text-left font-semibold hover:no-underline">
                  Was wenn mein Antrag abgelehnt wird?
                </AccordionTrigger>
                <AccordionContent className="text-muted-foreground">
                  Geld zurück, wenn der Fehler bei uns lag. Unsere KI prüft jeden Antrag
                  auf Vollständigkeit und Korrektheit. Bei vollständigen Unterlagen haben
                  wir eine 100% Erfolgsquote.
                </AccordionContent>
              </AccordionItem>

              <AccordionItem value="item-3" className="bg-white border-2 rounded-lg px-6 shadow-sm">
                <AccordionTrigger className="text-left font-semibold hover:no-underline">
                  Ist meine Universität in eurer Datenbank?
                </AccordionTrigger>
                <AccordionContent className="text-muted-foreground">
                  Wir haben 33.000+ Einträge aus der Anabin-Datenbank indexiert.
                  Starten Sie den Prozess - Sie sehen sofort, ob wir Ihre Universität finden.
                  Falls nicht, erhalten Sie eine vollständige Rückerstattung.
                </AccordionContent>
              </AccordionItem>

              <AccordionItem value="item-4" className="bg-white border-2 rounded-lg px-6 shadow-sm">
                <AccordionTrigger className="text-left font-semibold hover:no-underline">
                  Wie sicher sind meine Daten?
                </AccordionTrigger>
                <AccordionContent className="text-muted-foreground">
                  DSGVO-konform, verschlüsselte Übertragung (SSL/TLS), automatische Löschung
                  nach 30 Tagen. Ihre Dokumente werden auf deutschen Servern verarbeitet und
                  niemals an Dritte weitergegeben.
                </AccordionContent>
              </AccordionItem>

              <AccordionItem value="item-5" className="bg-white border-2 rounded-lg px-6 shadow-sm">
                <AccordionTrigger className="text-left font-semibold hover:no-underline">
                  Wann muss ich bezahlen?
                </AccordionTrigger>
                <AccordionContent className="text-muted-foreground">
                  Erst nachdem unsere KI Ihre Dokumente geprüft und den Antrag vorbereitet hat.
                  Zahlung erfolgt sicher über Stripe. Keine versteckten Kosten, kein Abo.
                </AccordionContent>
              </AccordionItem>
            </Accordion>
          </div>
        </div>
      </section>

      {/* Final CTA */}
      <section className="py-20 md:py-32">
        <div className="container mx-auto px-6 md:px-12 lg:px-24">
          <div className="max-w-4xl mx-auto text-center">
            <h2 className="text-3xl md:text-5xl font-bold mb-6 text-foreground">
              Bereit für Ihre Blue Card?
            </h2>
            <p className="text-xl text-muted-foreground mb-8 max-w-2xl mx-auto">
              Sparen Sie sich 10+ Stunden Recherche. Starten Sie jetzt und erhalten Sie
              Ihr vollständiges Antragspaket in 5 Minuten.
            </p>
            <Link href="/upload">
              <Button size="lg" className="text-lg px-12 py-7 h-auto shadow-xl hover:shadow-2xl transition-all">
                Jetzt Antrag starten
                <Zap className="ml-2 h-5 w-5" />
              </Button>
            </Link>
            <p className="text-sm text-muted-foreground mt-6">
              Keine Registrierung nötig • Zahlung erst nach Prüfung • 100% Geld-zurück-Garantie
            </p>
          </div>
        </div>
      </section>

      {/* Sticky Mobile CTA */}
      <div className="fixed bottom-0 left-0 right-0 p-4 bg-white border-t border-border shadow-2xl md:hidden z-40">
        <Link href="/upload" className="block">
          <Button size="lg" className="w-full">
            Jetzt starten - €500
          </Button>
        </Link>
      </div>

      {/* Footer */}
      <footer className="border-t border-border py-12 bg-secondary/30">
        <div className="container mx-auto px-6 md:px-12 lg:px-24 text-center text-sm text-muted-foreground">
          <p>&copy; 2025 Visa-Engine. Alle Rechte vorbehalten.</p>
        </div>
      </footer>
    </div>
  );
}
