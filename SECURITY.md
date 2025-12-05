# ⚠️ Security Checklist - Prima del Commit

## File Sensibili da NON Committare

Prima di fare commit e push su GitHub, verifica che questi file NON siano tracciati:

- ✅ `.streamlit/secrets.toml` - Contiene credenziali OAuth reali
- ✅ `client_secret*.json` - File JSON con credenziali OAuth
- ✅ `token.pickle` - Token di autenticazione salvati
- ✅ `.env` - Variabili d'ambiente (se usate)

## Verifica Pre-Commit

Esegui questo comando prima di ogni commit:

```bash
# Verifica che secrets.toml non sia tracciato
git status | grep secrets.toml

# Se non appare, è OK ✅
# Se appare, NON fare commit!
```

## File di Esempio

- ✅ `.streamlit/secrets.toml.example` - File di esempio SENZA credenziali reali (OK committare)
- ✅ `README.md` - Documentazione (OK committare)
- ✅ `Configurazione GCP.md` - Guida (OK committare)

## Se Hai Già Committato Credenziali per Errore

1. **RIGENERA IMMEDIATAMENTE** le credenziali OAuth in GCP Console
2. Rimuovi le credenziali dal repository:
   ```bash
   git filter-branch --force --index-filter \
     "git rm --cached --ignore-unmatch .streamlit/secrets.toml" \
     --prune-empty --tag-name-filter cat -- --all
   ```
3. Force push (ATTENZIONE: questo riscrive la storia)
4. Notifica tutti i collaboratori

## Best Practices

- ✅ Usa sempre `.gitignore` per file sensibili
- ✅ Usa file `.example` per template
- ✅ Verifica `git status` prima di ogni commit
- ✅ Non hardcodare mai credenziali nel codice
- ✅ Usa Streamlit Secrets per produzione

