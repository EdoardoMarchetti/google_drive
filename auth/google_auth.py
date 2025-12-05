"""
Modulo di autenticazione Google Drive - Modulare e riutilizzabile

Questo modulo gestisce l'autenticazione OAuth 2.0 con Google Drive API.
Può essere facilmente integrato in altri progetti Streamlit.

Uso base:
    from auth.google_auth import get_drive_service
    
    service = get_drive_service()
    # Usa service per chiamate API
"""

import os
import json
import pickle
from pathlib import Path
from typing import Optional

import streamlit as st
import toml
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Scope necessario per Google Drive API
SCOPES = ['https://www.googleapis.com/auth/drive']


def get_client_config() -> dict:
    """
    Ottiene la configurazione OAuth client da Streamlit secrets.
    
    Cerca in questo ordine:
    1. Streamlit secrets (st.secrets) - funziona sia in locale (.streamlit/secrets.toml) che in cloud
    2. File .streamlit/secrets.toml diretto (fallback per casi particolari)
    
    Returns:
        dict: Configurazione con client_id e client_secret
        
    Raises:
        ValueError: Se le credenziali non sono trovate
    """
    # Prova prima con Streamlit secrets (funziona sia in locale che in cloud)
    if hasattr(st, 'secrets') and 'google' in st.secrets:
        try:
            client_id = str(st.secrets['google']['client_id']).strip()
            client_secret = str(st.secrets['google']['client_secret']).strip()
            if client_id and client_secret:
                return {
                    'client_id': client_id,
                    'client_secret': client_secret
                }
        except Exception as e:
            st.warning(f"Errore nel caricamento da st.secrets: {e}")
            pass
    
    # Fallback: leggi direttamente da .streamlit/secrets.toml
    secrets_path = Path('.streamlit/secrets.toml')
    if secrets_path.exists():
        try:
            with open(secrets_path, 'r', encoding='utf-8') as f:
                secrets = toml.load(f)
                if 'google' in secrets and 'client_id' in secrets['google'] and 'client_secret' in secrets['google']:
                    client_id = str(secrets['google']['client_id']).strip()
                    client_secret = str(secrets['google']['client_secret']).strip()
                    if client_id and client_secret:
                        return {
                            'client_id': client_id,
                            'client_secret': client_secret
                        }
        except Exception as e:
            st.warning(f"Errore nella lettura di secrets.toml: {e}")
    
    raise ValueError(
        "Credenziali OAuth non trovate. "
        "Crea un file .streamlit/secrets.toml con:\n\n"
        "[google]\n"
        "client_id = \"il-tuo-client-id\"\n"
        "client_secret = \"il-tuo-client-secret\"\n\n"
        "Oppure configura i secrets in Streamlit Cloud."
    )


def get_redirect_uri() -> str:
    """
    Determina l'URI di redirect basato sull'ambiente.
    
    Returns:
        str: URI di redirect appropriato
    """
    # Per sviluppo locale, usa l'URI con /oauth2callback che è più standard per OAuth
    # IMPORTANTE: Il redirect URI deve corrispondere ESATTAMENTE a quello configurato in GCP Console
    # L'utente deve avere configurato in GCP Console:
    # - http://localhost:8501/oauth2callback
    # oppure
    # - http://localhost:8501
    return "http://localhost:8501/oauth2callback"


def get_token_path() -> Path:
    """
    Restituisce il percorso per salvare il token.
    
    Returns:
        Path: Percorso del file token
    """
    # In produzione, usa una directory temporanea
    if hasattr(st, 'secrets'):
        token_dir = Path('/tmp')  # Streamlit Cloud usa /tmp
    else:
        token_dir = Path.home() / '.streamlit'
        token_dir.mkdir(exist_ok=True)
    
    return token_dir / 'token.pickle'


def load_credentials() -> Optional[Credentials]:
    """
    Carica le credenziali salvate se disponibili.
    
    Returns:
        Optional[Credentials]: Credenziali caricate o None
    """
    token_path = get_token_path()
    
    if token_path.exists():
        try:
            with open(token_path, 'rb') as token:
                creds = pickle.load(token)
                # Verifica che le credenziali abbiano almeno lo scope richiesto
                # (Google può aggiungere scope aggiuntivi, va bene)
                required_scope = SCOPES[0]
                if creds.scopes and required_scope in creds.scopes:
                    return creds
                else:
                    # Gli scope non includono quello richiesto, rimuovi il token
                    st.info("Scope delle credenziali salvate non includono quello richiesto, richiesta nuova autenticazione...")
                    token_path.unlink()
                    return None
        except Exception as e:
            st.warning(f"Errore nel caricamento del token: {e}")
            # Rimuovi il token corrotto
            if token_path.exists():
                token_path.unlink()
            return None
    
    return None


def save_credentials(creds: Credentials) -> None:
    """
    Salva le credenziali per uso futuro.
    
    Args:
        creds: Credenziali da salvare
    """
    token_path = get_token_path()
    
    try:
        with open(token_path, 'wb') as token:
            pickle.dump(creds, token)
    except Exception as e:
        st.warning(f"Errore nel salvataggio del token: {e}")


