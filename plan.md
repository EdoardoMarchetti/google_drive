# Piano di Sviluppo - App Streamlit Google Drive

## Obiettivi
- App Streamlit semplice per accedere, creare e modificare file su Google Drive
- Funzionamento sia in locale che su Streamlit Cloud Community
- Autenticazione modulare e riutilizzabile (stile plugin)
- Supporto per file pubblici e privati

## Architettura

### Struttura Progetto
```
google_drive/
├── app.py                 # App Streamlit principale
├── auth/
│   └── google_auth.py     # Modulo autenticazione (modulare/riutilizzabile)
├── drive/
│   └── drive_ops.py       # Operazioni su Google Drive
├── requirements.txt       # Dipendenze Python
├── .streamlit/
│   └── config.toml        # Configurazione Streamlit
├── plan.md                # Questo file
├── Configurazione GCP.md  # Guida configurazione GCP
└── README.md              # Documentazione utente
```

## Passaggi di Implementazione

### 1. Setup Progetto Base
- [x] Creare struttura directory
- [ ] Creare `requirements.txt` con dipendenze:
  - streamlit
  - google-auth
  - google-auth-oauthlib
  - google-auth-httplib2
  - google-api-python-client
  - python-dotenv (per sviluppo locale)

### 2. Configurazione Google Cloud Platform
- [ ] Creare progetto GCP
- [ ] Abilitare Google Drive API
- [ ] Creare credenziali OAuth 2.0
- [ ] Configurare redirect URIs (locale e Streamlit Cloud)
- [ ] Documentare tutto in `Configurazione GCP.md`

### 3. Modulo Autenticazione (Modulare)
- [ ] Creare `auth/google_auth.py`:
  - Funzione per ottenere credenziali (riutilizzabile)
  - Gestione token (cache locale e Streamlit secrets)
  - Supporto per ambiente locale e cloud
  - Funzione helper per ottenere service object

### 4. Operazioni Google Drive
- [ ] Creare `drive/drive_ops.py`:
  - Listare file/cartelle
  - Creare file (testo, documenti)
  - Modificare file esistenti
  - Supporto per file pubblici e privati
  - Gestione permessi

### 5. App Streamlit
- [ ] Creare `app.py`:
  - UI semplice e pulita
  - Sezione autenticazione
  - Sezione listare file
  - Sezione creare file
  - Sezione modificare file
  - Gestione errori user-friendly

### 6. Configurazione Streamlit Cloud
- [ ] Documentare setup secrets in Streamlit Cloud
- [ ] Configurare redirect URI per produzione
- [ ] Testare deploy su Streamlit Cloud

### 7. Documentazione
- [ ] README.md con:
  - Installazione
  - Configurazione iniziale
  - Uso dell'app
  - Come riutilizzare il modulo auth in altri progetti

## Dettagli Tecnici

### Autenticazione OAuth 2.0
- Usare `google-auth-oauthlib` per OAuth flow
- Token salvati in cache locale (file) per sviluppo
- Token salvati in Streamlit secrets per produzione
- Scope: `https://www.googleapis.com/auth/drive`

### Google Drive API
- Usare `google-api-python-client`
- Operazioni supportate:
  - `files().list()` - Listare file
  - `files().create()` - Creare file
  - `files().update()` - Modificare file
  - `files().get()` - Ottenere metadati file

### Gestione File
- Supporto per Google Docs, Sheets, Slides (tramite export)
- Supporto per file binari (upload/download)
- Gestione permessi (pubblico/privato)

## Considerazioni per Streamlit Cloud
- Usare Streamlit secrets per credenziali OAuth
- Redirect URI deve essere configurato in GCP Console
- Token cache deve essere gestita in modo stateless o tramite secrets

## Note di Sviluppo
- Mantenere codice semplice e ben documentato
- Modulo auth deve essere facilmente riutilizzabile
- Gestire errori in modo user-friendly
- Testare sia in locale che su Streamlit Cloud

