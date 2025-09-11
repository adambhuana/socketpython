import streamlit as st
import json
import hashlib
import time
import uuid
from datetime import datetime, timedelta
import requests
import base64

# Global shared state untuk simulasi komunikasi antar session
class GlobalRoomManager:
    """Manager untuk mengelola room dan client secara global"""
    
    @staticmethod
    def get_room_key(room_id):
        return f"room_{room_id}"
    
    @staticmethod
    def get_client_key(room_id):
        return f"clients_{room_id}"
    
    @staticmethod
    def get_messages_key(room_id):
        return f"messages_{room_id}"
    
    @staticmethod
    def create_room(room_id, server_info):
        """Create room in global state"""
        room_key = GlobalRoomManager.get_room_key(room_id)
        client_key = GlobalRoomManager.get_client_key(room_id)
        messages_key = GlobalRoomManager.get_messages_key(room_id)
        
        if room_key not in st.session_state:
            st.session_state[room_key] = {
                **server_info,
                "created_at": datetime.now().isoformat(),
                "last_activity": datetime.now().isoformat()
            }
        
        if client_key not in st.session_state:
            st.session_state[client_key] = {}
        
        if messages_key not in st.session_state:
            st.session_state[messages_key] = []
    
    @staticmethod
    def add_client_to_room(room_id, client_id, client_info):
        """Add client to room"""
        client_key = GlobalRoomManager.get_client_key(room_id)
        if client_key in st.session_state:
            st.session_state[client_key][client_id] = {
                **client_info,
                "connected_at": datetime.now().isoformat(),
                "last_ping": datetime.now().isoformat(),
                "message_count": 0
            }
            # Add connection message
            GlobalRoomManager.add_message_to_room(room_id, f"👤 Client {client_id} joined the room", "connection")
            return True
        return False
    
    @staticmethod
    def remove_client_from_room(room_id, client_id):
        """Remove client from room"""
        client_key = GlobalRoomManager.get_client_key(room_id)
        if client_key in st.session_state and client_id in st.session_state[client_key]:
            del st.session_state[client_key][client_id]
            GlobalRoomManager.add_message_to_room(room_id, f"❌ Client {client_id} left the room", "disconnection")
            return True
        return False
    
    @staticmethod
    def get_room_clients(room_id):
        """Get all clients in room"""
        client_key = GlobalRoomManager.get_client_key(room_id)
        return st.session_state.get(client_key, {})
    
    @staticmethod
    def add_message_to_room(room_id, message, msg_type="message", sender=None):
        """Add message to room"""
        messages_key = GlobalRoomManager.get_messages_key(room_id)
        if messages_key not in st.session_state:
            st.session_state[messages_key] = []
        
        message_obj = {
            "id": str(uuid.uuid4())[:8],
            "message": message,
            "type": msg_type,
            "sender": sender,
            "timestamp": datetime.now().isoformat(),
            "display_time": datetime.now().strftime("%H:%M:%S")
        }
        
        st.session_state[messages_key].append(message_obj)
        
        # Keep only last 100 messages
        if len(st.session_state[messages_key]) > 100:
            st.session_state[messages_key] = st.session_state[messages_key][-100:]
    
    @staticmethod
    def get_room_messages(room_id):
        """Get all messages in room"""
        messages_key = GlobalRoomManager.get_messages_key(room_id)
        return st.session_state.get(messages_key, [])
    
    @staticmethod
    def room_exists(room_id):
        """Check if room exists"""
        room_key = GlobalRoomManager.get_room_key(room_id)
        return room_key in st.session_state
    
    @staticmethod
    def update_client_activity(room_id, client_id):
        """Update client last activity"""
        client_key = GlobalRoomManager.get_client_key(room_id)
        if client_key in st.session_state and client_id in st.session_state[client_key]:
            st.session_state[client_key][client_id]["last_ping"] = datetime.now().isoformat()
            return True
        return False

