"""
Modulo operazioni Google Drive

Fornisce funzioni per interagire con Google Drive:
- Listare file e cartelle
- Creare nuovi file
- Modificare file esistenti
- Gestire permessi (pubblico/privato)
"""

from typing import List, Dict, Optional
import io
import time
import ssl
import streamlit as st
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaIoBaseUpload, MediaIoBaseDownload


def list_files(service, folder_id: Optional[str] = None, max_results: int = 100) -> List[Dict]:
    """
    Lista i file in Google Drive.
    
    Args:
        service: Servizio Google Drive API autenticato
        folder_id: ID della cartella da listare (None per root)
        max_results: Numero massimo di risultati da restituire
        
    Returns:
        List[Dict]: Lista di file con metadati
    """
    max_retries = 3
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            query = f"'{folder_id}' in parents" if folder_id else "trashed=false"
            
            results = service.files().list(
                q=query,
                pageSize=max_results,
                fields="nextPageToken, files(id, name, mimeType, createdTime, modifiedTime, size, shared, webViewLink)"
            ).execute()
            
            files = results.get('files', [])
            return files
        except ssl.SSLError as ssl_error:
            if attempt < max_retries - 1:
                st.warning(f"Errore SSL (tentativo {attempt + 1}/{max_retries}): {ssl_error}")
                time.sleep(retry_delay)
                retry_delay *= 2
            else:
                st.error(f"Errore SSL dopo {max_retries} tentativi: {ssl_error}")
                return []
        except HttpError as error:
            st.error(f"Errore nel listare i file: {error}")
            return []
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
                retry_delay *= 2
            else:
                st.error(f"Errore imprevisto: {e}")
                return []
    
    return []


def create_file(
    service,
    name: str,
    content: str = "",
    mime_type: str = "text/plain",
    folder_id: Optional[str] = None,
    is_public: bool = False
) -> Optional[str]:
    """
    Crea un nuovo file in Google Drive.
    
    Args:
        service: Servizio Google Drive API autenticato
        name: Nome del file
        content: Contenuto del file (testo)
        mime_type: Tipo MIME del file (default: text/plain)
        folder_id: ID della cartella dove creare il file (None per root)
        is_public: Se True, rende il file pubblico
        
    Returns:
        Optional[str]: ID del file creato, None in caso di errore
    """
    max_retries = 3
    retry_delay = 2  # secondi
    
    for attempt in range(max_retries):
        try:
            # Metadati del file
            file_metadata = {
                'name': name
            }
            
            if folder_id:
                file_metadata['parents'] = [folder_id]
            
            # Se il contenuto è vuoto, crea solo i metadati
            if not content:
                file = service.files().create(
                    body=file_metadata,
                    fields='id'
                ).execute()
            else:
                # Crea il file con contenuto
                media = MediaIoBaseUpload(
                    io.BytesIO(content.encode('utf-8')),
                    mimetype=mime_type,
                    resumable=True
                )
                
                file = service.files().create(
                    body=file_metadata,
                    media_body=media,
                    fields='id'
                ).execute()
            
            file_id = file.get('id')
            
            # Gestisci i permessi (pubblico/privato) con retry
            try:
                if is_public:
                    permission = {
                        'type': 'anyone',
                        'role': 'reader'
                    }
                    service.permissions().create(
                        fileId=file_id,
                        body=permission
                    ).execute()
                else:
                    # Assicurati che il file sia privato (rimuovi permessi pubblici se esistono)
                    permissions = service.permissions().list(fileId=file_id).execute()
                    for perm in permissions.get('permissions', []):
                        if perm.get('type') == 'anyone':
                            service.permissions().delete(
                                fileId=file_id,
                                permissionId=perm['id']
                            ).execute()
            except (HttpError, ssl.SSLError, Exception) as perm_error:
                # Se la gestione dei permessi fallisce, il file è comunque stato creato
                st.warning(f"File creato ma errore nella gestione permessi: {perm_error}")
            
            return file_id
            
        except ssl.SSLError as ssl_error:
            if attempt < max_retries - 1:
                st.warning(f"Errore SSL (tentativo {attempt + 1}/{max_retries}): {ssl_error}")
                st.info(f"Riprovo tra {retry_delay} secondi...")
                time.sleep(retry_delay)
                retry_delay *= 2  # Exponential backoff
            else:
                st.error(f"Errore SSL dopo {max_retries} tentativi: {ssl_error}")
                st.info("**Possibili soluzioni:**\n"
                       "1. Verifica la connessione internet\n"
                       "2. Controlla se c'è un firewall o proxy che blocca le connessioni SSL\n"
                       "3. Prova a riavviare Streamlit\n"
                       "4. Verifica che i certificati SSL siano aggiornati")
                return None
        except HttpError as error:
            st.error(f"Errore nella creazione del file: {error}")
            return None
        except Exception as e:
            if attempt < max_retries - 1:
                error_type = type(e).__name__
                st.warning(f"Errore {error_type} (tentativo {attempt + 1}/{max_retries}): {e}")
                st.info(f"Riprovo tra {retry_delay} secondi...")
                time.sleep(retry_delay)
                retry_delay *= 2
            else:
                st.error(f"Errore imprevisto dopo {max_retries} tentativi: {e}")
                return None
    
    return None


