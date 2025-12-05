"""
App Streamlit per Google Drive

App semplice per accedere, creare e modificare file su Google Drive.
Supporta sia file pubblici che privati.
"""

import streamlit as st
from auth.google_auth import get_drive_service
from drive.drive_ops import (
    list_files,
    create_file,
    update_file,
    get_file_content,
    get_file_info,
    delete_file
)

# Configurazione pagina
st.set_page_config(
    page_title="Google Drive Manager",
    page_icon="📁",
    layout="wide"
)

st.title("📁 Google Drive Manager")
st.markdown("App semplice per gestire i tuoi file su Google Drive")

# Inizializza session state
if 'service' not in st.session_state:
    st.session_state.service = None
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False

# Sidebar per autenticazione
with st.sidebar:
    st.header("🔐 Autenticazione")
    
    if st.button("🔑 Connetti a Google Drive", use_container_width=True):
        try:
            with st.spinner("Connessione in corso..."):
                service = get_drive_service()
                st.session_state.service = service
                st.session_state.authenticated = True
                st.success("✅ Connesso!")
                st.rerun()
        except Exception as e:
            st.error(f"Errore di autenticazione: {e}")
            st.session_state.authenticated = False
    
    if st.session_state.authenticated:
        st.success("✅ Autenticato")
        if st.button("🚪 Disconnetti", use_container_width=True):
            st.session_state.service = None
            st.session_state.authenticated = False
            st.rerun()
    else:
        st.info("Clicca su 'Connetti' per iniziare")

# Main content
if not st.session_state.authenticated:
    st.info("👆 Usa la sidebar per autenticarti con Google Drive")
    st.stop()

# App principale
service = st.session_state.service

# Tabs per diverse funzionalità
tab1, tab2, tab3, tab4 = st.tabs(["📋 Lista File", "➕ Crea File", "✏️ Modifica File", "ℹ️ Info File"])

# Tab 1: Lista File
with tab1:
    st.header("Lista File")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        search_query = st.text_input("🔍 Cerca file", placeholder="Lascia vuoto per vedere tutti i file")
    with col2:
        max_results = st.number_input("Max risultati", min_value=10, max_value=1000, value=100, step=10)
    
    if st.button("🔄 Aggiorna Lista", use_container_width=True):
        st.rerun()
    
    with st.spinner("Caricamento file..."):
        files = list_files(service, max_results=max_results)
    
    if not files:
        st.info("Nessun file trovato")
    else:
        st.success(f"Trovati {len(files)} file")
        
        # Filtra per query se presente
        if search_query:
            files = [f for f in files if search_query.lower() in f.get('name', '').lower()]
            st.info(f"Filtrati: {len(files)} file")
        
        # Mostra file in una tabella
        if files:
            file_data = []
            for file in files:
                file_data.append({
                    "Nome": file.get('name', 'N/A'),
                    "Tipo": file.get('mimeType', 'N/A').split('.')[-1] if '.' in file.get('mimeType', '') else file.get('mimeType', 'N/A'),
                    "Modificato": file.get('modifiedTime', 'N/A')[:10] if file.get('modifiedTime') else 'N/A',
                    "Pubblico": "✅" if file.get('shared') else "🔒",
                    "ID": file.get('id', 'N/A')
                })
            
            st.dataframe(
                file_data,
                use_container_width=True,
                hide_index=True
            )

# Tab 2: Crea File
with tab2:
    st.header("Crea Nuovo File")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        file_name = st.text_input("Nome file", placeholder="es: mio_file.txt")
    with col2:
        is_public = st.checkbox("Rendi pubblico", value=False, key="create_file_public")
    
    file_content = st.text_area(
        "Contenuto del file",
        height=200,
        placeholder="Inserisci il contenuto del file qui..."
    )
    
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("💾 Crea File", use_container_width=True):
            if not file_name:
                st.error("⚠️ Inserisci un nome per il file")
            else:
                with st.spinner("Creazione file in corso..."):
                    file_id = create_file(
                        service,
                        name=file_name,
                        content=file_content,
                        is_public=is_public
                    )
                    
                    if file_id:
                        st.success(f"✅ File creato con successo! ID: {file_id}")
                        st.info(f"Puoi visualizzarlo nella tab 'Lista File'")
                    else:
                        st.error("❌ Errore nella creazione del file")