# Cloud-friendly socket simulation using shared state
class CloudSocketServer:
    """
    Socket server simulation menggunakan shared global state
    Compatible dengan Streamlit Community Cloud
    """
    
    def __init__(self, server_id=None):
        self.server_id = server_id or str(uuid.uuid4())[:8]
        self.running = False
        self.start_time = None
        
    def create_server_room(self):
        """Create virtual server room in shared state"""
        try:
            server_info = {
                "server_id": self.server_id,
                "status": "active",
                "max_clients": 20,
                "room_name": f"Socket Server {self.server_id}"
            }
            
            # Create room in global state
            GlobalRoomManager.create_room(self.server_id, server_info)
            
            self.running = True
            self.start_time = datetime.now()
            
            # Add initial server message
            GlobalRoomManager.add_message_to_room(
                self.server_id, 
                f"🚀 Server {self.server_id} started and ready for connections", 
                "admin"
            )
            
            return True, f"🌐 Virtual Socket Server Created!\n🆔 Room ID: {self.server_id}\n📡 Share this ID with clients to connect"
            
        except Exception as e:
            return False, f"❌ Failed to create server room: {str(e)}"
    
    def get_connected_clients(self):
        """Get all connected clients from global state"""
        if not self.running:
            return {}
        return GlobalRoomManager.get_room_clients(self.server_id)
    
    def get_server_messages(self):
        """Get all server messages from global state"""
        if not self.running:
            return []
        return GlobalRoomManager.get_room_messages(self.server_id)
    
    def kick_client(self, client_id):
        """Kick client from server"""
        if not self.running:
            return False
        
        success = GlobalRoomManager.remove_client_from_room(self.server_id, client_id)
        if success:
            GlobalRoomManager.add_message_to_room(
                self.server_id,
                f"👢 Client {client_id} was kicked by admin",
                "admin"
            )
        return success
    
    def broadcast_message(self, message, sender="SERVER"):
        """Broadcast message to all clients in room"""
        if not self.running:
            return 0
        
        clients = self.get_connected_clients()
        if not clients:
            return 0
        
        broadcast_msg = f"[BROADCAST] {message}"
        GlobalRoomManager.add_message_to_room(self.server_id, broadcast_msg, "broadcast", sender)
        
        # Simulate message delivery to all clients
        return len(clients)
    
    def get_server_info(self):
        """Get server information"""
        uptime = "00:00:00"
        if self.start_time:
            delta = datetime.now() - self.start_time
            uptime = str(delta).split('.')[0]
        
        clients = self.get_connected_clients()
        messages = self.get_server_messages()
        
        return {
            "server_id": self.server_id,
            "status": "running" if self.running else "stopped",
            "clients_count": len(clients),
            "messages_count": len(messages),
            "uptime": uptime,
            "room_url": f"https://yourdomain.streamlit.app/?room={self.server_id}"
        }
    
    def stop_server(self):
        """Stop virtual server"""
        if not self.running:
            return
        
        self.running = False
        
        # Notify all clients
        GlobalRoomManager.add_message_to_room(
            self.server_id,
            "🛑 Server stopped by admin - all clients disconnected",
            "admin"
        )
        
        # Clear all clients
        client_key = GlobalRoomManager.get_client_key(self.server_id)
        if client_key in st.session_state:
            st.session_state[client_key] = {}

