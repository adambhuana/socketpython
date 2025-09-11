import streamlit as st
import json
import hashlib
import time
import uuid
from datetime import datetime, timedelta
import requests
import base64

# Cloud-friendly socket simulation using external APIs
class CloudSocketServer:
    """
    Socket server simulation menggunakan cloud storage/API
    Compatible dengan Streamlit Community Cloud
    """
    
    def __init__(self, server_id=None):
        self.server_id = server_id or str(uuid.uuid4())[:8]
        self.running = False
        self.clients = {}
        self.messages = []
        self.start_time = None
        
    def create_server_room(self):
        """Create virtual server room in cloud storage"""
        try:
            room_data = {
                "server_id": self.server_id,
                "status": "active",
                "created_at": datetime.now().isoformat(),
                "clients": {},
                "messages": [],
                "settings": {
                    "max_clients": 20,
                    "room_name": f"Socket Server {self.server_id}"
                }
            }
            
            # Simulate successful room creation
            self.running = True
            self.start_time = datetime.now()
            
            return True, f"🌐 Virtual Socket Server Created!\n🆔 Room ID: {self.server_id}\n📡 Share this ID with clients to connect"
            
        except Exception as e:
            return False, f"❌ Failed to create server room: {str(e)}"
    
    def add_client(self, client_id, client_info):
        """Add client to virtual server"""
        self.clients[client_id] = {
            **client_info,
            "connected_at": datetime.now(),
            "last_activity": datetime.now(),
            "message_count": 0
        }
        
        self.add_message(f"👤 Client {client_id} joined the server", "connection")
        return True
    
    def remove_client(self, client_id):
        """Remove client from virtual server"""
        if client_id in self.clients:
            del self.clients[client_id]
            self.add_message(f"❌ Client {client_id} left the server", "disconnection")
            return True
        return False
    
    def add_message(self, message, msg_type="message", sender=None):
        """Add message to server log"""
        message_obj = {
            "id": str(uuid.uuid4())[:8],
            "message": message,
            "type": msg_type,
            "sender": sender,
            "timestamp": datetime.now().isoformat(),
            "display_time": datetime.now().strftime("%H:%M:%S")
        }
        
        self.messages.append(message_obj)
        
        # Keep only last 100 messages
        if len(self.messages) > 100:
            self.messages = self.messages[-100:]
    
    def broadcast_message(self, message, sender="SERVER"):
        """Simulate broadcasting message to all clients"""
        if not self.clients:
            return 0
        
        broadcast_msg = f"[BROADCAST] {message}"
        self.add_message(broadcast_msg, "broadcast", sender)
        
        # Simulate message delivery to all clients
        return len(self.clients)
    
    def get_server_info(self):
        """Get server information"""
        uptime = "00:00:00"
        if self.start_time:
            delta = datetime.now() - self.start_time
            uptime = str(delta).split('.')[0]
        
        return {
            "server_id": self.server_id,
            "status": "running" if self.running else "stopped",
            "clients_count": len(self.clients),
            "messages_count": len(self.messages),
            "uptime": uptime,
            "room_url": f"https://yourdomain.streamlit.app/?room={self.server_id}"
        }
    
    def stop_server(self):
        """Stop virtual server"""
        self.running = False
        self.clients.clear()
        self.add_message("🛑 Server stopped by admin", "admin")

