# AI Podcast Creator

Eine vollständige Anwendung zur automatischen Erstellung von AI-Podcasts aus YouTube-Inhalten. Die App scrapt YouTube-Kanäle, extrahiert Themen, generiert Dialoge zwischen AI-Personas und synthetisiert Audio für fertige Podcast-Episoden.

## 🚀 Features

- **Content Scraping**: Automatisches Scraping von 24+ AI/Tech YouTube-Kanälen
- **Topic Extraction**: KI-basierte Extraktion und Bewertung von Themen
- **Dialogue Generation**: Automatische Generierung von Gesprächen zwischen zwei AI-Personas
- **Audio Synthesis**: Text-to-Speech Konvertierung mit verschiedenen Stimmen
- **Web Interface**: Moderne React-basierte Benutzeroberfläche
- **REST API**: Vollständige API für alle Funktionen

## 🏗️ Architektur

```
ai_podcast_app/
├── backend/                 # Flask Backend
│   ├── src/
│   │   ├── models/         # Datenbank-Modelle
│   │   ├── routes/         # API-Endpunkte
│   │   ├── services/       # Business Logic
│   │   └── static/         # Frontend Build
│   └── requirements.txt
├── frontend/               # React Frontend
│   ├── src/
│   │   ├── components/     # UI-Komponenten
│   │   └── App.jsx        # Haupt-App
│   └── dist/              # Build-Ausgabe
└── test_integration.py    # Integrationstests
```

## 📋 Voraussetzungen

- Python 3.11+
- Node.js 20+
- pnpm
- espeak (für Text-to-Speech)
- sox (für Audio-Verarbeitung)

## 🛠️ Installation

### 1. Repository klonen
```bash
git clone <repository-url>
cd ai_podcast_app
```

### 2. Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# oder
venv\\Scripts\\activate   # Windows