def get_credentials() -> Credentials:
    """
    Ottiene credenziali valide, eseguendo il flow OAuth se necessario.
    
    Questa è la funzione principale per ottenere credenziali autenticate.
    Può essere riutilizzata in altri progetti.
    
    Returns:
        Credentials: Credenziali OAuth valide
        
    Raises:
        ValueError: Se la configurazione OAuth non è valida
    """
    creds = load_credentials()
    
    # Se ci sono credenziali valide, restituiscile
    # Accettiamo le credenziali anche se hanno scope aggiuntivi (Google li aggiunge automaticamente)
    if creds and creds.valid:
        return creds
    
    # Se le credenziali sono scadute ma hanno un refresh token, aggiornale
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
            save_credentials(creds)
            return creds
        except Exception as e:
            st.warning(f"Errore nel refresh del token: {e}")
            # Rimuovi token invalido
            token_path = get_token_path()
            if token_path.exists():
                token_path.unlink()
    
    # Se non ci sono credenziali valide, esegui il flow OAuth
    client_config = get_client_config()
    redirect_uri = get_redirect_uri()
    
    # Mostra sempre le info di debug per troubleshooting
    with st.expander("🔍 Debug Info (clicca per vedere)", expanded=False):
        st.write(f"**Client ID:** `{client_config['client_id']}`")
        st.write(f"**Client Secret:** `{client_config['client_secret'][:10]}...` (primi 10 caratteri)")
        st.write(f"**Redirect URI:** `{redirect_uri}`")
        st.write(f"**Scopes:** {SCOPES}")
        st.warning("⚠️ **IMPORTANTE**: Il Redirect URI deve corrispondere ESATTAMENTE a quello in GCP Console!")
        st.info("In GCP Console, vai su: API e servizi > Credenziali > [Il tuo OAuth Client] > URI di reindirizzamento autorizzati")
        st.write("Deve essere presente esattamente: `http://localhost:8501` (senza barra finale)")
    
    # Salva il flow nella session state per riutilizzarlo
    if 'oauth_flow' not in st.session_state:
        try:
            # Verifica che le credenziali non siano vuote
            if not client_config['client_id'] or not client_config['client_secret']:
                st.error("❌ Client ID o Client Secret sono vuoti!")
                st.stop()
                raise ValueError("Credenziali vuote")
            
            # Verifica formato client_id
            if not client_config['client_id'].endswith('.apps.googleusercontent.com'):
                st.warning("⚠️ Il Client ID non sembra avere il formato corretto (dovrebbe terminare con .apps.googleusercontent.com)")
            
            # Crea il flow OAuth con gli scope richiesti
            # Non usiamo include_granted_scopes per evitare conflitti con scope aggiuntivi
            flow = Flow.from_client_config(
                {
                    "web": {
                        "client_id": client_config['client_id'].strip(),
                        "client_secret": client_config['client_secret'].strip(),
                        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                        "token_uri": "https://oauth2.googleapis.com/token",
                        "redirect_uris": [redirect_uri]
                    }
                },
                scopes=SCOPES,
                redirect_uri=redirect_uri
            )
            st.session_state.oauth_flow = flow
            st.session_state.oauth_state = None
        except Exception as e:
            st.error(f"❌ Errore nella creazione del flow OAuth: {e}")
            st.error(f"**Dettagli errore:** {type(e).__name__}: {str(e)}")
            st.info("**Possibili cause:**\n"
                   "1. Client ID o Client Secret errati o non corrispondono a quelli in GCP Console\n"
                   "2. Redirect URI `http://localhost:8501/oauth2callback` non è configurato in GCP Console\n"
                   "3. Le credenziali hanno spazi o caratteri extra\n"
                   "4. Il Client ID non è del tipo 'Web application' in GCP Console")
            st.stop()
            raise
    else:
        flow = st.session_state.oauth_flow
    
    # Controlla se c'è un codice di autorizzazione nei query parameters
    query_params = st.query_params
    auth_code = query_params.get('code', None)
    
    if auth_code:
        # Abbiamo il codice dal redirect, scambialo con il token
        try:
            flow.fetch_token(code=auth_code)
            creds = flow.credentials
            
            # Verifica che gli scope includano quello richiesto
            required_scope = SCOPES[0]
            if creds.scopes and required_scope in creds.scopes:
                # Salva le credenziali (con tutti gli scope che Google ha concesso)
                save_credentials(creds)
                
                # Pulisci session state
                del st.session_state.oauth_flow
                if 'oauth_state' in st.session_state:
                    del st.session_state.oauth_state
                
                # Rimuovi il codice dai query params
                st.query_params.clear()
                
                st.success("✅ Autenticazione completata!")
                st.rerun()
                
                return creds
            else:
                st.error(f"❌ Gli scope concessi non includono quello richiesto: {required_scope}")
                st.info("Riprova l'autenticazione")
                if 'oauth_flow' in st.session_state:
                    del st.session_state.oauth_flow
                st.stop()
                raise ValueError("Scope insufficienti")
        except Exception as e:
            error_msg = str(e)
            # Se l'errore è relativo agli scope, gestiscilo meglio
            if "Scope has changed" in error_msg:
                st.warning("⚠️ Google ha aggiunto scope aggiuntivi durante l'autenticazione.")
                st.info("Questo è normale. Rimuovendo le credenziali salvate per richiedere una nuova autenticazione...")
                # Rimuovi le credenziali salvate
                token_path = get_token_path()
                if token_path.exists():
                    token_path.unlink()
                # Pulisci session state
                if 'oauth_flow' in st.session_state:
                    del st.session_state.oauth_flow
                st.rerun()
            else:
                st.error(f"Errore durante l'autenticazione: {e}")
                # Pulisci session state in caso di errore
                if 'oauth_flow' in st.session_state:
                    del st.session_state.oauth_flow
                st.stop()
                raise
    
    # Se non c'è codice, mostra il link di autorizzazione
    try:
        authorization_url, state = flow.authorization_url(
            access_type='offline',
            prompt='consent'
        )
        st.session_state.oauth_state = state
    except Exception as e:
        st.error(f"Errore nella generazione dell'URL di autorizzazione: {e}")
        st.info("**Verifica:**\n"
               "1. Che il Client ID e Client Secret siano corretti in `.streamlit/secrets.toml`\n"
               "2. Che il Redirect URI `http://localhost:8501/oauth2callback` sia configurato in GCP Console\n"
               "3. Che le credenziali non abbiano spazi o caratteri extra")
        if st.button("Mostra Debug Info"):
            st.session_state.show_debug = True
            st.rerun()
        st.stop()
        raise
    
    # Mostra il link di autorizzazione in Streamlit
    st.markdown("### 🔐 Autenticazione Richiesta")
    st.markdown("Clicca sul link qui sotto per autorizzare l'app ad accedere al tuo Google Drive:")
    st.markdown(f"[**Autorizza l'applicazione**]({authorization_url})")
    
    st.info("💡 **Nota**: Dopo aver cliccato sul link e autorizzato l'app, verrai reindirizzato automaticamente.")
    
    # Mostra informazioni utili e troubleshooting
    with st.expander("ℹ️ Troubleshooting - Se vedi errore 401: invalid_client"):
        st.write("**1. Verifica Redirect URI in GCP Console:**")
        st.code("""
Vai su: https://console.cloud.google.com/apis/credentials
1. Clicca sul tuo OAuth 2.0 Client ID
2. In "URI di reindirizzamento autorizzati" deve esserci:
   http://localhost:8501/oauth2callback
   (oppure http://localhost:8501 - entrambi funzionano)
3. Se non c'è, aggiungilo e salva
4. Attendi 1-2 minuti per la propagazione
        """)
        st.write("**2. Verifica Credenziali:**")
        st.write(f"- Client ID: `{client_config['client_id']}`")
        st.write(f"- Deve corrispondere esattamente a quello in GCP Console")
        st.write("**3. Verifica Tipo Client:**")
        st.write("- In GCP Console, il tipo deve essere 'Applicazione Web' (Web application)")
        st.write("**4. Se tutto è corretto:**")
        st.write("- Riavvia Streamlit completamente")
        st.write("- Attendi qualche minuto dopo aver modificato le impostazioni in GCP")
    
    # Fallback: input manuale per il codice (se il redirect automatico non funziona)
    st.markdown("---")
    st.markdown("**Alternativa**: Se il redirect automatico non funziona, incolla qui il codice dall'URL:")
    manual_code = st.text_input(
        "Codice di autorizzazione (opzionale):",
        type="default",
        help="Dopo aver cliccato sul link, verrai reindirizzato. Copia il parametro 'code' dall'URL e incollalo qui."
    )
    
    if manual_code:
        try:
            flow.fetch_token(code=manual_code)
            creds = flow.credentials
            
            # Salva le credenziali
            save_credentials(creds)
            
            # Pulisci session state
            del st.session_state.oauth_flow
            if 'oauth_state' in st.session_state:
                del st.session_state.oauth_state
            
            st.success("✅ Autenticazione completata!")
            st.rerun()
            
            return creds
        except Exception as e:
            st.error(f"Errore durante l'autenticazione: {e}")
            st.info("Assicurati di aver copiato l'intero codice dall'URL.")
            st.stop()
            raise
    
    st.stop()


def get_drive_service():
    """
    Ottiene un servizio Google Drive API autenticato.
    
    Questa è la funzione principale da usare per ottenere il servizio Drive.
    Gestisce automaticamente l'autenticazione.
    
    Returns:
        Resource: Servizio Google Drive API
        
    Example:
        service = get_drive_service()
        results = service.files().list(pageSize=10).execute()
        files = results.get('files', [])
    """
    creds = get_credentials()
    
    try:
        service = build('drive', 'v3', credentials=creds)
        return service
    except HttpError as error:
        st.error(f"Errore nell'accesso a Google Drive: {error}")
        raise

