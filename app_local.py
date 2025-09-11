import streamlit as st
import socket
import threading
import json
from datetime import datetime
import time

# Konfigurasi default
DEFAULT_HOST = 'localhost'
DEFAULT_PORT = 8888

class RealtimeServer:
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.server_socket = None
        self.clients = []
        self.running = False
        self.messages = []
        self.lock = threading.Lock()
        
    def start_server(self):
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            self.running = True
            
            # Thread untuk menerima koneksi
            threading.Thread(target=self._accept_connections, daemon=True).start()
            
            return True, f"Server berhasil dimulai pada {self.host}:{self.port}"
        except Exception as e:
            return False, f"Error memulai server: {str(e)}"
    
    def _accept_connections(self):
        while self.running:
            try:
                client_socket, client_address = self.server_socket.accept()
                client_info = {
                    'socket': client_socket,
                    'address': client_address,
                    'id': f"{client_address[0]}:{client_address[1]}",
                    'connected_at': datetime.now()
                }
                
                with self.lock:
                    self.clients.append(client_info)
                    self._add_message(f"Client {client_info['id']} terhubung", "connection")
                
                # Handle client in separate thread
                threading.Thread(target=self._handle_client, args=(client_info,), daemon=True).start()
            except:
                break
    
    def _handle_client(self, client_info):
        client_socket = client_info['socket']
        client_id = client_info['id']
        
        while self.running:
            try:
                data = client_socket.recv(1024).decode('utf-8')
                if data:
                    with self.lock:
                        self._add_message(f"{client_id}: {data}", "message")
                    # Echo back
                    response = f"Server received: {data}"
                    client_socket.send(response.encode('utf-8'))
                else:
                    break
            except:
                break
        
        # Cleanup
        with self.lock:
            self.clients = [c for c in self.clients if c['id'] != client_id]
            self._add_message(f"Client {client_id} terputus", "disconnection")
        
        try:
            client_socket.close()
        except:
            pass
    
    def _add_message(self, msg, msg_type):
        timestamp = datetime.now().strftime("%H:%M:%S")
        message_obj = {
            'message': msg,
            'type': msg_type,
            'timestamp': timestamp
        }
        self.messages.append(message_obj)
        # Keep only last 100 messages
        if len(self.messages) > 100:
            self.messages = self.messages[-100:]
    
    def get_messages(self):
        with self.lock:
            return self.messages.copy()
    
    def get_clients(self):
        with self.lock:
            return self.clients.copy()
    
    def broadcast_message(self, message):
        disconnected = []
        with self.lock:
            clients_copy = self.clients.copy()
        
        for client in clients_copy:
            try:
                client['socket'].send(message.encode('utf-8'))
            except:
                disconnected.append(client)
        
        # Remove disconnected clients
        if disconnected:
            with self.lock:
                for client in disconnected:
                    if client in self.clients:
                        self.clients.remove(client)
        
        return len(clients_copy) - len(disconnected)
    
    def stop_server(self):
        self.running = False
        
        # Close all client connections
        with self.lock:
            for client in self.clients:
                try:
                    client['socket'].close()
                except:
                    pass
            self.clients.clear()
        
        # Close server socket
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
            self.server_socket = None