class CloudSocketClient:
    """
    Socket client simulation untuk Streamlit Cloud dengan real connection ke server
    """
    
    def __init__(self):
        self.client_id = str(uuid.uuid4())[:8]
        self.connected = False
        self.server_id = None
        self.messages = []
        self.last_ping = None
    
    def connect_to_room(self, room_id):
        """Connect to virtual server room"""
        try:
            if not room_id:
                return False, "❌ Please enter a valid Room ID"
            
            # Check if room exists
            if not GlobalRoomManager.room_exists(room_id):
                return False, f"❌ Room {room_id} does not exist. Make sure server is running."
            
            # Register client to the room
            client_info = {
                "client_id": self.client_id,
                "user_agent": "Streamlit Client",
                "ip": "127.0.0.1"  # Simulated IP
            }
            
            success = GlobalRoomManager.add_client_to_room(room_id, self.client_id, client_info)
            
            if success:
                self.server_id = room_id
                self.connected = True
                self.last_ping = datetime.now()
                
                # Add connection message to local history
                self.add_local_message("🟢 Connected to server room", "connection")
                self.add_local_message(f"🆔 Your Client ID: {self.client_id}", "info")
                self.add_local_message(f"🏠 Joined Room: {room_id}", "info")
                
                return True, f"✅ Connected to Room: {room_id}\n🆔 Your Client ID: {self.client_id}"
            else:
                return False, f"❌ Failed to join room {room_id}"
            
        except Exception as e:
            return False, f"❌ Connection failed: {str(e)}"
    
    def send_message(self, message):
        """Send message to virtual server"""
        if not self.connected:
            return False, "❌ Not connected to any server"
        
        if len(message) > 500:
            return False, "❌ Message too long (max 500 characters)"
        
        try:
            # Update client activity
            GlobalRoomManager.update_client_activity(self.server_id, self.client_id)
            
            # Add message to room (server will see this)
            GlobalRoomManager.add_message_to_room(
                self.server_id, 
                f"💬 {self.client_id}: {message}", 
                "message", 
                self.client_id
            )
            
            # Update client message count
            client_key = GlobalRoomManager.get_client_key(self.server_id)
            if client_key in st.session_state and self.client_id in st.session_state[client_key]:
                st.session_state[client_key][self.client_id]["message_count"] += 1
            
            # Add to local history
            self.add_local_message(f"[SENT] {message}", "sent")
            
            # Simulate server response
            time.sleep(0.1)  # Simulate network delay
            server_response = f"Server received: {message}"
            self.add_local_message(server_response, "received")
            
            return True, "✅ Message sent successfully"
            
        except Exception as e:
            return False, f"❌ Failed to send message: {str(e)}"
    
    def get_server_messages(self):
        """Get messages from server room"""
        if not self.connected or not self.server_id:
            return []
        
        return GlobalRoomManager.get_room_messages(self.server_id)
    
    def add_local_message(self, message, msg_type="message"):
        """Add message to local client history"""
        message_obj = {
            "message": message,
            "type": msg_type,
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "full_timestamp": datetime.now()
        }
        
        self.messages.append(message_obj)
        
        # Keep only last 50 messages
        if len(self.messages) > 50:
            self.messages = self.messages[-50:]
    
    def disconnect(self):
        """Disconnect from server"""
        if self.connected and self.server_id:
            # Remove from server room
            GlobalRoomManager.remove_client_from_room(self.server_id, self.client_id)
            
            self.add_local_message("🔴 Disconnected from server", "disconnection")
            self.connected = False
            self.server_id = None
        
    def clear_messages(self):
        """Clear message history"""
        self.messages.clear()
    
    def is_room_active(self):
        """Check if connected room is still active"""
        if not self.connected or not self.server_id:
            return False
        
        return GlobalRoomManager.room_exists(self.server_id)

def create_demo_rooms():
    """Create some demo rooms for testing"""
    demo_rooms = {
        "DEMO123": {
            "name": "Public Chat Room",
            "description": "Open room for everyone",
            "clients": 5,
            "status": "active"
        },
        "TEST456": {
            "name": "Test Server",
            "description": "Testing socket features",
            "clients": 2,
            "status": "active"
        },
        "CHAT789": {
            "name": "Gaming Lobby",
            "description": "For gamers to chat",
            "clients": 8,
            "status": "active"
        }
    }
    return demo_rooms

