import streamlit as st
import socket
import threading
import time
import json
from datetime import datetime
import queue

# Konfigurasi default
DEFAULT_HOST = 'localhost'
DEFAULT_PORT = 8888

class SocketServer:
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.server_socket = None
        self.clients = {}
        self.running = False
        self.message_queue = queue.Queue()
        
    def start_server(self):
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            self.running = True
            
            # Thread untuk menerima koneksi
            accept_thread = threading.Thread(target=self.accept_connections)
            accept_thread.daemon = True
            accept_thread.start()
            
            return True, f"Server berhasil dimulai pada {self.host}:{self.port}"
        except Exception as e:
            return False, f"Error memulai server: {str(e)}"
    
    def accept_connections(self):
        while self.running:
            try:
                if self.server_socket:
                    client_socket, client_address = self.server_socket.accept()
                    client_id = f"{client_address[0]}:{client_address[1]}"
                    self.clients[client_id] = {
                        'socket': client_socket,
                        'address': client_address,
                        'connected_at': datetime.now()
                    }
                    
                    # Log koneksi baru
                    self.message_queue.put({
                        'type': 'connection',
                        'message': f"Client {client_id} terhubung",
                        'timestamp': datetime.now().strftime("%H:%M:%S"),
                        'client_id': client_id
                    })
                    
                    # Thread untuk handle pesan dari client ini
                    client_thread = threading.Thread(
                        target=self.handle_client, 
                        args=(client_socket, client_id)
                    )
                    client_thread.daemon = True
                    client_thread.start()
            except:
                break
    
    def handle_client(self, client_socket, client_id):
        while self.running:
            try:
                data = client_socket.recv(1024).decode('utf-8')
                if data:
                    self.message_queue.put({
                        'type': 'message',
                        'message': data,
                        'timestamp': datetime.now().strftime("%H:%M:%S"),
                        'client_id': client_id
                    })
                    
                    # Echo message kembali ke client
                    response = f"Server menerima: {data}"
                    client_socket.send(response.encode('utf-8'))
                else:
                    break
            except:
                break
        
        # Cleanup ketika client disconnect
        if client_id in self.clients:
            del self.clients[client_id]
        client_socket.close()
        
        self.message_queue.put({
            'type': 'disconnection',
            'message': f"Client {client_id} terputus",
            'timestamp': datetime.now().strftime("%H:%M:%S"),
            'client_id': client_id
        })
    
    def stop_server(self):
        self.running = False
        
        # Tutup semua client connections
        for client_id, client_info in list(self.clients.items()):
            try:
                client_info['socket'].close()
            except:
                pass
        self.clients.clear()
        
        # Tutup server socket
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
            self.server_socket = None
    
    def broadcast_message(self, message):
        """Kirim pesan ke semua client yang terhubung"""
        disconnected_clients = []
        for client_id, client_info in self.clients.items():
            try:
                client_info['socket'].send(message.encode('utf-8'))
            except:
                disconnected_clients.append(client_id)
        
        # Hapus client yang terputus
        for client_id in disconnected_clients:
            if client_id in self.clients:
                del self.clients[client_id]

class SocketClient:
    def __init__(self):
        self.client_socket = None
        self.connected = False
        self.message_queue = queue.Queue()
        
    def connect_to_server(self, host, port):
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((host, port))
            self.connected = True
            
            # Thread untuk menerima pesan dari server
            receive_thread = threading.Thread(target=self.receive_messages)
            receive_thread.daemon = True
            receive_thread.start()
            
            return True, f"Berhasil terhubung ke server {host}:{port}"
        except Exception as e:
            return False, f"Error koneksi ke server: {str(e)}"
    
    def receive_messages(self):
        while self.connected:
            try:
                if self.client_socket:
                    data = self.client_socket.recv(1024).decode('utf-8')
                    if data:
                        self.message_queue.put({
                            'message': data,
                            'timestamp': datetime.now().strftime("%H:%M:%S")
                        })
                    else:
                        break
            except:
                break
        self.connected = False
    
    def send_message(self, message):
        if self.connected and self.client_socket:
            try:
                self.client_socket.send(message.encode('utf-8'))
                return True, "Pesan terkirim"
            except Exception as e:
                return False, f"Error mengirim pesan: {str(e)}"
        return False, "Tidak terhubung ke server"
    
    def disconnect(self):
        self.connected = False
        if self.client_socket:
            try:
                self.client_socket.close()
            except:
                pass
            self.client_socket = None

