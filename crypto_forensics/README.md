# 🔍 Cryptocurrency Forensic Investigation System

**Breaking the Chain: Detecting and Tracing Illicit Cryptocurrency Transactions in Pseudo-Anonymised Networks**

A comprehensive cryptocurrency forensic investigation system that uses machine learning, graph analysis, and risk scoring to detect suspicious patterns in blockchain transactions.

## 🚀 Features

### 🔗 Blockchain API Integration
- **Bitcoin Integration**: Fetch transactions using BlockCypher API
- **Ethereum Integration**: Fetch transactions using Etherscan API
- **Data Storage**: SQLite database for persistent storage
- **Real-time Updates**: Async transaction fetching

### 🕸️ Graph Analysis
- **Network Graph**: Build transaction graphs using NetworkX
- **Centrality Metrics**: Degree, betweenness, clustering coefficient
- **Path Analysis**: Shortest path tracing between wallets
- **Community Detection**: Identify suspicious clusters
- **Suspicious Structures**: Hub nodes, bridge nodes, circular transactions

### 🤖 Machine Learning
- **Anomaly Detection**: Isolation Forest for behavioral anomalies
- **Feature Engineering**: Extract 20+ behavioral features
- **Pattern Recognition**: Detect specific suspicious patterns
- **Risk Scoring**: Comprehensive 0-100 risk scoring system

### 🚨 Suspicious Pattern Detection
- **Smurfing**: Multiple small transactions to avoid detection
- **Peel Chains**: Large transactions followed by decreasing smaller ones
- **Rapid Movement**: Multiple transactions in short time windows
- **Layering**: Multi-hop transactions to obscure origins
- **Exchange Hopping**: Moving funds between exchanges

### 📊 Risk Scoring Engine
- **Multi-factor Analysis**: 40% anomaly, 20% centrality, 20% patterns, 20% velocity
- **Risk Levels**: Minimal, Low, Medium, High, Critical
- **Alert Generation**: Automated risk alerts and recommendations
- **Behavioral Analysis**: Additional behavioral risk factors

### Interactive Dashboard
- **Streamlit Interface**: Modern, responsive web dashboard
- **Real-time Analysis**: Live wallet analysis and monitoring
- **Network Visualization**: Interactive transaction graphs
- **Timeline Charts**: Transaction timeline analysis
- **Risk Alerts**: High-risk wallet monitoring

## 📁 Project Structure

```
crypto_forensics/
├── blockchain_api.py      # Blockchain API integration
├── database.py            # SQLite database operations
├── graph_builder.py       # NetworkX graph analysis
├── ml_engine.py          # Machine learning and anomaly detection
├── risk_engine.py        # Risk scoring and assessment
├── app.py                # FastAPI backend server
├── dashboard.py          # Streamlit frontend dashboard
├── requirements.txt      # Python dependencies
├── .env.example         # Environment variables template
└── README.md            # This file
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- pip or conda
- Git

### 1. Clone the Repository
```bash
git clone <repository-url>
cd crypto_forensics
```

### 2. Create Virtual Environment
```bash
# Using venv
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Using conda
conda create -n crypto_forensics python=3.8
conda activate crypto_forensics
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
```bash
# Copy environment template
cp .env.example .env

# Edit .env with your API keys
# BLOCKCYPHER_API_KEY=your_blockcypher_api_key_here
# ETHERSCAN_API_KEY=your_etherscan_api_key_here
# DATABASE_URL=sqlite:///./crypto_forensics.db
```

### 5. Get API Keys