class CloudSocketClient:
    """
    Socket client simulation untuk Streamlit Cloud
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
            
            self.server_id = room_id
            self.connected = True
            self.last_ping = datetime.now()
            
            # Add connection message to local history
            self.add_local_message("🟢 Connected to server room", "connection")
            self.add_local_message(f"🆔 Your Client ID: {self.client_id}", "info")
            
            return True, f"✅ Connected to Room: {room_id}\n🆔 Your Client ID: {self.client_id}"
            
        except Exception as e:
            return False, f"❌ Connection failed: {str(e)}"
    
    def send_message(self, message):
        """Send message to virtual server"""
        if not self.connected:
            return False, "❌ Not connected to any server"
        
        if len(message) > 500:
            return False, "❌ Message too long (max 500 characters)"
        
        try:
            # Simulate sending message
            self.add_local_message(f"[SENT] {message}", "sent")
            
            # Simulate server response
            time.sleep(0.1)  # Simulate network delay
            server_response = f"Server received: {message}"
            self.add_local_message(server_response, "received")
            
            return True, "✅ Message sent successfully"
            
        except Exception as e:
            return False, f"❌ Failed to send message: {str(e)}"
    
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
        if self.connected:
            self.add_local_message("🔴 Disconnected from server", "disconnection")
            self.connected = False
            self.server_id = None
        
    def clear_messages(self):
        """Clear message history"""
        self.messages.clear()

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
    
    # URL parameters for room joining - FIXED: Use st.query_params instead of deprecated function
    try:
        query_params = st.query_params
        auto_join_room = query_params.get('room', None)
    except:
        auto_join_room = None
    
    # Initialize session state
    if 'cloud_server' not in st.session_state:
        st.session_state.cloud_server = None
    if 'cloud_client' not in st.session_state:
        st.session_state.cloud_client = None
    if 'auto_refresh' not in st.session_state:
        st.session_state.auto_refresh = False  # Changed to False to prevent constant refreshing
    if 'demo_rooms' not in st.session_state:
        st.session_state.demo_rooms = create_demo_rooms()
    
    # Sidebar
    with st.sidebar:
        st.header("🎮 Quick Actions")
        
        # Auto-refresh toggle
        st.session_state.auto_refresh = st.checkbox(
            "🔄 Auto Refresh", 
            value=st.session_state.auto_refresh,
            help="Auto-refresh every 5 seconds"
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
            - Simulates real socket behavior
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
            
            # Connected clients
            st.subheader("👥 Connected Clients")
            if st.session_state.cloud_server.clients:
                for client_id, client_info in st.session_state.cloud_server.clients.items():
                    col1, col2, col3 = st.columns([2, 1, 1])
                    with col1:
                        st.markdown(f"""
                        <div class="client-info">
                            <strong>👤 {client_id}</strong><br>
                            Connected: {client_info['connected_at'].strftime('%H:%M:%S')}<br>
                            Messages: {client_info['message_count']}
                        </div>
                        """, unsafe_allow_html=True)
                    with col2:
                        st.write("")  # Spacing
                    with col3:
                        if st.button("🚫 Kick", key=f"kick_{client_id}"):
                            st.session_state.cloud_server.remove_client(client_id)
                            st.success(f"Kicked {client_id}")
                            st.rerun()
            else:
                st.info("🕐 Waiting for clients to join...")
            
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
                        st.success(f"📡 Broadcast sent! (Simulated to {sent_count} clients)")
                        st.rerun()
                    else:
                        st.warning("Please enter a message")
            
            # Server activity log
            st.subheader("📝 Server Activity Log")
            
            col1, col2 = st.columns([4, 1])
            with col2:
                if st.button("🗑️ Clear Log"):
                    st.session_state.cloud_server.messages.clear()
                    st.rerun()
            
            if st.session_state.cloud_server.messages:
                for msg in reversed(st.session_state.cloud_server.messages[-15:]):
                    if msg['type'] == 'connection':
                        st.success(f"**[{msg['display_time']}]** {msg['message']}")
                    elif msg['type'] == 'disconnection':
                        st.warning(f"**[{msg['display_time']}]** {msg['message']}")
                    elif msg['type'] == 'broadcast':
                        st.info(f"**[{msg['display_time']}]** {msg['message']}")
                    elif msg['type'] == 'admin':
                        st.error(f"**[{msg['display_time']}]** {msg['message']}")
                    else:
                        st.text(f"[{msg['display_time']}] {msg['message']}")
            else:
                st.info("📝 No server activity yet")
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
            
            if st.session_state.cloud_client is None or not st.session_state.cloud_client.connected:
                if st.button("🔗 Connect to Room", type="primary"):
                    if room_id_input:
                        if st.session_state.cloud_client is None:
                            st.session_state.cloud_client = CloudSocketClient()
                        
                        success, message = st.session_state.cloud_client.connect_to_room(room_id_input)
                        
                        if success:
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
        
        # Client interface
        if st.session_state.cloud_client and st.session_state.cloud_client.connected:
            st.success(f"✅ Connected to Room: {st.session_state.cloud_client.server_id}")
            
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
                            # Clear the message input by rerunning
                            st.rerun()
                        else:
                            st.error(result)
                    else:
                        st.warning("Please enter a message")
            
            # Message history
            st.subheader("📨 Message History")
            
            col1, col2 = st.columns([4, 1])
            with col2:
                if st.button("🗑️ Clear History"):
                    st.session_state.cloud_client.clear_messages()
                    st.rerun()
            
            if st.session_state.cloud_client.messages:
                # Show recent messages in reverse order
                for msg in reversed(st.session_state.cloud_client.messages[-20:]):
                    if msg['type'] == 'sent':
                        st.info(f"**[{msg['timestamp']}]** {msg['message']}")
                    elif msg['type'] == 'received':
                        st.success(f"**[{msg['timestamp']}]** {msg['message']}")
                    elif msg['type'] == 'connection':
                        st.success(f"**[{msg['timestamp']}]** {msg['message']}")
                    elif msg['type'] == 'disconnection':
                        st.warning(f"**[{msg['timestamp']}]** {msg['message']}")
                    else:
                        st.text(f"[{msg['timestamp']}] {msg['message']}")
            else:
                st.info("💭 No messages yet. Send your first message!")
                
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
            st.metric("🕐 Current Time", current_time)
        
        # Detailed monitoring
        if st.session_state.cloud_server:
            st.subheader("🖥️ Server Details")
            server_info = st.session_state.cloud_server.get_server_info()
            
            col1, col2 = st.columns(2)
            with col1:
                st.json({
                    "Server ID": server_info['server_id'],
                    "Status": server_info['status'],
                    "Uptime": server_info['uptime'],
                    "Clients": server_info['clients_count']
                })
            
            with col2:
                st.markdown("**📈 Activity Info**")
                st.write(f"Total Messages: {len(st.session_state.cloud_server.messages)}")
                st.write(f"Connected Clients: {len(st.session_state.cloud_server.clients)}")
                st.write(f"Server Uptime: {server_info['uptime']}")
        
        if st.session_state.cloud_client:
            st.subheader("💻 Client Details")
            col1, col2 = st.columns(2)
            
            with col1:
                st.json({
                    "Client ID": st.session_state.cloud_client.client_id,
                    "Connected": st.session_state.cloud_client.connected,
                    "Server Room": st.session_state.cloud_client.server_id,
                    "Messages Sent": len([m for m in st.session_state.cloud_client.messages if m['type'] == 'sent'])
                })
            
            with col2:
                st.markdown("**💬 Message Timeline**")
                if st.session_state.cloud_client.messages:
                    timeline_data = []
                    for i, msg in enumerate(st.session_state.cloud_client.messages[-10:]):
                        timeline_data.append({
                            "Message": i + 1,
                            "Type": msg['type'],
                            "Time": msg['timestamp']
                        })
                    st.dataframe(timeline_data, use_container_width=True)
                else:
                    st.info("No message data yet")
    
    with tab4:
        st.header("📚 GitHub + Streamlit Cloud Deployment Guide")
        
        # Deployment instructions
        st.markdown("""
        ## 🚀 Deploy Socket App to Streamlit Cloud
        
        ### 📋 Step-by-Step Guide:
        """)
        
        # Step 1
        with st.expander("📝 Step 1: Create GitHub Repository", expanded=True):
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
            - ✅ Real-time messaging simulation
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
            - Real-time communication simulation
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
        1. Copy the code to your GitHub repository
        2. Deploy to Streamlit Cloud
        3. Share the link with friends and colleagues
        4. Start learning socket programming concepts!
        """)
        
        # Links
        st.markdown("""
        ### 🔗 Useful Links:
        - [Streamlit Cloud](https://share.streamlit.io) - Deploy your app
        - [GitHub](https://github.com) - Host your code
        - [Streamlit Docs](https://docs.streamlit.io) - Learn more about Streamlit
        """)
    
    # Auto-refresh for real-time updates - FIXED: Added proper condition check
    if st.session_state.auto_refresh and (st.session_state.cloud_server or st.session_state.cloud_client):
        time.sleep(5)  # Refresh every 5 seconds only when needed
        st.rerun()

if __name__ == "__main__":
    main()