def update_file(
    service,
    file_id: str,
    content: Optional[str] = None,
    new_name: Optional[str] = None,
    is_public: Optional[bool] = None
) -> bool:
    """
    Modifica un file esistente in Google Drive.
    
    Args:
        service: Servizio Google Drive API autenticato
        file_id: ID del file da modificare
        content: Nuovo contenuto del file (None per non modificare)
        new_name: Nuovo nome del file (None per non modificare)
        is_public: Nuovo stato pubblico/privato (None per non modificare)
        
    Returns:
        bool: True se l'operazione è riuscita, False altrimenti
    """
    max_retries = 3
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            # Aggiorna metadati se necessario
            if new_name:
                file_metadata = {'name': new_name}
                service.files().update(
                    fileId=file_id,
                    body=file_metadata
                ).execute()
            
            # Aggiorna contenuto se fornito
            if content is not None:
                # Ottieni il tipo MIME del file esistente
                file_info = service.files().get(
                    fileId=file_id,
                    fields='mimeType'
                ).execute()
                mime_type = file_info.get('mimeType', 'text/plain')
                
                # Aggiorna il contenuto
                media = MediaIoBaseUpload(
                    io.BytesIO(content.encode('utf-8')),
                    mimetype=mime_type,
                    resumable=True
                )
                
                service.files().update(
                    fileId=file_id,
                    media_body=media
                ).execute()
            
            # Gestisci permessi se specificato
            if is_public is not None:
                permissions = service.permissions().list(fileId=file_id).execute()
                has_public = any(p.get('type') == 'anyone' for p in permissions.get('permissions', []))
                
                if is_public and not has_public:
                    # Rendi pubblico
                    permission = {
                        'type': 'anyone',
                        'role': 'reader'
                    }
                    service.permissions().create(
                        fileId=file_id,
                        body=permission
                    ).execute()
                elif not is_public and has_public:
                    # Rendi privato
                    for perm in permissions.get('permissions', []):
                        if perm.get('type') == 'anyone':
                            service.permissions().delete(
                                fileId=file_id,
                                permissionId=perm['id']
                            ).execute()
            
            return True
        except ssl.SSLError as ssl_error:
            if attempt < max_retries - 1:
                st.warning(f"Errore SSL (tentativo {attempt + 1}/{max_retries}): {ssl_error}")
                st.info(f"Riprovo tra {retry_delay} secondi...")
                time.sleep(retry_delay)
                retry_delay *= 2
            else:
                st.error(f"Errore SSL dopo {max_retries} tentativi: {ssl_error}")
                return False
        except HttpError as error:
            st.error(f"Errore nell'aggiornamento del file: {error}")
            return False
        except Exception as e:
            if attempt < max_retries - 1:
                error_type = type(e).__name__
                st.warning(f"Errore {error_type} (tentativo {attempt + 1}/{max_retries}): {e}")
                st.info(f"Riprovo tra {retry_delay} secondi...")
                time.sleep(retry_delay)
                retry_delay *= 2
            else:
                st.error(f"Errore imprevisto dopo {max_retries} tentativi: {e}")
                return False
    
    return False