# Tab 3: Modifica File
with tab3:
    st.header("Modifica File Esistente")
    
    file_id = st.text_input("ID del file da modificare", placeholder="Incolla l'ID del file qui")
    
    if file_id:
        # Carica informazioni file
        file_info = get_file_info(service, file_id)
        
        if file_info:
            st.success(f"📄 File trovato: {file_info.get('name', 'N/A')}")
            
            # Mostra contenuto attuale
            current_content = get_file_content(service, file_id)
            
            if current_content is not None:
                st.subheader("Contenuto attuale:")
                edited_content = st.text_area(
                    "Modifica il contenuto",
                    value=current_content,
                    height=300,
                    key="edit_content"
                )
                
                col1, col2, col3 = st.columns([1, 1, 2])
                with col1:
                    new_name = st.text_input("Nuovo nome (opzionale)", value=file_info.get('name', ''))
                with col2:
                    # Determina se è pubblico
                    permissions = service.permissions().list(fileId=file_id).execute()
                    is_currently_public = any(p.get('type') == 'anyone' for p in permissions.get('permissions', []))
                    new_public_status = st.checkbox("Rendi pubblico", value=is_currently_public, key="edit_file_public")
                
                with col3:
                    st.write("")  # Spacing
                    if st.button("💾 Salva Modifiche", use_container_width=True):
                        with st.spinner("Salvataggio in corso..."):
                            success = update_file(
                                service,
                                file_id=file_id,
                                content=edited_content,
                                new_name=new_name if new_name != file_info.get('name') else None,
                                is_public=new_public_status
                            )
                            
                            if success:
                                st.success("✅ File aggiornato con successo!")
                                st.rerun()
                            else:
                                st.error("❌ Errore nell'aggiornamento del file")
            else:
                st.warning("⚠️ Impossibile caricare il contenuto del file. Potrebbe non essere un file di testo.")
        else:
            st.error("❌ File non trovato. Verifica l'ID del file.")

# Tab 4: Info File
with tab4:
    st.header("Informazioni File")
    
    file_id = st.text_input("ID del file", placeholder="Incolla l'ID del file qui", key="info_file_id")
    
    if file_id:
        with st.spinner("Caricamento informazioni..."):
            file_info = get_file_info(service, file_id)
        
        if file_info:
            st.success("✅ File trovato")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("📋 Metadati")
                st.write(f"**Nome:** {file_info.get('name', 'N/A')}")
                st.write(f"**ID:** {file_info.get('id', 'N/A')}")
                st.write(f"**Tipo MIME:** {file_info.get('mimeType', 'N/A')}")
                st.write(f"**Creato:** {file_info.get('createdTime', 'N/A')}")
                st.write(f"**Modificato:** {file_info.get('modifiedTime', 'N/A')}")
                if file_info.get('size'):
                    size_kb = int(file_info.get('size', 0)) / 1024
                    st.write(f"**Dimensione:** {size_kb:.2f} KB")
            
            with col2:
                st.subheader("🔗 Link e Permessi")
                if file_info.get('webViewLink'):
                    st.write(f"**Link visualizzazione:** [Apri]({file_info.get('webViewLink')})")
                
                # Controlla permessi
                try:
                    permissions = service.permissions().list(fileId=file_id).execute()
                    is_public = any(p.get('type') == 'anyone' for p in permissions.get('permissions', []))
                    st.write(f"**Visibilità:** {'🌐 Pubblico' if is_public else '🔒 Privato'}")
                    
                    if permissions.get('permissions'):
                        st.write("**Permessi:**")
                        for perm in permissions.get('permissions', [])[:5]:  # Mostra max 5
                            st.write(f"- {perm.get('type', 'N/A')} ({perm.get('role', 'N/A')})")
                except Exception as e:
                    st.warning(f"Impossibile caricare permessi: {e}")
            
            # Pulsante elimina
            st.divider()
            if st.button("🗑️ Elimina File", type="secondary", use_container_width=True):
                if st.session_state.get('confirm_delete', False):
                    with st.spinner("Eliminazione in corso..."):
                        if delete_file(service, file_id):
                            st.success("✅ File eliminato con successo!")
                            st.session_state.confirm_delete = False
                            st.rerun()
                        else:
                            st.error("❌ Errore nell'eliminazione")
                else:
                    st.session_state.confirm_delete = True
                    st.warning("⚠️ Clicca di nuovo per confermare l'eliminazione")
        else:
            st.error("❌ File non trovato. Verifica l'ID del file.")

# Footer
st.divider()
st.markdown("---")
st.caption("App Google Drive Manager - Sviluppata con Streamlit")

