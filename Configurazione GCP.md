# Configurazione Google Cloud Platform

Questa guida descrive tutti i passaggi necessari per configurare Google Cloud Platform e ottenere le credenziali OAuth 2.0 necessarie per l'app Streamlit.

## Prerequisiti
- Account Google
- Accesso a Google Cloud Console (https://console.cloud.google.com)

## Passaggi di Configurazione

### 1. Creare un Nuovo Progetto GCP

1. Vai su [Google Cloud Console](https://console.cloud.google.com)
2. Clicca sul menu a tendina dei progetti in alto a sinistra
3. Clicca su **"Nuovo Progetto"** (o "New Project")
4. Inserisci un nome per il progetto (es: "streamlit-drive-app")
5. Clicca su **"Crea"** (o "Create")
6. Attendi che il progetto venga creato e selezionalo

### 2. Abilitare Google Drive API

1. Nel menu laterale, vai su **"API e servizi"** > **"Libreria"** (o "APIs & Services" > "Library")
2. Cerca "Google Drive API"
3. Clicca sul risultato "Google Drive API"
4. Clicca su **"Abilita"** (o "Enable")
5. Attendi che l'API venga abilitata (può richiedere alcuni secondi)

### 3. Configurare la Schermata di Consenso OAuth

1. Vai su **"API e servizi"** > **"Schermata di consenso OAuth"** (o "OAuth consent screen")
2. Seleziona **"Esterno"** (o "External") e clicca **"Crea"** (o "Create")
3. Compila i campi obbligatori:
   - **Nome app**: Inserisci un nome (es: "Streamlit Drive App")
   - **Email di supporto utente**: La tua email
   - **Email del supporto sviluppatore**: La tua email
4. Clicca su **"Salva e continua"** (o "Save and Continue")
5. Nella sezione **"Scopes"**:
   - Clicca **"Aggiungi o rimuovi scope"** (o "Add or Remove Scopes")
   - Cerca e aggiungi: `https://www.googleapis.com/auth/drive`
   - Clicca **"Aggiorna"** (o "Update")
   - Clicca **"Salva e continua"** (o "Save and Continue")
6. Nella sezione **"Utenti di test"** (o "Test users"):
   - Clicca **"Aggiungi utenti"** (o "Add Users")
   - Aggiungi il tuo indirizzo email (e altri utenti che testeranno l'app)
   - Clicca **"Salva e continua"** (o "Save and Continue")
7. Rivedi il riepilogo e clicca **"Torna al dashboard"** (o "Back to Dashboard")

### 4. Creare Credenziali OAuth 2.0

1. Vai su **"API e servizi"** > **"Credenziali"** (o "Credentials")
2. Clicca su **"Crea credenziali"** (o "Create Credentials") > **"ID client OAuth"** (o "OAuth client ID")
3. Seleziona **"Applicazione Web"** (o "Web application")
4. Inserisci un nome (es: "Streamlit Drive App Client")
5. **URI di reindirizzamento autorizzati** (o "Authorized redirect URIs"):
   
   Per sviluppo locale:
   ```
   http://localhost:8501
   ```
   
   Per Streamlit Cloud:
   ```
   https://[nome-tua-app].streamlit.app
   ```
   (Sostituisci `[nome-tua-app]` con il nome della tua app su Streamlit Cloud)
   
   **Nota**: Puoi aggiungere più URI cliccando su **"Aggiungi URI"** (o "Add URI")
   
6. Clicca su **"Crea"** (o "Create")
7. **IMPORTANTE**: Copia e salva in un posto sicuro:
   - **ID client** (Client ID)
   - **Segreto client** (Client Secret)
   
   ⚠️ **Non condividere mai queste credenziali pubblicamente!**

### 5. Preparare le Credenziali per l'App

#### Per Sviluppo Locale

1. Crea un file `.streamlit/secrets.toml` nella root del progetto (non committarlo in git!)
   - Puoi copiare da `.streamlit/secrets.toml.example` come template
2. Aggiungi le credenziali:
   ```toml
   [google]
   client_id = "il-tuo-client-id"
   client_secret = "il-tuo-client-secret"
   ```

#### Per Streamlit Cloud

1. Vai sulla tua app su [Streamlit Cloud](https://share.streamlit.io)
2. Clicca su **"Settings"** > **"Secrets"**
3. Aggiungi le credenziali in formato TOML:
   ```toml
   [google]
   client_id = "il-tuo-client-id"
   client_secret = "il-tuo-client-secret"
   ```
4. Clicca su **"Save"**

### 6. Verifica della Configurazione

Dopo aver completato tutti i passaggi, verifica che:
- ✅ Google Drive API è abilitata
- ✅ Schermata di consenso OAuth è configurata
- ✅ Credenziali OAuth 2.0 sono create
- ✅ Redirect URIs sono configurati correttamente
- ✅ Credenziali sono salvate in `.streamlit/secrets.toml` (locale) o Streamlit Secrets (cloud)

## Troubleshooting

### Errore: "redirect_uri_mismatch"
- Verifica che l'URI di redirect in GCP corrisponda esattamente all'URL dell'app
- Per Streamlit Cloud, l'URI deve essere: `https://[nome-app].streamlit.app`
- Assicurati che non ci siano spazi o caratteri extra

### Errore: "access_denied"
- Verifica che il tuo account sia nella lista "Utenti di test" nella schermata di consenso OAuth
- Se l'app è in modalità "Testing", solo gli utenti di test possono accedere

### Errore: "invalid_client"
- Verifica che Client ID e Client Secret siano corretti
- Controlla che le credenziali siano salvate correttamente in `.env` o Streamlit Secrets

## Note Importanti

- **Sicurezza**: Non committare mai il file `.streamlit/secrets.toml` o le credenziali nel repository
- **Limiti**: In modalità "Testing", l'app può avere fino a 100 utenti di test
- **Pubblicazione**: Per rendere l'app pubblica, devi richiedere la verifica in Google Cloud Console (processo più complesso)

## Riferimenti

- [Documentazione Google Drive API](https://developers.google.com/drive/api)
- [Documentazione OAuth 2.0](https://developers.google.com/identity/protocols/oauth2)
- [Streamlit Secrets](https://docs.streamlit.io/streamlit-community-cloud/deploy-your-app/secrets-management)