class RealtimeClient:
    def __init__(self):
        self.socket = None
        self.connected = False
        self.messages = []
        self.lock = threading.Lock()
        
    def connect(self, host, port):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((host, port))
            self.connected = True
            
            # Start receiving thread
            threading.Thread(target=self._receive_messages, daemon=True).start()
            
            return True, f"Berhasil terhubung ke {host}:{port}"
        except Exception as e:
            return False, f"Error koneksi: {str(e)}"
    
    def _receive_messages(self):
        while self.connected:
            try:
                data = self.socket.recv(1024).decode('utf-8')
                if data:
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    message_obj = {
                        'message': data,
                        'timestamp': timestamp,
                        'type': 'received'
                    }
                    with self.lock:
                        self.messages.append(message_obj)
                        # Keep only last 100 messages
                        if len(self.messages) > 100:
                            self.messages = self.messages[-100:]
                else:
                    break
            except:
                break
        self.connected = False
    
    def send_message(self, message):
        if not self.connected or not self.socket:
            return False, "Tidak terhubung ke server"
        
        try:
            self.socket.send(message.encode('utf-8'))
            
            # Add to local messages
            timestamp = datetime.now().strftime("%H:%M:%S")
            message_obj = {
                'message': f"[SENT] {message}",
                'timestamp': timestamp,
                'type': 'sent'
            }
            with self.lock:
                self.messages.append(message_obj)
            
            return True, "Pesan terkirim"
        except Exception as e:
            self.connected = False
            return False, f"Error mengirim pesan: {str(e)}"
    
    def get_messages(self):
        with self.lock:
            return self.messages.copy()
    
    def clear_messages(self):
        with self.lock:
            self.messages.clear()
    
    def disconnect(self):
        self.connected = False
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
            self.socket = None