def main():
    st.set_page_config(page_title="Socket Client-Server App", layout="wide")
    st.title("🌐 Socket Programming dengan Streamlit")
    st.markdown("---")
    
    # Inisialisasi session state
    if 'server' not in st.session_state:
        st.session_state.server = None
    if 'client' not in st.session_state:
        st.session_state.client = SocketClient()
    if 'server_messages' not in st.session_state:
        st.session_state.server_messages = []
    if 'client_messages' not in st.session_state:
        st.session_state.client_messages = []
    
    # Tab untuk Server dan Client
    tab1, tab2 = st.tabs(["🖥️ Server", "💻 Client"])
    
    with tab1:
        st.header("Server Management")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            server_host = st.text_input("Host", value=DEFAULT_HOST, key="server_host")
            server_port = st.number_input("Port", min_value=1024, max_value=65535, 
                                        value=DEFAULT_PORT, key="server_port")
        
        with col2:
            st.write("") # Space
            st.write("") # Space
            
            if st.session_state.server is None or not st.session_state.server.running:
                if st.button("🚀 Start Server", type="primary"):
                    st.session_state.server = SocketServer(server_host, int(server_port))
                    success, message = st.session_state.server.start_server()
                    if success:
                        st.success(message)
                    else:
                        st.error(message)
                        st.session_state.server = None
            else:
                if st.button("🛑 Stop Server", type="secondary"):
                    st.session_state.server.stop_server()
                    st.session_state.server = None
                    st.success("Server dihentikan")
        
        # Status Server
        if st.session_state.server and st.session_state.server.running:
            st.success(f"✅ Server aktif pada {server_host}:{server_port}")
            
            # Informasi client yang terhubung
            st.subheader("Connected Clients")
            if st.session_state.server.clients:
                for client_id, client_info in st.session_state.server.clients.items():
                    with st.expander(f"👤 Client: {client_id}"):
                        st.write(f"**Address:** {client_info['address']}")
                        st.write(f"**Connected at:** {client_info['connected_at'].strftime('%H:%M:%S')}")
            else:
                st.info("Tidak ada client yang terhubung")
            
            # Broadcast message
            st.subheader("Broadcast Message")
            broadcast_msg = st.text_input("Pesan untuk semua client:", key="broadcast_input")
            if st.button("📡 Broadcast"):
                if broadcast_msg and st.session_state.server.clients:
                    st.session_state.server.broadcast_message(f"[BROADCAST] {broadcast_msg}")
                    st.success(f"Pesan broadcast terkirim ke {len(st.session_state.server.clients)} client(s)")
                elif not st.session_state.server.clients:
                    st.warning("Tidak ada client yang terhubung")
            
            # Update pesan dari queue
            while not st.session_state.server.message_queue.empty():
                try:
                    msg = st.session_state.server.message_queue.get_nowait()
                    st.session_state.server_messages.append(msg)
                except:
                    break
            
            # Tampilkan log pesan
            st.subheader("Server Log")
            if st.session_state.server_messages:
                # Tampilkan 20 pesan terakhir
                recent_messages = st.session_state.server_messages[-20:]
                for msg in reversed(recent_messages):
                    if msg['type'] == 'connection':
                        st.success(f"[{msg['timestamp']}] {msg['message']}")
                    elif msg['type'] == 'disconnection':
                        st.warning(f"[{msg['timestamp']}] {msg['message']}")
                    else:
                        st.info(f"[{msg['timestamp']}] {msg['client_id']}: {msg['message']}")
            else:
                st.info("Belum ada aktivitas server")
        else:
            st.warning("Server tidak aktif")
    
    with tab2:
        st.header("Client Connection")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            client_host = st.text_input("Server Host", value=DEFAULT_HOST, key="client_host")
            client_port = st.number_input("Server Port", min_value=1024, max_value=65535, 
                                        value=DEFAULT_PORT, key="client_port")
        
        with col2:
            st.write("") # Space
            st.write("") # Space
            
            if not st.session_state.client.connected:
                if st.button("🔗 Connect", type="primary"):
                    success, message = st.session_state.client.connect_to_server(client_host, int(client_port))
                    if success:
                        st.success(message)
                    else:
                        st.error(message)
            else:
                if st.button("🔌 Disconnect", type="secondary"):
                    st.session_state.client.disconnect()
                    st.success("Terputus dari server")
        
        # Status koneksi
        if st.session_state.client.connected:
            st.success(f"✅ Terhubung ke server {client_host}:{client_port}")
            
            # Input pesan
            st.subheader("Send Message")
            col1, col2 = st.columns([4, 1])
            
            with col1:
                client_message = st.text_input("Pesan:", key="client_message")
            
            with col2:
                st.write("") # Space
                if st.button("📤 Send"):
                    if client_message:
                        success, result = st.session_state.client.send_message(client_message)
                        if success:
                            st.success("Pesan terkirim!")
                            # Clear input (hack: use session state)
                            st.session_state.client_message = ""
                        else:
                            st.error(result)
            
            # Update pesan dari queue
            while not st.session_state.client.message_queue.empty():
                try:
                    msg = st.session_state.client.message_queue.get_nowait()
                    st.session_state.client_messages.append(msg)
                except:
                    break
            
            # Tampilkan pesan yang diterima
            st.subheader("Received Messages")
            if st.session_state.client_messages:
                # Tampilkan 20 pesan terakhir
                recent_messages = st.session_state.client_messages[-20:]
                for msg in reversed(recent_messages):
                    st.info(f"[{msg['timestamp']}] {msg['message']}")
            else:
                st.info("Belum ada pesan yang diterima")
        else:
            st.warning("Tidak terhubung ke server")
    
    # Auto refresh every 2 seconds
    time.sleep(2)
    st.rerun()

if __name__ == "__main__":
    main()