#### BlockCypher API (Bitcoin)
1. Visit [BlockCypher](https://www.blockcypher.com/dev/dashboard/)
2. Sign up for a free account
3. Get your API token
4. Add to `.env` file

#### Etherscan API (Ethereum)
1. Visit [Etherscan](https://etherscan.io/apis)
2. Sign up for a free account
3. Get your API key
4. Add to `.env` file

## 🚀 Running the System

### Option 1: Run Both Backend and Dashboard

#### Start FastAPI Backend
```bash
python app.py
```
The backend will start on `http://localhost:8000`

#### Start Streamlit Dashboard
In a new terminal:
```bash
streamlit run dashboard.py
```
The dashboard will open at `http://localhost:8501`

### Option 2: Development Mode

#### Backend Only
```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

#### Dashboard Only
```bash
streamlit run dashboard.py --server.port 8501
```

## 📖 Usage Guide

### 1. Wallet Analysis
1. Open the dashboard in your browser
2. Navigate to "Wallet Analysis"
3. Enter a cryptocurrency address or use sample wallets
4. Select blockchain (Bitcoin/Ethereum)
5. Click "Analyze Wallet"
6. View comprehensive risk assessment and patterns

### 2. Network Overview
1. Navigate to "Network Overview"
2. View high-risk wallet network
3. Explore transaction relationships
4. Identify suspicious clusters

### 3. Risk Alerts
1. Navigate to "Risk Alerts"
2. View high-risk wallet alerts
3. Review detailed alert information
4. Take recommended actions

### 4. System Statistics
1. Navigate to "System Statistics"
2. View system-wide metrics
3. Train ML model with new data
4. Monitor system health

## 🧪 Sample Wallet Addresses for Testing

The system includes sample wallet addresses for testing:

### Bitcoin
- `1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa` (Bitcoin Genesis address)
- `bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq` (Example address)

### Ethereum
- `0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045` (Vitalik Buterin's address)
- `0x742d35Cc6634C0532925a3b8D4C9db96C4b4Db45` (Example address)

## 📊 API Endpoints

### Wallet Analysis
- `POST /analyze/wallet` - Start wallet analysis
- `GET /wallet/{address}/analysis` - Get complete analysis
- `GET /wallet/{address}/transactions` - Get wallet transactions

### Network Analysis
- `GET /graph/network` - Get network graph data
- `GET /alerts/high-risk` - Get high-risk alerts

### System
- `GET /statistics/overview` - System statistics
- `POST /train/model` - Train ML model
- `GET /samples/wallets` - Get sample wallets

## 🎯 Risk Scoring Methodology

### Risk Components (Weighted)
1. **Anomaly Score (40%)**: ML-based behavioral anomaly detection
2. **Network Centrality (20%)**: Graph-based importance metrics
3. **Suspicious Patterns (20%)**: Pattern detection results
4. **Transaction Velocity (20%)**: Frequency and timing analysis

### Risk Levels
- **0-30**: Minimal Risk
- **30-60**: Low Risk  
- **60-80**: Medium Risk
- **80-90**: High Risk
- **90-100**: Critical Risk

## 🔍 Suspicious Pattern Detection

### Smurfing
- Multiple small transactions under detection thresholds
- Time-constrained execution patterns
- Amount variance analysis

### Peel Chains
- Large initial transaction
- Sequential decreasing amounts
- Consistent peel ratios (70-95%)

### Rapid Movement
- High transaction frequency
- Short time windows
- Large total amounts moved

### Layering
- Multi-hop transaction chains
- Intermediate wallet usage
- Obscured transaction paths

### Exchange Hopping
- Movement between exchanges
- Cross-platform transactions
- Timing analysis

## 🤖 Machine Learning Features

### Behavioral Features (20+)
- Transaction statistics (mean, std, median)
- Temporal patterns (frequency, timing)
- Counterparty diversity
- Amount patterns (round numbers, variance)
- Network centrality metrics
- Activity patterns

### Anomaly Detection
- Isolation Forest algorithm
- Contamination rate: 10%
- Feature scaling with RobustScaler
- Real-time scoring

## 🛡️ Security & Privacy

- **Local Processing**: All analysis performed locally
- **API Rate Limits**: Respect blockchain API limits
- **Data Encryption**: Secure database storage
- **No External Dependencies**: Self-contained system

## 🔧 Configuration

### Environment Variables
```bash
BLOCKCYPHER_API_KEY=your_api_key
ETHERSCAN_API_KEY=your_api_key
DATABASE_URL=sqlite:///./crypto_forensics.db
```

### Risk Scoring Weights
```python
risk_weights = {
    'anomaly_score': 0.40,
    'centrality': 0.20,
    'suspicious_patterns': 0.20,
    'transaction_velocity': 0.20
}
```

## 📈 Performance Considerations

- **Database**: SQLite for development, PostgreSQL for production
- **Caching**: In-memory caching for frequent queries
- **Async Operations**: Non-blocking API calls
- **Rate Limiting**: Built-in rate limiting for external APIs

## 🐛 Troubleshooting

### Common Issues

#### API Key Errors
```
Error: Invalid API key
```
**Solution**: Verify API keys in `.env` file and ensure they're active

#### Connection Errors
```
Error: Could not connect to API
```
**Solution**: Check internet connection and API service status

#### Database Errors
```
Error: Database locked
```
**Solution**: Restart application or check database file permissions

#### ML Model Training
```
Error: Insufficient data for training
```
**Solution**: Analyze more wallets before training the model

### Debug Mode
Enable debug logging:
```bash
export PYTHONPATH=$PYTHONPATH:.
python -c "import logging; logging.basicConfig(level=logging.DEBUG)"
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is for educational and research purposes. Use responsibly and in compliance with applicable laws and regulations.

## 🙏 Acknowledgments

- **NetworkX**: Graph analysis library
- **Scikit-learn**: Machine learning framework
- **FastAPI**: Modern web framework
- **Streamlit**: Interactive dashboard framework
- **Plotly**: Interactive visualizations

## 📞 Support

For questions or issues:
1. Check the troubleshooting section
2. Review the API documentation
3. Create an issue in the repository

---

**⚠️ Disclaimer**: This system is for educational and research purposes only. Users are responsible for ensuring compliance with applicable laws and regulations when analyzing cryptocurrency transactions.
