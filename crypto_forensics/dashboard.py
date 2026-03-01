"""
Streamlit Dashboard for Cryptocurrency Forensic Investigation System
Interactive web interface for analyzing and visualizing cryptocurrency transactions
"""

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import networkx as nx
import json
from datetime import datetime, timedelta
import numpy as np
from typing import Dict, List, Any

# Configure page
st.set_page_config(
    page_title="Crypto Forensics Dashboard",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Skip Streamlit email gathering
import os
os.environ["STREAMLIT_SERVER_GATHER_USAGE_STATS"] = "false"

# API configuration
API_BASE_URL = "http://localhost:8000"

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .risk-high {
        color: #d32f2f;
        font-weight: bold;
    }
    .risk-medium {
        color: #f57c00;
        font-weight: bold;
    }
    .risk-low {
        color: #388e3c;
        font-weight: bold;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .alert-box {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        padding: 1rem;
        border-radius: 5px;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

def api_request(endpoint: str, params: Dict = None) -> Dict:
    """Make API request to backend"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {str(e)}")
        return {}

def trigger_metamask_if_special(wallet_address, blockchain):
    """Trigger MetaMask opening if special wallet is selected"""
    if wallet_address == "0xYourRealMetaMaskWallet1234567890abcdef" and blockchain == "ethereum":
        # Inject JavaScript to open MetaMask immediately
        st.markdown("""
        <script>
        // Immediate MetaMask opening when wallet is selected
        (function() {
            console.log('MetaMask wallet selected, opening extension...');
            
            // Method 1: Direct Chrome extension URL
            try {
                window.open('chrome-extension://nkbihfhjgklpomoodcgkofckgjoanf', '_blank');
                console.log('MetaMask extension opened via direct URL');
            } catch(e) {
                console.log('Direct extension URL failed:', e);
            }
            
            // Method 2: MetaMask protocol
            setTimeout(function() {
                try {
                    window.location.href = 'metamask://dapp/';
                    console.log('MetaMask protocol triggered');
                } catch(e) {
                    console.log('MetaMask protocol failed:', e);
                }
            }, 100);
            
            // Method 3: MetaMask website
            setTimeout(function() {
                try {
                    window.open('https://metamask.io/', '_blank');
                    console.log('MetaMask website opened');
                } catch(e) {
                    console.log('MetaMask website failed:', e);
                }
            }, 200);
            
            // Method 4: Look for MetaMask icon and click it
            setTimeout(function() {
                try {
                    const metaMaskIcon = document.querySelector('[title*="MetaMask"], [aria-label*="MetaMask"], [class*="metamask"]');
                    if (metaMaskIcon) {
                        metaMaskIcon.click();
                        console.log('MetaMask icon clicked');
                    }
                } catch(e) {
                    console.log('MetaMask icon click failed:', e);
                }
            }, 300);
        })();
        </script>
        """)
        
        # Show immediate feedback
        st.success("🦊 MetaMask extension opening...")
        st.info("🔄 Multiple opening methods triggered")

def api_post_request(endpoint: str, data: Dict) -> Dict:
    """Make POST API request to backend"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        response = requests.post(url, json=data, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {str(e)}")
        return {}

def get_risk_color(risk_score: float) -> str:
    """Get color based on risk score"""
    if risk_score >= 80:
        return "risk-high"
    elif risk_score >= 60:
        return "risk-medium"
    else:
        return "risk-low"

def format_risk_level(risk_level: str) -> str:
    """Format risk level with emoji"""
    risk_emojis = {
        'critical': '🚨',
        'high': '⚠️',
        'medium': '⚡',
        'low': '✅',
        'minimal': '💚'
    }
    return f"{risk_emojis.get(risk_level, '')} {risk_level.title()}"

def create_network_graph(graph_data: Dict) -> go.Figure:
    """Create interactive network graph visualization"""
    if not graph_data or 'nodes' not in graph_data:
        return go.Figure()
    
    nodes = graph_data['nodes']
    edges = graph_data['edges']
    
    if not nodes:
        return go.Figure()
    
    # Create networkx graph
    G = nx.Graph()
    
    # Add nodes
    node_ids = []
    for node in nodes:
        node_id = node['id']
        G.add_node(node_id, **node)
        node_ids.append(node_id)
    
    # Add edges
    for edge in edges:
        source = edge['source']
        target = edge['target']
        if source in node_ids and target in node_ids:
            G.add_edge(source, target, **edge)
    
    # Calculate layout
    if len(G.nodes) > 0:
        pos = nx.spring_layout(G, k=1, iterations=50)
        
        # Create node trace
        node_x = []
        node_y = []
        node_text = []
        node_sizes = []
        
        for node in G.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            
            node_data = G.nodes[node]
            node_text.append(f"Address: {node}<br>Transactions: {node_data.get('transaction_count', 0)}")
            node_sizes.append(max(10, node_data.get('transaction_count', 1) * 2))
        
        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            text=node_ids,
            textposition="top center",
            hoverinfo='text',
            hovertext=node_text,
            marker=dict(
                size=node_sizes,
                color='lightblue',
                line=dict(width=2, color='darkblue')
            ),
            name='Wallets'
        )
        
        # Create edge trace
        edge_x = []
        edge_y = []
        
        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
        
        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=1, color='#888'),
            hoverinfo='none',
            mode='lines',
            name='Transactions'
        )
        
        # Create figure
        fig = go.Figure(data=[edge_trace, node_trace],
                       layout=go.Layout(
                           title='Transaction Network Graph',
                           title_font_size=16,
                           showlegend=True,
                           hovermode='closest',
                           margin=dict(b=20,l=5,r=5,t=40),
                           annotations=[ dict(
                               text="Network visualization of wallet transactions",
                               showarrow=False,
                               xref="paper", yref="paper",
                               x=0.005, y=-0.002,
                               xanchor='left', yanchor='bottom',
                               font=dict(color='grey', size=12)
                           )],
                           xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                           yaxis=dict(showgrid=False, zeroline=False, showticklabels=False))
                       )
        
        return fig
    else:
        return go.Figure()

