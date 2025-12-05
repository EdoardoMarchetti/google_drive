# Google Drive Manager - App Streamlit

App Streamlit semplice per accedere, creare e modificare file su Google Drive. Supporta sia file pubblici che privati e funziona sia in locale che su Streamlit Cloud Community.

## 🚀 Caratteristiche

- ✅ Autenticazione OAuth 2.0 con Google Drive
- ✅ Listare file e cartelle
- ✅ Creare nuovi file (testo)
- ✅ Modificare file esistenti
- ✅ Gestione permessi (pubblico/privato)
- ✅ Visualizzare informazioni dettagliate sui file
- ✅ Modulo di autenticazione modulare e riutilizzabile

## 📋 Prerequisiti

- Python 3.8 o superiore
- Account Google
- Progetto Google Cloud Platform configurato (vedi [Configurazione GCP.md](./Configurazione%20GCP.md))

## 🛠️ Installazione

### 1. Clona o scarica il progetto

```bash
cd google_drive
```

### 2. Installa le dipendenze

```bash
pip install -r requirements.txt
```

### 3. Configura le credenziali OAuth

#### Per sviluppo locale:

Crea un file `.streamlit/secrets.toml` (puoi copiare da `.streamlit/secrets.toml.example`):

```toml
[google]
client_id = "il-tuo-client-id"
client_secret = "il-tuo-client-secret"
```

**⚠️ IMPORTANTE**: Non committare mai il file `secrets.toml` nel repository! È già incluso in `.gitignore`.

#### Per Streamlit Cloud:

Vai su [Streamlit Cloud](https://share.streamlit.io) > Settings > Secrets e aggiungi:

```toml
[google]
client_id = "il-tuo-client-id"
client_secret = "il-tuo-client-secret"
```

**Nota**: Per ottenere le credenziali, segui la guida in [Configurazione GCP.md](./Configurazione%20GCP.md).

## 🏃 Esecuzione

### Sviluppo Locale

```bash
streamlit run app.py
```

L'app sarà disponibile su `http://localhost:8501`

### Streamlit Cloud

1. Pusha il codice su GitHub
2. Vai su [Streamlit Cloud](https://share.streamlit.io)
3. Connetti il repository
4. Configura i Secrets (vedi sopra)
5. Deploy!

**Importante**: Assicurati di aver configurato l'URI di redirect in GCP Console per l'URL della tua app Streamlit Cloud (es: `https://nome-app.streamlit.app`)

## 📖 Uso

### Autenticazione

1. Clicca su "🔑 Connetti a Google Drive" nella sidebar
2. Segui le istruzioni per autorizzare l'app
3. Una volta autenticato, potrai usare tutte le funzionalità

### Listare File

- Vai alla tab "📋 Lista File"
- Usa la barra di ricerca per filtrare i file
- I file vengono mostrati con nome, tipo, data di modifica e stato (pubblico/privato)

### Creare File

- Vai alla tab "➕ Crea File"
- Inserisci nome e contenuto del file
- Scegli se renderlo pubblico o privato
- Clicca "💾 Crea File"

### Modificare File

- Vai alla tab "✏️ Modifica File"
- Incolla l'ID del file (lo trovi nella tab "Lista File")
- Modifica il contenuto, il nome o i permessi
- Clicca "💾 Salva Modifiche"

### Informazioni File

- Vai alla tab "ℹ️ Info File"
- Incolla l'ID del file
- Visualizza tutte le informazioni e i permessi
- Puoi anche eliminare il file da qui

## 🔌 Uso del Modulo di Autenticazione in Altri Progetti

Il modulo di autenticazione è progettato per essere facilmente riutilizzabile in altri progetti Streamlit.

### Esempio Base

```python
from auth.google_auth import get_drive_service

# Ottieni il servizio Drive (gestisce automaticamente l'autenticazione)
service = get_drive_service()

# Usa il servizio per chiamate API
results = service.files().list(pageSize=10).execute()
files = results.get('files', [])
```

### Configurazione Richiesta

1. Copia la cartella `auth/` nel tuo progetto
2. Installa le dipendenze: `google-auth`, `google-auth-oauthlib`, `google-auth-httplib2`, `google-api-python-client`
3. Configura le credenziali OAuth (vedi sezione Installazione)
4. Importa e usa `get_drive_service()`

### Funzioni Disponibili

- `get_credentials()`: Ottiene credenziali OAuth valide
- `get_drive_service()`: Ottiene servizio Google Drive API autenticato
- `get_client_config()`: Ottiene configurazione OAuth da Streamlit secrets

## 📁 Struttura Progetto

```
google_drive/
├── app.py                 # App Streamlit principale
├── auth/
│   ├── __init__.py
│   └── google_auth.py     # Modulo autenticazione (modulare/riutilizzabile)
├── drive/
│   ├── __init__.py
│   └── drive_ops.py       # Operazioni su Google Drive
├── .streamlit/
│   ├── config.toml        # Configurazione Streamlit
│   └── secrets.toml.example  # Template per secrets (copia come secrets.toml)
├── requirements.txt       # Dipendenze Python
├── .gitignore
├── plan.md                # Piano di sviluppo
├── Configurazione GCP.md  # Guida configurazione GCP
└── README.md              # Questo file
```

## 🔒 Sicurezza

- ⚠️ **Non committare mai** il file `.streamlit/secrets.toml` o le credenziali OAuth nel repository
- ⚠️ Usa Streamlit Secrets per le credenziali in produzione
- ⚠️ I token OAuth vengono salvati localmente (sviluppo) o in `/tmp` (Streamlit Cloud)

## 🐛 Troubleshooting

### Errore: "Credenziali OAuth non trovate"
- Verifica che le credenziali siano configurate in `.streamlit/secrets.toml` (locale) o Streamlit Secrets (cloud)
- Controlla che il formato TOML sia corretto: `[google]` con `client_id` e `client_secret`

### Errore: "redirect_uri_mismatch"
- Verifica che l'URI di redirect in GCP Console corrisponda esattamente all'URL dell'app
- Per Streamlit Cloud: `https://nome-app.streamlit.app`
- Per locale: `http://localhost:8501`

### Errore: "access_denied"
- Verifica che il tuo account sia nella lista "Utenti di test" in GCP Console
- Se l'app è in modalità "Testing", solo gli utenti di test possono accedere

### Token non si salva
- In locale, verifica i permessi della directory `~/.streamlit/`
- In Streamlit Cloud, i token vengono salvati in `/tmp` (temporanei)

## 📚 Riferimenti

- [Google Drive API Documentation](https://developers.google.com/drive/api)
- [OAuth 2.0 Documentation](https://developers.google.com/identity/protocols/oauth2)
- [Streamlit Documentation](https://docs.streamlit.io)
- [Streamlit Secrets](https://docs.streamlit.io/streamlit-community-cloud/deploy-your-app/secrets-management)

## 📝 Note

- Questa è un'app di test, mantenuta semplice per scopi dimostrativi
- Il modulo di autenticazione può essere facilmente integrato in altri progetti
- Per funzionalità avanzate (upload file binari, gestione cartelle, ecc.), estendi il modulo `drive_ops.py`

## 📄 Licenza

Questo progetto è fornito "così com'è" per scopi di test e apprendimento.