pip install -r requirements.txt
```

### 3. Frontend Setup
```bash
cd frontend
pnpm install
pnpm run build
```

### 4. Frontend in Backend kopieren
```bash
cp -r frontend/dist/* backend/src/static/
```

### 5. System-Abhängigkeiten installieren (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install -y espeak espeak-data sox
```

## 🚀 Verwendung

### Backend starten
```bash
cd backend
source venv/bin/activate
python src/main.py
```

Das Backend läuft auf `http://localhost:5000`

### Frontend Development (optional)
```bash
cd frontend
pnpm run dev --host
```

Das Frontend läuft auf `http://localhost:5173`

### Vollständige Anwendung
Nach dem Build ist die komplette Anwendung unter `http://localhost:5000` verfügbar.

## 🔧 Konfiguration

### Umgebungsvariablen
```bash
# Optional: YouTube Data API Key
export YOUTUBE_API_KEY="your_youtube_api_key"

# Optional: OpenAI API Key für Dialogue Generation
export OPENAI_API_KEY="your_openai_api_key"
```

### Überwachte YouTube-Kanäle
Die App überwacht automatisch 24 AI/Tech-Kanäle:
- AI Explained
- Skill Leap AI
- Two Minute Papers
- DeepLearning.AI
- Andrej Karpathy
- und 19 weitere...

## 📡 API-Endpunkte

### Content Management
- `GET /api/content` - Alle Inhalte abrufen
- `POST /api/content` - Neuen Inhalt erstellen
- `GET /api/content/{id}` - Spezifischen Inhalt abrufen

### Topic Management
- `GET /api/topics` - Alle Themen abrufen
- `GET /api/topics/top` - Top-Themen abrufen
- `POST /api/topics` - Neues Thema erstellen

### Scraping
- `GET /api/scraper/status` - Scraper-Status
- `GET /api/scraper/channels` - Überwachte Kanäle
- `POST /api/scraper/full-pipeline` - Vollständige Pipeline ausführen

### Dialogue Generation
- `POST /api/generate/dialogue` - Dialog für Thema generieren
- `POST /api/generate/dialogue/auto` - Automatische Tages-Dialog-Generierung
- `GET /api/generate/personas` - Persona-Informationen

### Audio Synthesis
- `POST /api/audio/synthesize` - Dialog zu Audio konvertieren
- `GET /api/audio/voices` - Verfügbare Stimmen
- `POST /api/audio/test-synthesis` - Audio-Test

### Podcast Management
- `GET /api/podcasts` - Alle Podcasts
- `GET /api/podcasts/recent` - Aktuelle Podcasts
- `GET /api/podcasts/{id}/download` - Podcast herunterladen

## 🎭 AI-Personas

### Alex (AI Expert)
- Rolle: KI-Experte
- Eigenschaften: Technisches Wissen, detaillierte Erklärungen, Brancheneinblicke

### Sam (Curious Learner)
- Rolle: Neugieriger Lerner
- Eigenschaften: Stellt Fragen, macht Themen zugänglich, repräsentiert das Publikum

## 🔄 Workflow

1. **Content Scraping**: Automatisches Sammeln von YouTube-Inhalten
2. **Topic Extraction**: KI-basierte Analyse und Themenextraktion
3. **Topic Ranking**: Bewertung nach Relevanz und Trending-Score
4. **Dialogue Generation**: Erstellung von Gesprächen zwischen Personas
5. **Audio Synthesis**: Konvertierung zu Audio mit verschiedenen Stimmen
6. **Podcast Publishing**: Bereitstellung als downloadbare Audio-Datei

## 🧪 Testing

### Integrationstests ausführen
```bash
python test_integration.py
```

Die Tests überprüfen:
- API-Endpunkt-Funktionalität
- Datenbank-Operationen
- Content-Management
- Topic-Extraktion
- Dialog-System
- Audio-Synthese

## 🚀 Deployment

### Lokales Deployment
Die Anwendung ist nach dem Build-Prozess deployment-bereit:
```bash
cd backend
source venv/bin/activate
python src/main.py
```

### Produktions-Deployment
Für Produktionsumgebungen:
1. Verwenden Sie einen WSGI-Server wie Gunicorn
2. Konfigurieren Sie einen Reverse-Proxy (nginx)
3. Setzen Sie Umgebungsvariablen für API-Keys
4. Konfigurieren Sie persistente Speicherung für Audio-Dateien

## 📊 Monitoring

### System-Status
- `/api/scraper/status` - Scraper-Statistiken
- `/api/audio/status` - Audio-System-Status

### Metriken
- Anzahl gescrapte Videos
- Extrahierte Themen
- Generierte Podcasts
- System-Performance

## 🔒 Sicherheit

- CORS ist für Frontend-Backend-Kommunikation aktiviert
- API-Keys werden über Umgebungsvariablen verwaltet
- Keine sensiblen Daten in der Versionskontrolle

## 🐛 Troubleshooting

### Häufige Probleme

1. **Audio-Synthese funktioniert nicht**
   - Überprüfen Sie espeak-Installation: `espeak --version`
   - Installieren Sie sox: `sudo apt-get install sox`

2. **YouTube-Scraping schlägt fehl**
   - Setzen Sie YOUTUBE_API_KEY Umgebungsvariable
   - Überprüfen Sie Netzwerkverbindung

3. **Dialog-Generierung funktioniert nicht**
   - Setzen Sie OPENAI_API_KEY Umgebungsvariable
   - Überprüfen Sie API-Guthaben

4. **Frontend lädt nicht**
   - Überprüfen Sie, ob Build-Dateien in backend/src/static/ kopiert wurden
   - Starten Sie Backend neu

## 🤝 Beitragen

1. Fork des Repositories
2. Feature-Branch erstellen
3. Änderungen committen
4. Pull Request erstellen

## 📄 Lizenz

Dieses Projekt steht unter der MIT-Lizenz.

## 🙏 Danksagungen

- OpenAI für GPT-API
- YouTube für Content-Zugang
- Coqui für TTS-Technologie
- React und Flask Communities

## 📞 Support

Bei Fragen oder Problemen:
1. Überprüfen Sie die Troubleshooting-Sektion
2. Führen Sie Integrationstests aus
3. Erstellen Sie ein Issue im Repository

---

**AI Podcast Creator** - Automatisierte Podcast-Erstellung mit KI-Power! 🎙️🤖