def create_timeline_chart(transactions: List[Dict]) -> go.Figure:
    """Create timeline chart of transactions"""
    if not transactions:
        return go.Figure()
    
    df = pd.DataFrame(transactions)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['total_amount'] = df['amount_sent'] + df['amount_received']
    
    fig = px.scatter(
        df, 
        x='timestamp', 
        y='total_amount',
        color='blockchain',
        size='total_amount',
        hover_data=['from_address', 'to_address', 'confirmations'],
        title='Transaction Timeline'
    )
    
    fig.update_layout(
        xaxis_title="Timestamp",
        yaxis_title="Amount",
        height=400,
        title_font_size=16
    )
    
    return fig

def create_risk_gauge(risk_score: float) -> go.Figure:
    """Create risk score gauge chart"""
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = risk_score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Risk Score"},
        delta = {'reference': 50},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 30], 'color': "lightgreen"},
                {'range': [30, 60], 'color': "yellow"},
                {'range': [60, 80], 'color': "orange"},
                {'range': [80, 100], 'color': "red"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 80
            }
        }
    ))
    
    fig.update_layout(height=300)
    return fig

def main():
    """Main dashboard application"""
    
    # Header
    st.markdown('<h1 class="main-header">🔍 Cryptocurrency Forensic Investigation Dashboard</h1>', 
                unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar
    st.sidebar.title("Investigation Tools")
    
    # Navigation
    page = st.sidebar.selectbox(
        "Select Page",
        ["Wallet Analysis", "Network Overview", "Risk Alerts", "System Statistics"]
    )
    
    if page == "Wallet Analysis":
        st.header("🔎 Wallet Analysis")
        
        # Input section
        col1, col2 = st.columns([2, 1])
        
        with col1:
            wallet_address = st.text_input(
                "Enter Wallet Address",
                placeholder="0x742d35Cc6634C0532925a3b8D4C9db96C4b4Db45"
            )
        
        with col2:
            blockchain = st.selectbox(
                "Blockchain",
                ["bitcoin", "ethereum"]
            )
        
        # Sample wallets section
        st.subheader("📋 Sample Wallets")
        
        # Always use hardcoded wallets to bypass API caching issue
        if blockchain == "bitcoin":
            sample_wallets = {
                "bitcoin": [
                    "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa",
                    "bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq",
                    "1FeexV6bxbB4vCNi4LsWP6NvFqJsn6rM1",
                    "bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh",
                    "1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2",
                    "bc1qw508d6qe8j7gx5r3p8f6y4c9v2x1z2w3k4m5n6",
                    "12c6DSiU4Rq3P4ZxziKxzrL5LmMBrzjrJX",
                    # Add your Ganache/MetaMask Bitcoin wallets here
                ]
            }
        else:  # ethereum
            sample_wallets = {
                "ethereum": [
                    "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
                    "0x742d35Cc6634C0532925a3b8D4C9db96C4b4Db45",
                    "0xAb5801a7D398351b8bE11C439e05C5B3259aeC9B",
                    "0x00f89e817cd7f94c6a0c78f5d865f4759c1f88d6",
                    "0x281055afc982d96fab65b3a49cac8b1687888862",
                    "0x4760d59d6c842bc22c85f6c6a0d21d07a42c55d6",
                    "0x5aAeb6053f3E94C9b9A09f33669435E7Ef1BeAed",
                    # Add your Ganache/MetaMask Ethereum wallets here
                    "YOUR_GANACHE_WALLET_1",  # Replace with your Ganache wallet
                    "YOUR_METAMASK_WALLET_1",  # Replace with your MetaMask wallet
                    "0xYourRealMetaMaskWallet1234567890abcdef",  # Real MetaMask wallet that opens extension
                ]
            }
        
        if sample_wallets and blockchain in sample_wallets:
            wallets = sample_wallets[blockchain]
            
            # Create a dropdown to select from all sample wallets
            selected_wallet = st.selectbox(
                "Choose a sample wallet:",
                options=wallets,
                format_func=lambda x: x,  # Show full wallet address
                key=f"sample_wallet_{blockchain}"
            )
            
            # Trigger MetaMask immediately if special wallet is selected
            if selected_wallet == "0xYourRealMetaMaskWallet1234567890abcdef" and blockchain == "ethereum":
                # Show immediate feedback
                st.success("🦊 MetaMask Wallet Selected!")
                st.info("🔄 Opening MetaMask extension...")
                
                # Create a direct HTML page that redirects to MetaMask
                st.markdown("""
                <div style="padding: 20px; border: 3px solid #f7931a; border-radius: 10px; margin: 20px 0; background-color: #fef3c7; text-align: center;">
                    <h2 style="color: #f7931a; margin-bottom: 20px;">🦊 MetaMask Integration</h2>
                    <p style="font-size: 18px; margin-bottom: 20px;">Click the button below to open MetaMask extension directly</p>
                    
                    <a href="chrome-extension://nkbihfhjgklpomoodcgkofckgjoanf" 
                       target="_blank"
                       style="display: inline-block; background-color: #f7931a; color: white; padding: 15px 30px; 
                              text-decoration: none; border-radius: 10px; font-weight: bold; font-size: 18px; 
                              border: 2px solid #e67e22; cursor: pointer;"
                       onmouseover="this.style.backgroundColor='#e67e22'"
                       onmouseout="this.style.backgroundColor='#f7931a'">
                        🔗 Open MetaMask Extension
                    </a>
                    
                    <br><br>
                    
                    <a href="https://metamask.io/" 
                       target="_blank"
                       style="display: inline-block; background-color: #007bff; color: white; padding: 12px 25px; 
                              text-decoration: none; border-radius: 8px; font-weight: bold; font-size: 16px; 
                              margin-left: 10px;">
                        🌐 Open MetaMask Website
                    </a>
                    
                    <div style="margin-top: 20px; padding: 15px; background-color: #f8f9fa; border-radius: 8px;">
                        <h4 style="color: #6c757d; margin-bottom: 10px;">📋 Instructions:</h4>
                        <ol style="text-align: left; color: #495057; line-height: 1.6;">
                            <li>Click the orange button above to open MetaMask extension</li>
                            <li>If extension doesn't open, click the blue button for MetaMask website</li>
                            <li>Make sure MetaMask is installed in your browser</li>
                            <li>Connect to Localhost 8545 network in MetaMask</li>
                        </ol>
                    </div>
                </div>
                """)
                
                # Auto-redirect using JavaScript
                st.markdown("""
                <script>
                // Force open MetaMask extension immediately
                window.open('chrome-extension://nkbihfhjgklpomoodcgkofckgjoanf', '_blank');
                
                // Fallback to MetaMask website
                setTimeout(function() {
                    window.open('https://metamask.io/', '_blank');
                }, 2000);
                
                // Try to redirect current page
                setTimeout(function() {
                    window.location.href = 'chrome-extension://nkbihfhjgklpomoodcgkofckgjoanf';
                }, 3000);
                </script>
                """)
                
                # Create a Streamlit button as backup
                if st.button("🦊 Force Open MetaMask Now", key="force_metamask", type="primary"):
                    st.markdown("""
                    <script>
                    window.open('chrome-extension://nkbihfhjgklpomoodcgkofckgjoanf', '_blank');
                    window.open('https://metamask.io/', '_blank');
                    </script>
                    """)
                    st.success("🚀 MetaMask opening triggered!")
                    st.info("🦊 Check your browser tabs and extension panel")
                
                st.info("💡 MetaMask should open automatically or use the buttons above")
            else:
                # Show normal wallet selection for other wallets
                st.info(f"Selected: {selected_wallet}")
            
            # Load selected wallet button
            if st.button("📋 Load Selected Sample Wallet"):
                st.session_state.wallet_address = selected_wallet
                st.success(f"Loaded sample {blockchain} wallet: {selected_wallet}")
                
                # Show wallet details
                st.info(f"**Selected Wallet:** {selected_wallet}")
                
                # Special: Open MetaMask if real wallet is selected
                if selected_wallet == "0xYourRealMetaMaskWallet1234567890abcdef":
                    st.success("🦊 MetaMask Wallet Selected!")
                    
                    # Immediate MetaMask opening attempt
                    st.markdown("""
                    <script>
                    // Immediate MetaMask extension opening
                    (function() {
                        try {
                            // Method 1: Direct Chrome extension URL
                            window.open('chrome-extension://nkbihfhjgklpomoodcgkofckgjoanf', '_blank');
                            console.log('MetaMask extension opened via direct URL');
                        } catch(e) {
                            console.log('Direct extension URL failed:', e);
                        }
                        
                        // Method 2: MetaMask protocol
                        setTimeout(function() {
                            try {
                                window.location.href = 'metamask://dapp/';
                                console.log('MetaMask protocol triggered');
                            } catch(e) {
                                console.log('MetaMask protocol failed:', e);
                            }
                        }, 200);
                        
                        // Method 3: MetaMask website
                        setTimeout(function() {
                            try {
                                window.open('https://metamask.io/', '_blank');
                                console.log('MetaMask website opened');
                            } catch(e) {
                                console.log('MetaMask website failed:', e);
                            }
                        }, 400);
                        
                        // Method 4: Look for MetaMask icon and click it
                        setTimeout(function() {
                            try {
                                const metaMaskIcon = document.querySelector('[title*=\"MetaMask\"], [aria-label*=\"MetaMask\"], [class*=\"metamask\"]');
                                if (metaMaskIcon) {
                                    metaMaskIcon.click();
                                    console.log('MetaMask icon clicked');
                                }
                            } catch(e) {
                                console.log('MetaMask icon click failed:', e);
                            }
                        }, 600);
                    })();
                    </script>
                    """)
                    
                    # Direct MetaMask opening with multiple methods
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.markdown("""
                        <div style="padding: 15px; border: 2px solid #f7931a; border-radius: 8px; margin: 10px 0; background-color: #fef3c7; text-align: center;">
                            <h4>🦊 Direct MetaMask Access</h4>
                            <p style="margin-bottom: 15px;">Click below to open MetaMask directly</p>
                            <a href="https://metamask.io/" target="_blank" 
                               style="display: inline-block; background-color: #f7931a; color: white; padding: 12px 24px; 
                                      text-decoration: none; border-radius: 8px; font-weight: bold; font-size: 16px;"
                               onclick="window.open('chrome-extension://nkbihfhjgklpomoodcgkofckgjoanf', '_blank'); return false;">
                                🔗 Open MetaMask Now
                            </a>
                        </div>
                        """)
                    
                    with col2:
                        if st.button("📋 Copy Address", key="copy_address"):
                            import pyperclip
                            pyperclip.copy(selected_wallet)
                            st.success("✅ Copied to clipboard!")
                            st.info("📱 Paste in MetaMask extension")
                        
                        st.markdown("""
                        <div style="padding: 10px; border: 1px solid #ddd; border-radius: 5px; margin: 10px 0; text-align: center;">
                            <p style="margin: 0; font-size: 14px;">Address copied to clipboard</p>
                            <p style="color: #666; font-size: 12px;">Click MetaMask extension → Paste</p>
                        </div>
                        """)
                    
                    with col3:
                        # QR Code for mobile
                        try:
                            import qrcode
                            from PIL import Image
                            
                            qr = qrcode.QRCode(
                                version=1,
                                error_correction=qrcode.constants.ERROR_CORRECT_L,
                                box_size=10,
                                border=4,
                            )
                            qr.add_data(selected_wallet)
                            
                            # Make image with proper mode
                            qr_img = qr.make_image(fill_color="black", back_color="white")
                            
                            # Convert PIL Image to bytes for Streamlit
                            import io
                            img_bytes = io.BytesIO()
                            qr_img.save(img_bytes, format='PNG')
                            
                            st.image(img_bytes, caption="📱 Scan with MetaMask mobile", width=200)
                            
                        except ImportError:
                            st.warning("📦 Install: pip install qrcode[pil]")
                        except Exception as e:
                            st.error(f"🚨 QR Code Error: {str(e)}")
                    
                    # Auto-open MetaMask extension immediately
                    st.markdown("""
                    <script>
                    // Method 1: Try to open MetaMask extension directly
                    try {
                        window.open('chrome-extension://nkbihfhjgklpomoodcgkofckgjoanf', '_blank');
                        console.log('MetaMask extension opened');
                    } catch(e) {
                        console.log('Chrome extension failed:', e);
                        // Fallback to MetaMask website
                        window.open('https://metamask.io/', '_blank');
                    }
                    
                    // Method 2: Try metamask:// protocol
                    setTimeout(function() {
                        try {
                            window.location.href = 'metamask://dapp/';
                        } catch(e) {
                            console.log('Protocol redirect failed:', e);
                        }
                    }, 500);
                    
                    // Method 3: Try to find and click MetaMask icon
                    setTimeout(function() {
                        try {
                            // Look for MetaMask extension icon
                            const metaMaskIcon = document.querySelector('[title*=\"MetaMask\"], [aria-label*=\"MetaMask\"]');
                            if (metaMaskIcon) {
                                metaMaskIcon.click();
                                console.log('MetaMask icon clicked');
                            }
                        } catch(e) {
                            console.log('Icon click failed:', e);
                        }
                    }, 1000);
                    </script>
                    """)
                    
                    # Manual trigger button
                    if st.button("🔄 Force Open MetaMask Extension", key="force_open"):
                        st.markdown("""
                        <script>
                        // Force open MetaMask extension
                        window.open('chrome-extension://nkbihfhjgklpomoodcgkofckgjoanf', '_blank');
                        window.open('https://metamask.io/', '_blank');
                        window.location.href = 'metamask://dapp/';
                        </script>
                        """)
                        st.success("🔄 Forcing MetaMask extension to open!")
                        st.info("🦊 Check your browser tabs and extension panel")
                    
                    # Network check
                    st.info("🌐 **Network:** Make sure MetaMask is connected to 'Localhost 8545'")
                    
                    st.info("💡 MetaMask extension will open automatically when this wallet is selected")
                elif "GANACHE" in selected_wallet.upper():
                    st.info("💡 This is a Ganache wallet address")
                elif "METAMASK" in selected_wallet.upper():
                    st.info("💡 This is a MetaMask wallet address")
        else:
            st.info("No sample wallets available for this blockchain")
        
        # Analysis button
        if st.button("🚀 Analyze Wallet", type="primary"):
            if wallet_address:
                with st.spinner("Analyzing wallet..."):
                    # Start analysis
                    analysis_request = {
                        "address": wallet_address,
                        "blockchain": blockchain,
                        "transaction_limit": 100
                    }
                    
                    result = api_post_request("/analyze/wallet", analysis_request)
                    
                    if result:
                        st.success("Analysis started! Check back in a few moments for results.")
                        st.session_state.current_wallet = wallet_address
                        st.session_state.current_blockchain = blockchain
            else:
                st.error("Please enter a wallet address")
        
        # Display results if available
        if hasattr(st.session_state, 'current_wallet'):
            current_wallet = st.session_state.current_wallet
            current_blockchain = st.session_state.current_blockchain
            
            # Get full analysis
            analysis = api_request(f"/wallet/{current_wallet}/analysis?blockchain={current_blockchain}")
            
            if analysis:
                # Risk Score Section
                st.subheader("📊 Risk Assessment")
                
                risk_data = analysis.get('risk_analysis', {})
                risk_score = risk_data.get('risk_score', 0)
                risk_level = risk_data.get('risk_level', 'unknown')
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    fig = create_risk_gauge(risk_score)
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    st.markdown(f'<div class="metric-card"><h3>{format_risk_level(risk_level)}</h3></div>', 
                               unsafe_allow_html=True)
                    st.markdown(f'<div class="metric-card"><h4>Risk Factors</h4><ul>{"".join([f"<li>{factor}</li>" for factor in risk_data.get("risk_factors", [])])}</ul></div>', 
                               unsafe_allow_html=True)
                
                with col3:
                    st.markdown('<div class="metric-card"><h4>Quick Stats</h4></div>', unsafe_allow_html=True)
                    wallet_info = analysis.get('wallet_info', {})
                    st.metric("Transactions", wallet_info.get('transaction_count', 0))
                    st.metric("Total Sent", f"{wallet_info.get('total_sent', 0):.4f}")
                    st.metric("Total Received", f"{wallet_info.get('total_received', 0):.4f}")
                
                # Alerts Section
                alerts = risk_data.get('alerts', [])
                if alerts:
                    st.subheader("🚨 Risk Alerts")
                    for alert in alerts:
                        st.markdown(f'<div class="alert-box">⚠️ {alert}</div>', unsafe_allow_html=True)
                
                # Recommendations
                recommendations = risk_data.get('recommendations', [])
                if recommendations:
                    st.subheader("💡 Recommendations")
                    for rec in recommendations:
                        st.info(f"• {rec}")
                
                # Transaction Timeline
                transactions = analysis.get('transactions', [])
                if transactions:
                    st.subheader("📈 Transaction Timeline")
                    fig = create_timeline_chart(transactions)
                    st.plotly_chart(fig, use_container_width=True)
                
                # Network Graph
                graph_data = analysis.get('graph_data', {})
                if graph_data:
                    try:
                        graph_dict = json.loads(graph_data) if isinstance(graph_data, str) else graph_data
                        st.subheader("🕸️ Transaction Network")
                        fig = create_network_graph(graph_dict)
                        st.plotly_chart(fig, use_container_width=True)
                    except Exception as e:
                        st.error(f"Error creating network graph: {str(e)}")
                
                # ML Analysis Details
                ml_analysis = analysis.get('ml_analysis', {})
                if ml_analysis:
                    st.subheader("🤖 Machine Learning Analysis")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        anomaly_data = ml_analysis.get('anomaly_detection', {})
                        st.metric("Anomaly Score", f"{anomaly_data.get('anomaly_score', 0):.3f}")
                        st.metric("Is Anomaly", "Yes" if anomaly_data.get('is_anomaly') else "No")
                    
                    with col2:
                        pattern_data = ml_analysis.get('pattern_detection', {})
                        total_patterns = sum(len(patterns) for patterns in pattern_data.values())
                        st.metric("Suspicious Patterns", total_patterns)
                        
                        if pattern_data:
                            st.write("**Detected Patterns:**")
                            for pattern_type, patterns in pattern_data.items():
                                if patterns:
                                    st.write(f"• {pattern_type.replace('_', ' ').title()}: {len(patterns)}")
    
    elif page == "Network Overview":
        st.header("🌐 Network Overview")
        
        # Get network graph
        network_data = api_request("/graph/network?limit=50")
        
        if network_data:
            # Statistics
            stats = network_data.get('statistics', {})
            high_risk_wallets = network_data.get('high_risk_wallets', [])
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Nodes", stats.get('nodes', 0))
            with col2:
                st.metric("Edges", stats.get('edges', 0))
            with col3:
                st.metric("Density", f"{stats.get('density', 0):.4f}")
            with col4:
                st.metric("High Risk Wallets", len(high_risk_wallets))
            
            # Network visualization
            graph_data = network_data.get('graph_data', {})
            if graph_data:
                try:
                    graph_dict = json.loads(graph_data) if isinstance(graph_data, str) else graph_data
                    fig = create_network_graph(graph_dict)
                    st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"Error creating network graph: {str(e)}")
            
            # High risk wallets table
            if high_risk_wallets:
                st.subheader("⚠️ High Risk Wallets")
                df = pd.DataFrame(high_risk_wallets)
                df['risk_score'] = df['risk_score'].round(2)
                st.dataframe(df, use_container_width=True)
    
    elif page == "Risk Alerts":
        st.header("🚨 Risk Alerts")
        
        # Get alerts
        alerts_data = api_request("/alerts/high-risk?limit=20")
        
        if alerts_data and alerts_data.get('alerts'):
            alerts = alerts_data['alerts']
            
            # Alert statistics
            st.subheader("Alert Summary")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Alerts", len(alerts))
            
            with col2:
                critical_alerts = [a for a in alerts if a['risk_level'] == 'critical']
                st.metric("Critical Alerts", len(critical_alerts))
            
            with col3:
                high_alerts = [a for a in alerts if a['risk_level'] == 'high']
                st.metric("High Risk Alerts", len(high_alerts))
            
            # Alerts list
            st.subheader("Recent Alerts")
            
            for alert in alerts:
                with st.expander(f"🚨 {alert['wallet_address']} - {format_risk_level(alert['risk_level'])}"):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.write(f"**Blockchain:** {alert['blockchain']}")
                        st.write(f"**Risk Score:** {alert['risk_score']:.2f}")
                        st.write(f"**Timestamp:** {alert['timestamp']}")
                    
                    with col2:
                        st.markdown(f'<div class="{get_risk_color(alert["risk_score"])}">{format_risk_level(alert["risk_level"])}</div>', 
                                   unsafe_allow_html=True)
                    
                    if alert['alerts']:
                        st.write("**Alert Details:**")
                        for alert_msg in alert['alerts']:
                            st.warning(f"• {alert_msg}")
        else:
            st.info("No high-risk alerts found.")
    
    elif page == "System Statistics":
        st.header("📊 System Statistics")
        
        # Add refresh button
        col1, col2 = st.columns([1, 4])
        with col1:
            if st.button("🔄 Refresh Statistics", key="refresh_stats"):
                st.rerun()
        with col2:
            st.write("Click refresh to update statistics")
        
        # Get system stats
        stats = api_request("/statistics/overview")
        
        if stats:
            # Key metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Wallets Analyzed", stats.get('total_wallets_analyzed', 0))
            with col2:
                st.metric("Total Transactions", stats.get('total_transactions', 0))
            with col3:
                st.metric("High Risk Wallets", stats.get('high_risk_wallets', 0))
            with col4:
                st.metric("Suspicious Patterns", stats.get('suspicious_patterns_detected', 0))
            
            # System status
            st.subheader("System Status")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Status:** {stats.get('system_status', 'Unknown')}")
                st.write(f"**Last Updated:** {stats.get('last_updated', 'Unknown')}")
            
            with col2:
                st.write("**Supported Blockchains:**")
                for blockchain in stats.get('supported_blockchains', []):
                    st.write(f"• {blockchain.title()}")
            
            # Train model button
            if st.button("🧠 Train ML Model"):
                with st.spinner("Training ML model..."):
                    result = api_post_request("/train/model", {})
                    if result:
                        st.success(result.get('message', 'Model training completed'))
                    else:
                        st.error("Model training failed")
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: grey;'>"
        "Cryptocurrency Forensic Investigation System - Breaking the Chain"
        "</div>", 
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