def get_file_content(service, file_id: str) -> Optional[str]:
    """
    Ottiene il contenuto di un file di testo.
    Per i file Google Docs/Sheets/Slides, usa l'export invece del download diretto.
    
    Args:
        service: Servizio Google Drive API autenticato
        file_id: ID del file
        
    Returns:
        Optional[str]: Contenuto del file, None in caso di errore
    """
    try:
        # Prima ottieni le informazioni del file per capire il tipo
        file_info = service.files().get(
            fileId=file_id,
            fields='mimeType, name'
        ).execute()
        
        mime_type = file_info.get('mimeType', '')
        file_name = file_info.get('name', 'Unknown')
        
        # Mappa dei tipi MIME Google Docs/Sheets/Slides ai formati di export
        google_docs_mime_types = {
            'application/vnd.google-apps.document': 'text/plain',  # Google Docs -> testo
            'application/vnd.google-apps.spreadsheet': 'text/csv',  # Google Sheets -> CSV
            'application/vnd.google-apps.presentation': 'text/plain',  # Google Slides -> testo (limitato)
        }
        
        # Se è un file Google Docs/Sheets/Slides, usa export
        if mime_type in google_docs_mime_types:
            export_mime = google_docs_mime_types[mime_type]
            st.info(f"📄 File Google ({mime_type.split('.')[-1]}), uso export...")
            
            request = service.files().export_media(fileId=file_id, mimeType=export_mime)
            file_content = io.BytesIO()
            downloader = MediaIoBaseDownload(file_content, request)
            
            done = False
            while not done:
                status, done = downloader.next_chunk()
            
            file_content.seek(0)
            return file_content.read().decode('utf-8')
        
        # Per file normali (non Google Docs), usa get_media
        else:
            request = service.files().get_media(fileId=file_id)
            file_content = io.BytesIO()
            downloader = MediaIoBaseDownload(file_content, request)
            
            done = False
            while not done:
                status, done = downloader.next_chunk()
            
            file_content.seek(0)
            # Prova a decodificare come UTF-8, se fallisce restituisci come binario
            try:
                return file_content.read().decode('utf-8')
            except UnicodeDecodeError:
                st.warning(f"⚠️ Il file '{file_name}' non è un file di testo. Non posso visualizzare il contenuto.")
                return None
                
    except HttpError as error:
        error_details = str(error)
        if "fileNotDownloadable" in error_details or "Only files with binary content" in error_details:
            st.error(f"❌ Questo file è un Google Document/Sheet/Slide e non può essere scaricato direttamente.")
            st.info("💡 **Suggerimento**: I file Google Docs/Sheets/Slides devono essere esportati. "
                   "La funzione ora gestisce automaticamente l'export per questi tipi di file.")
            # Prova comunque con export come fallback
            try:
                st.info("Tento l'export come testo...")
                request = service.files().export_media(fileId=file_id, mimeType='text/plain')
                file_content = io.BytesIO()
                downloader = MediaIoBaseDownload(file_content, request)
                done = False
                while not done:
                    status, done = downloader.next_chunk()
                file_content.seek(0)
                return file_content.read().decode('utf-8')
            except Exception as export_error:
                st.error(f"Errore anche nell'export: {export_error}")
                return None
        else:
            st.error(f"Errore nel recupero del contenuto del file: {error}")
            return None
    except Exception as e:
        st.error(f"Errore imprevisto: {e}")
        return None


def get_file_info(service, file_id: str) -> Optional[Dict]:
    """
    Ottiene le informazioni di un file.
    
    Args:
        service: Servizio Google Drive API autenticato
        file_id: ID del file
        
    Returns:
        Optional[Dict]: Metadati del file, None in caso di errore
    """
    try:
        file_info = service.files().get(
            fileId=file_id,
            fields='id, name, mimeType, createdTime, modifiedTime, size, shared, webViewLink, parents'
        ).execute()
        return file_info
    except HttpError as error:
        st.error(f"Errore nel recupero delle informazioni del file: {error}")
        return None


def delete_file(service, file_id: str) -> bool:
    """
    Elimina un file (lo sposta nel cestino).
    
    Args:
        service: Servizio Google Drive API autenticato
        file_id: ID del file da eliminare
        
    Returns:
        bool: True se l'operazione è riuscita, False altrimenti
    """
    try:
        service.files().delete(fileId=file_id).execute()
        return True
    except HttpError as error:
        st.error(f"Errore nell'eliminazione del file: {error}")
        return False