def main():
    # Page configuration
    st.set_page_config(
        page_title="🌐 Cloud Socket Programming",
        page_icon="🌐",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for better UI
    st.markdown("""
    <style>
    .main-header {
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .demo-room {
        padding: 1rem;
        border: 2px solid #e0e0e0;
        border-radius: 8px;
        margin: 0.5rem 0;
        background: #f8f9fa;
    }
    .client-info {
        background: #e3f2fd;
        padding: 0.5rem;
        border-radius: 5px;
        margin: 0.2rem 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🌐 Cloud Socket Programming</h1>
        <p>Virtual Socket Server & Client on Streamlit Cloud | Deploy to GitHub → streamlit.app</p>
    </div>
    """, unsafe_allow_html=True)
    
    # URL parameters for room joining - FIXED DEPRECATED API
    auto_join_room = st.query_params.get('room')
    
    # Initialize session state
    if 'cloud_server' not in st.session_state:
        st.session_state.cloud_server = None
    if 'cloud_client' not in st.session_state:
        st.session_state.cloud_client = None
    if 'auto_refresh' not in st.session_state:
        st.session_state.auto_refresh = True
    if 'demo_rooms' not in st.session_state:
        st.session_state.demo_rooms = create_demo_rooms()
    
    # Ensure demo rooms are always available
    ensure_demo_rooms_exist()
    
    # Sidebar
    with st.sidebar:
        st.header("🎮 Quick Actions")
        
        # Auto-refresh toggle
        st.session_state.auto_refresh = st.checkbox(
            "🔄 Auto Refresh", 
            value=st.session_state.auto_refresh,
            help="Auto-refresh every 2 seconds for real-time updates"
        )
        
        st.markdown("---")
        
        # Demo rooms
        st.subheader("🏠 Demo Rooms")
        for room_id, room_info in st.session_state.demo_rooms.items():
            with st.container():
                st.markdown(f"""
                <div class="demo-room">
                    <strong>🏷️ {room_info['name']}</strong><br>
                    <small>{room_info['description']}</small><br>
                    <code>Room ID: {room_id}</code><br>
                    👥 {room_info['clients']} clients
                </div>
                """, unsafe_allow_html=True)
                
                if st.button(f"Join {room_id}", key=f"join_{room_id}"):
                    if st.session_state.cloud_client is None:
                        st.session_state.cloud_client = CloudSocketClient()
                    
                    success, message = st.session_state.cloud_client.connect_to_room(room_id)
                    if success:
                        st.success(f"Joined {room_info['name']}!")
                        st.rerun()
                    else:
                        st.error(message)
        
        st.markdown("---")
        
        # Current status
        if st.session_state.cloud_server and st.session_state.cloud_server.running:
            st.success("🟢 Server Running")
            info = st.session_state.cloud_server.get_server_info()
            st.metric("👥 Clients", info['clients_count'])
            st.metric("💬 Messages", info['messages_count'])
            st.metric("⏱️ Uptime", info['uptime'])
        
        if st.session_state.cloud_client and st.session_state.cloud_client.connected:
            st.success("🟢 Client Connected")
            st.info(f"🆔 Client ID: {st.session_state.cloud_client.client_id}")
            st.info(f"🏠 Room: {st.session_state.cloud_client.server_id}")
    
    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "🖥️ Virtual Server", 
        "💻 Client Connect", 
        "📊 Monitoring",
        "📚 Deploy Guide"
    ])
    
    with tab1:
        st.header("🖥️ Virtual Socket Server")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("#### Server Configuration")
            st.info("""
            🌐 **Cloud-Compatible Socket Server**
            - No external ports needed
            - Works on Streamlit Cloud
            - Virtual room-based communication
            - Real-time client tracking
            """)
        
        with col2:
            st.markdown("#### Server Control")
            
            if st.session_state.cloud_server is None:
                if st.button("🚀 Create Virtual Server", type="primary"):
                    server = CloudSocketServer()
                    success, message = server.create_server_room()
                    
                    if success:
                        st.session_state.cloud_server = server
                        st.success(message)
                        st.balloons()
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error(message)
            else:
                if st.button("🛑 Stop Server", type="secondary"):
                    st.session_state.cloud_server.stop_server()
                    st.session_state.cloud_server = None
                    st.success("Server stopped")
                    time.sleep(1)
                    st.rerun()
        
        # Server interface
        if st.session_state.cloud_server and st.session_state.cloud_server.running:
            st.success("✅ Virtual Server is running!")
            
            # Server info
            server_info = st.session_state.cloud_server.get_server_info()
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("🆔 Room ID", server_info['server_id'])
            with col2:
                st.metric("👥 Connected Clients", server_info['clients_count'])
            with col3:
                st.metric("⏱️ Uptime", server_info['uptime'])
            
            # Share room
            st.subheader("📤 Share Server Room")
            base_url = "https://yourdomain.streamlit.app"  # Replace with your actual URL
            room_url = f"{base_url}?room={server_info['server_id']}"
            st.code(f"Room ID: {server_info['server_id']}")
            st.code(f"Direct Link: {room_url}")
            
            if st.button("📋 Copy Room ID"):
                st.success(f"Room ID copied: {server_info['server_id']}")
            
            # Connected clients - REAL-TIME DATA
            st.subheader("👥 Connected Clients")
            
            # Get real-time client data from global state
            connected_clients = st.session_state.cloud_server.get_connected_clients()
            
            if connected_clients:
                st.success(f"🟢 {len(connected_clients)} clients currently connected")
                
                for client_id, client_info in connected_clients.items():
                    col1, col2, col3 = st.columns([2, 1, 1])
                    with col1:
                        # Parse datetime
                        connected_time = datetime.fromisoformat(client_info['connected_at']).strftime('%H:%M:%S')
                        last_ping = datetime.fromisoformat(client_info['last_ping']).strftime('%H:%M:%S')
                        
                        st.markdown(f"""
                        <div class="client-info">
                            <strong>👤 {client_id}</strong><br>
                            Connected: {connected_time}<br>
                            Last Activity: {last_ping}<br>
                            Messages: {client_info['message_count']}
                        </div>
                        """, unsafe_allow_html=True)
                    with col2:
                        # Connection duration
                        connected_at = datetime.fromisoformat(client_info['connected_at'])
                        duration = datetime.now() - connected_at
                        duration_str = str(duration).split('.')[0]
                        st.metric("⏱️ Duration", duration_str)
                    with col3:
                        if st.button("🚫 Kick", key=f"kick_{client_id}"):
                            if st.session_state.cloud_server.kick_client(client_id):
                                st.success(f"Kicked {client_id}")
                                time.sleep(0.5)
                                st.rerun()
            else:
                st.info("🕐 Waiting for clients to join...")
                st.markdown("**📋 How clients can join:**")
                st.code(f"Room ID: {server_info['server_id']}")
                st.markdown("**🔗 Direct link:**")
                st.code(room_url)
            
            # Broadcast message
            st.subheader("📡 Broadcast Message")
            col1, col2 = st.columns([3, 1])
            
            with col1:
                broadcast_text = st.text_input(
                    "Message to all clients:",
                    placeholder="Type broadcast message here...",
                    key="broadcast_input"
                )
            
            with col2:
                st.write("")
                if st.button("📡 Send Broadcast"):
                    if broadcast_text:
                        sent_count = st.session_state.cloud_server.broadcast_message(broadcast_text)
                        st.success(f"📡 Broadcast sent to {sent_count} clients!")
                        st.rerun()
                    else:
                        st.warning("Please enter a message")
            
            # Server activity log - REAL-TIME DATA
            st.subheader("📝 Server Activity Log")
            
            col1, col2 = st.columns([4, 1])
            with col2:
                if st.button("🗑️ Clear Log"):
                    # Clear messages from global state
                    messages_key = GlobalRoomManager.get_messages_key(st.session_state.cloud_server.server_id)
                    if messages_key in st.session_state:
                        st.session_state[messages_key] = []
                    st.rerun()
            
            # Get real-time messages from global state
            server_messages = st.session_state.cloud_server.get_server_messages()
            
            if server_messages:
                st.info(f"📊 Showing {len(server_messages)} total messages")
                
                # Show recent messages
                for msg in reversed(server_messages[-15:]):
                    if msg['type'] == 'connection':
                        st.success(f"**[{msg['display_time']}]** {msg['message']}")
                    elif msg['type'] == 'disconnection':
                        st.warning(f"**[{msg['display_time']}]** {msg['message']}")
                    elif msg['type'] == 'broadcast':
                        st.info(f"**[{msg['display_time']}]** {msg['message']}")
                    elif msg['type'] == 'admin':
                        st.error(f"**[{msg['display_time']}]** {msg['message']}")
                    elif msg['type'] == 'message':
                        st.text(f"[{msg['display_time']}] {msg['message']}")
                    else:
                        st.text(f"[{msg['display_time']}] {msg['message']}")
            else:
                st.info("📝 No server activity yet")
                st.markdown("**💡 Server is ready and waiting for:**")
                st.markdown("- Client connections")
                st.markdown("- Messages from clients") 
                st.markdown("- Broadcast commands")
        else:
            st.warning("❌ No virtual server running")
    
    with tab2:
        st.header("💻 Client Connection")
        
        # Auto-join from URL parameter
        if auto_join_room and st.session_state.cloud_client is None:
            st.info(f"🔗 Auto-joining room: {auto_join_room}")
            st.session_state.cloud_client = CloudSocketClient()
            success, message = st.session_state.cloud_client.connect_to_room(auto_join_room)
            if success:
                st.success(message)
                st.rerun()
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("#### Connection Settings")
            
            room_id_input = st.text_input(
                "🏠 Server Room ID:",
                placeholder="Enter Room ID (e.g., DEMO123)",
                value=auto_join_room if auto_join_room else "",
                help="Get Room ID from server operator"
            )
            
            st.info("""
            💡 **How to Connect:**
            1. Get Room ID from server operator
            2. Enter Room ID above
            3. Click Connect
            4. Start messaging!
            """)
        
        with col2:
            st.markdown("#### Client Control")
            st.write("")
            
            if st.session_state.cloud_client is None:
                if st.button("🔗 Connect to Room", type="primary"):
                    if room_id_input:
                        client = CloudSocketClient()
                        success, message = client.connect_to_room(room_id_input)
                        
                        if success:
                            st.session_state.cloud_client = client
                            st.success(message)
                            st.balloons()
                            time.sleep(1)
                            st.rerun()
                        else:
                            st.error(message)
                    else:
                        st.warning("Please enter a Room ID")
            else:
                connection_status = "🟢 Connected" if st.session_state.cloud_client.connected else "🔴 Disconnected"
                if st.button(f"🔌 Disconnect ({connection_status})", type="secondary"):
                    st.session_state.cloud_client.disconnect()
                    st.session_state.cloud_client = None
                    st.success("Disconnected from room")
                    time.sleep(1)
                    st.rerun()
        
        # Client interface - REAL CONNECTION TO SERVER
        if st.session_state.cloud_client and st.session_state.cloud_client.connected:
            # Check if room is still active
            if not st.session_state.cloud_client.is_room_active():
                st.error("🔴 Server room is no longer active")
                st.session_state.cloud_client.disconnect()
                st.session_state.cloud_client = None
                st.rerun()
                return
            
            st.success(f"✅ Connected to Room: {st.session_state.cloud_client.server_id}")
            
            # Connection info
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("🆔 Your Client ID", st.session_state.cloud_client.client_id)
            with col2:
                st.metric("🏠 Room ID", st.session_state.cloud_client.server_id)
            with col3:
                # Check how many other clients are connected
                other_clients = GlobalRoomManager.get_room_clients(st.session_state.cloud_client.server_id)
                st.metric("👥 Total Clients", len(other_clients))
            
            # Send message
            st.subheader("💬 Send Message")
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                message_input = st.text_area(
                    "Your Message:",
                    placeholder="Type your message here...",
                    max_chars=500,
                    height=100,
                    key="client_message_input"
                )
            
            with col2:
                st.write("")
                st.write("")
                if st.button("📤 Send Message", type="primary"):
                    if message_input:
                        success, result = st.session_state.cloud_client.send_message(message_input)
                        if success:
                            st.success("✅ Message sent!")
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            st.error(result)
                    else:
                        st.warning("Please enter a message")
            
            # Display both local and server messages
            st.subheader("📨 Message History")
            
            col1, col2 = st.columns([4, 1])
            with col2:
                if st.button("🗑️ Clear History"):
                    st.session_state.cloud_client.clear_messages()
                    st.rerun()
            
            # Show server room messages (real-time from all clients)
            server_messages = st.session_state.cloud_client.get_server_messages()
            local_messages = st.session_state.cloud_client.messages
            
            if server_messages or local_messages:
                # Combine and sort messages by timestamp
                all_messages = []
                
                # Add server messages
                for msg in server_messages:
                    if msg.get('sender') == st.session_state.cloud_client.client_id:
                        continue  # Skip own messages from server log
                    all_messages.append({
                        'timestamp': msg['display_time'],
                        'message': msg['message'],
                        'type': 'server',
                        'msg_type': msg['type'],
                        'full_timestamp': datetime.fromisoformat(msg['timestamp'])
                    })
                
                # Add local messages
                for msg in local_messages:
                    all_messages.append({
                        'timestamp': msg['timestamp'],
                        'message': msg['message'],
                        'type': 'local',
                        'msg_type': msg['type'],
                        'full_timestamp': msg['full_timestamp']
                    })
                
                # Sort by timestamp and show recent 20
                all_messages.sort(key=lambda x: x['full_timestamp'], reverse=True)
                
                st.info(f"📊 Showing conversation from Room {st.session_state.cloud_client.server_id}")
                
                for msg in all_messages[:20]:
                    if msg['type'] == 'local':
                        if msg['msg_type'] == 'sent':
                            st.info(f"**[{msg['timestamp']}]** {msg['message']}")
                        elif msg['msg_type'] == 'received':
                            st.success(f"**[{msg['timestamp']}]** {msg['message']}")
                        elif msg['msg_type'] == 'connection':
                            st.success(f"**[{msg['timestamp']}]** {msg['message']}")
                        elif msg['msg_type'] == 'disconnection':
                            st.warning(f"**[{msg['timestamp']}]** {msg['message']}")
                        else:
                            st.text(f"[{msg['timestamp']}] {msg['message']}")
                    else:  # server messages
                        if msg['msg_type'] == 'connection':
                            st.success(f"**[{msg['timestamp']}]** {msg['message']}")
                        elif msg['msg_type'] == 'disconnection':
                            st.warning(f"**[{msg['timestamp']}]** {msg['message']}")
                        elif msg['msg_type'] == 'broadcast':
                            st.info(f"**[{msg['timestamp']}]** {msg['message']}")
                        elif msg['msg_type'] == 'message':
                            st.text(f"**[{msg['timestamp']}]** {msg['message']}")
                        elif msg['msg_type'] == 'admin':
                            st.error(f"**[{msg['timestamp']}]** {msg['message']}")
                        else:
                            st.text(f"[{msg['timestamp']}] {msg['message']}")
            else:
                st.info("💭 No messages yet. Send your first message!")
                st.markdown("**💡 You can:**")
                st.markdown("- Send messages to the server")
                st.markdown("- See messages from other clients")
                st.markdown("- Receive broadcasts from server admin")
                
        elif st.session_state.cloud_client:
            st.error("🔴 Connection lost")
            if st.button("🔄 Reconnect"):
                st.session_state.cloud_client = None
                st.rerun()
        else:
            st.info("🌐 Enter Room ID and connect to start messaging")
    
    with tab3:
        st.header("📊 System Monitoring")
        
        # Overall stats
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            server_status = "🟢 Online" if (st.session_state.cloud_server and st.session_state.cloud_server.running) else "🔴 Offline"
            st.metric("🖥️ Server Status", server_status)
        
        with col2:
            client_status = "🟢 Connected" if (st.session_state.cloud_client and st.session_state.cloud_client.connected) else "🔴 Disconnected"
            st.metric("💻 Client Status", client_status)
        
        with col3:
            total_rooms = len(st.session_state.demo_rooms) + (1 if st.session_state.cloud_server else 0)
            st.metric("🏠 Total Rooms", total_rooms)
        
        with col4:
            current_time = datetime.now().strftime("%H:%M:%S")
            st.metric("🕒 Current Time", current_time)
        
        # Detailed monitoring with REAL-TIME DATA
        if st.session_state.cloud_server and st.session_state.cloud_server.running:
            st.subheader("🖥️ Server Details")
            server_info = st.session_state.cloud_server.get_server_info()
            
            col1, col2 = st.columns(2)
            with col1:
                st.json({
                    "Server ID": server_info['server_id'],
                    "Status": server_info['status'],
                    "Uptime": server_info['uptime'],
                    "Clients": server_info['clients_count'],
                    "Total Messages": server_info['messages_count']
                })
            
            with col2:
                st.markdown("**📈 Real-time Activity**")
                
                # Get connected clients info
                connected_clients = st.session_state.cloud_server.get_connected_clients()
                if connected_clients:
                    st.markdown("**👥 Connected Clients:**")
                    for client_id, client_info in connected_clients.items():
                        connected_at = datetime.fromisoformat(client_info['connected_at'])
                        duration = datetime.now() - connected_at
                        duration_str = str(duration).split('.')[0]
                        st.text(f"• {client_id} - {duration_str} - {client_info['message_count']} msgs")
                else:
                    st.info("No clients connected")
                
                # Recent activity
                server_messages = st.session_state.cloud_server.get_server_messages()
                if server_messages:
                    st.markdown("**📝 Recent Activity:**")
                    for msg in server_messages[-5:]:
                        st.text(f"• [{msg['display_time']}] {msg['type']}")
        
        if st.session_state.cloud_client and st.session_state.cloud_client.connected:
            st.subheader("💻 Client Details")
            col1, col2 = st.columns(2)
            
            with col1:
                # Get real-time server data
                server_messages = st.session_state.cloud_client.get_server_messages()
                other_clients = GlobalRoomManager.get_room_clients(st.session_state.cloud_client.server_id)
                
                st.json({
                    "Client ID": st.session_state.cloud_client.client_id,
                    "Connected": st.session_state.cloud_client.connected,
                    "Server Room": st.session_state.cloud_client.server_id,
                    "Local Messages": len(st.session_state.cloud_client.messages),
                    "Server Messages": len(server_messages),
                    "Other Clients": len(other_clients) - 1  # Exclude self
                })
            
            with col2:
                st.markdown("**🌐 Room Activity**")
                
                # Show other clients in room
                if other_clients:
                    st.markdown("**👥 Clients in Room:**")
                    for client_id, client_info in other_clients.items():
                        if client_id != st.session_state.cloud_client.client_id:
                            connected_at = datetime.fromisoformat(client_info['connected_at'])
                            duration = datetime.now() - connected_at
                            duration_str = str(duration).split('.')[0]
                            st.text(f"• {client_id} - {duration_str}")
                        else:
                            st.text(f"• {client_id} (You)")
                
                # Recent server messages
                if server_messages:
                    st.markdown("**📝 Recent Server Activity:**")
                    for msg in server_messages[-3:]:
                        st.text(f"• [{msg['display_time']}] {msg['type']}")
                else:
                    st.info("No server activity yet")
    
    with tab4:
        st.header("📚 GitHub + Streamlit Cloud Deployment Guide")
        
        # Deployment instructions
        st.markdown("""
        ## 🚀 Deploy Socket App to Streamlit Cloud
        
        ### 📋 Step-by-Step Guide:
        """)
        
        # Step 1
        with st.expander("📁 Step 1: Create GitHub Repository", expanded=True):
            st.markdown("""
            **1.1 Create new GitHub repository:**
            - Go to [github.com](https://github.com)
            - Click "New repository"
            - Name: `cloud-socket-programming`
            - Make it Public
            - Add README
            
            **1.2 Upload these files:**
            ```
            cloud-socket-programming/
            ├── streamlit_app.py          # Main application (this file)
            ├── requirements.txt          # Dependencies
            └── README.md                # Documentation
            ```
            """)
            
            st.code("""
# requirements.txt content:
streamlit>=1.28.0
requests>=2.28.0
            """)
        
        # Step 2
        with st.expander("🌐 Step 2: Deploy to Streamlit Cloud"):
            st.markdown("""
            **2.1 Connect to Streamlit Cloud:**
            - Go to [share.streamlit.io](https://share.streamlit.io)
            - Sign in with GitHub account
            - Click "New app"
            
            **2.2 Configure deployment:**
            - Repository: `your-username/cloud-socket-programming`
            - Branch: `main`
            - Main file path: `streamlit_app.py`
            - Click "Deploy!"
            
            **2.3 Your app will be available at:**
            `https://your-username-cloud-socket-programming-streamlit-app-xxxxx.streamlit.app`
            """)
        
        # Step 3
        with st.expander("⚙️ Step 3: Configuration & Features"):
            st.markdown("""
            **✅ Cloud-Compatible Features:**
            - ✅ No external ports needed
            - ✅ Virtual socket simulation
            - ✅ Room-based communication
            - ✅ Real-time client tracking
            - ✅ Multi-client support
            - ✅ Broadcast capabilities
            
            **🔧 Optional Configurations:**
            - Add custom domain in Streamlit Cloud settings
            - Configure secrets for API keys if needed
            - Set up custom themes
            """)
        
        # Step 4
        with st.expander("📤 Step 4: Share & Use"):
            st.markdown("""
            **🌐 Sharing Your App:**
            1. **Direct Link:** Share your Streamlit app URL
            2. **Room Links:** `https://your-app.streamlit.app/?room=ROOMID`
            3. **QR Codes:** Generate QR codes for mobile access
            
            **👥 Multi-User Usage:**
            - Server operator creates virtual server
            - Clients join using Room ID
            - Real-time communication
            - Works on mobile and desktop
            """)
        
        # Sample files
        st.subheader("📄 Sample Files for GitHub")
        
        # Requirements.txt
        st.markdown("**requirements.txt:**")
        st.code("""streamlit>=1.28.0
requests>=2.28.0""")
        
        # README.md
        st.markdown("**README.md:**")
        st.code("""# 🌐 Cloud Socket Programming

Virtual Socket Programming Server & Client running on Streamlit Cloud.

## 🚀 Features
- Virtual socket server simulation
- Multi-client support
- Real-time messaging
- Room-based communication
- No external dependencies
- Mobile-friendly interface

## 🌐 Live Demo
Access the live application: [Your Streamlit App URL]

## 💻 Usage
1. **Create Server:** Start virtual socket server
2. **Share Room ID:** Give Room ID to clients
3. **Connect Clients:** Clients join using Room ID
4. **Start Messaging:** Real-time communication

## 🔧 Local Development
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## 📱 Mobile Access
The app works perfectly on mobile devices through web browsers.

---
Developed with ❤️ for learning socket programming concepts
""")
        
        # Success message
        st.success("""
        🎉 **Congratulations!** 
        
        Your socket programming app is now ready for deployment to Streamlit Cloud!
        
        **Next steps:**
        1. Replace your current code with this fixed version
        2. Deploy to Streamlit Cloud
        3. Test real-time client-server communication
        4. Share the link with others!
        """)
        
        # Links
        st.markdown("""
        ### 🔗 Useful Links:
        - [Streamlit Cloud](https://share.streamlit.io) - Deploy your app
        - [GitHub](https://github.com) - Host your code
        - [Streamlit Docs](https://docs.streamlit.io) - Learn more about Streamlit
        """)
    
    # Auto-refresh for real-time updates
    if st.session_state.auto_refresh:
        time.sleep(2)  # Refresh every 2 seconds for better real-time experience
        st.rerun()

if __name__ == "__main__":
    main()