def main():
    st.set_page_config(page_title="Real-time Socket App", layout="wide")
    st.title("🌐 Real-time Socket Programming")
    st.markdown("---")
    
    # Initialize session state
    if 'server' not in st.session_state:
        st.session_state.server = None
    if 'client' not in st.session_state:
        st.session_state.client = None
    if 'auto_refresh' not in st.session_state:
        st.session_state.auto_refresh = True
    
    # Auto-refresh toggle
    st.session_state.auto_refresh = st.checkbox("🔄 Auto Refresh (Real-time)", value=st.session_state.auto_refresh)
    
    # Tabs
    tab1, tab2 = st.tabs(["🖥️ Server", "💻 Client"])
    
    with tab1:
        st.header("Server Management")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            host = st.text_input("Host", value=DEFAULT_HOST, key="server_host_input")
            port = st.number_input("Port", min_value=1024, max_value=65535, value=DEFAULT_PORT, key="server_port_input")
        
        with col2:
            st.write("")
            st.write("")
            if st.session_state.server is None:
                if st.button("🚀 Start Server", type="primary", key="start_server_btn"):
                    server = RealtimeServer(host, int(port))
                    success, message = server.start_server()
                    if success:
                        st.session_state.server = server
                        st.success(message)
                        time.sleep(0.1)  # Small delay for UI update
                        st.rerun()
                    else:
                        st.error(message)
            else:
                if st.button("🛑 Stop Server", type="secondary", key="stop_server_btn"):
                    st.session_state.server.stop_server()
                    st.session_state.server = None
                    st.success("Server dihentikan")
                    time.sleep(0.1)
                    st.rerun()
        
        # Server status and controls
        if st.session_state.server and st.session_state.server.running:
            st.success(f"✅ Server aktif pada {host}:{port}")
            
            # Connected clients - Real-time update
            clients = st.session_state.server.get_clients()
            st.subheader(f"Connected Clients ({len(clients)})")
            
            clients_container = st.container()
            with clients_container:
                if clients:
                    for i, client in enumerate(clients):
                        st.info(f"👤 {client['id']} - Connected at: {client['connected_at'].strftime('%H:%M:%S')}")
                else:
                    st.info("Tidak ada client yang terhubung")
            
            # Broadcast
            st.subheader("Broadcast Message")
            col1, col2 = st.columns([3, 1])
            
            with col1:
                broadcast_text = st.text_input("Pesan broadcast:", key="broadcast_input", placeholder="Ketik pesan untuk semua client...")
            
            with col2:
                st.write("")
                if st.button("📡 Broadcast", key="send_broadcast_btn"):
                    if broadcast_text:
                        sent_count = st.session_state.server.broadcast_message(f"[BROADCAST] {broadcast_text}")
                        if sent_count > 0:
                            st.success(f"Broadcast terkirim ke {sent_count} client(s)")
                        else:
                            st.warning("Tidak ada client yang terhubung")
                        time.sleep(0.1)
                        st.rerun()
                    else:
                        st.warning("Masukkan pesan terlebih dahulu")
            
            # Server messages - Real-time update
            st.subheader("Server Log")
            col1, col2 = st.columns([4, 1])
            with col2:
                if st.button("🗑️ Clear Log", key="clear_server_log_btn"):
                    st.session_state.server.messages = []
                    st.rerun()
            
            messages = st.session_state.server.get_messages()
            messages_container = st.container()
            
            with messages_container:
                if messages:
                    # Show last 15 messages
                    for msg in reversed(messages[-15:]):
                        if msg['type'] == 'connection':
                            st.success(f"[{msg['timestamp']}] {msg['message']}")
                        elif msg['type'] == 'disconnection':
                            st.warning(f"[{msg['timestamp']}] {msg['message']}")
                        else:
                            st.info(f"[{msg['timestamp']}] {msg['message']}")
                else:
                    st.info("Belum ada aktivitas server")
        else:
            st.warning("Server tidak aktif")
    
    with tab2:
        st.header("Client Connection")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            client_host = st.text_input("Server Host", value=DEFAULT_HOST, key="client_host_input")
            client_port = st.number_input("Server Port", min_value=1024, max_value=65535, value=DEFAULT_PORT, key="client_port_input")
        
        with col2:
            st.write("")
            st.write("")
            if st.session_state.client is None:
                if st.button("🔗 Connect", type="primary", key="connect_client_btn"):
                    client = RealtimeClient()
                    success, message = client.connect(client_host, int(client_port))
                    if success:
                        st.session_state.client = client
                        st.success(message)
                        time.sleep(0.1)
                        st.rerun()
                    else:
                        st.error(message)
            else:
                connection_status = "🔗 Connected" if st.session_state.client.connected else "❌ Disconnected"
                if st.button(f"🔌 Disconnect ({connection_status})", type="secondary", key="disconnect_client_btn"):
                    st.session_state.client.disconnect()
                    st.session_state.client = None
                    st.success("Terputus dari server")
                    time.sleep(0.1)
                    st.rerun()
        
        # Client interface
        if st.session_state.client:
            if st.session_state.client.connected:
                st.success(f"✅ Terhubung ke {client_host}:{client_port}")
                
                # Send message
                st.subheader("Send Message")
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    # Use unique key and no session_state modification
                    message_input = st.text_input("Pesan:", key="client_message_input", placeholder="Ketik pesan...")
                
                with col2:
                    st.write("")
                    if st.button("📤 Send", key="send_message_btn"):
                        if message_input:
                            success, result = st.session_state.client.send_message(message_input)
                            if success:
                                st.success("Terkirim!")
                                time.sleep(0.1)
                                st.rerun()
                            else:
                                st.error(result)
                        else:
                            st.warning("Masukkan pesan terlebih dahulu")
                
                # Messages - Real-time update
                st.subheader("Messages")
                col1, col2 = st.columns([4, 1])
                with col2:
                    if st.button("🗑️ Clear", key="clear_client_messages_btn"):
                        st.session_state.client.clear_messages()
                        st.rerun()
                
                messages = st.session_state.client.get_messages()
                messages_container = st.container()
                
                with messages_container:
                    if messages:
                        # Show last 15 messages
                        for msg in reversed(messages[-15:]):
                            if msg['type'] == 'sent':
                                st.info(f"[{msg['timestamp']}] {msg['message']}")
                            else:
                                st.success(f"[{msg['timestamp']}] {msg['message']}")
                    else:
                        st.info("Belum ada pesan")
            else:
                st.error("❌ Koneksi terputus")
                if st.button("🔄 Reconnect", key="reconnect_btn"):
                    st.session_state.client = None
                    st.rerun()
        else:
            st.warning("Tidak terhubung ke server")
    
    # Auto-refresh untuk real-time updates
    if st.session_state.auto_refresh:
        time.sleep(1)  # Refresh every 1 second
        st.rerun()
    else:
        # Manual refresh button
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("🔄 Manual Refresh", key="manual_refresh_btn"):
                st.rerun()

if __name__ == "__main__":
    main()
