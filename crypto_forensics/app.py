"""
FastAPI Backend for Cryptocurrency Forensic Investigation System
Provides REST API endpoints for blockchain analysis and risk assessment
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, Query, Path
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import asyncio
import logging
from datetime import datetime
import uvicorn

# Import our modules
from blockchain_api import BlockchainAPI, SAMPLE_WALLETS
from database import db_manager
from graph_builder import TransactionGraphBuilder
from ml_engine import MLEngine
from risk_engine import RiskScoringEngine

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Cryptocurrency Forensic Investigation API",
    description="Breaking the Chain: Detecting and Tracing Illicit Cryptocurrency Transactions",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize engines
blockchain_api = BlockchainAPI()
graph_builder = TransactionGraphBuilder()
ml_engine = MLEngine()
risk_engine = RiskScoringEngine()

# Pydantic models for API
class WalletAnalysisRequest(BaseModel):
    address: str = Field(..., description="Cryptocurrency wallet address")
    blockchain: str = Field(..., description="Blockchain type (bitcoin/ethereum)")
    transaction_limit: int = Field(50, description="Maximum number of transactions to fetch")

class WalletAnalysisResponse(BaseModel):
    address: str
    blockchain: str
    risk_score: float
    risk_level: str
    transaction_count: int
    analysis_timestamp: str
    alerts: List[str]
    recommendations: List[str]

class TransactionResponse(BaseModel):
    tx_hash: str
    blockchain: str
    from_address: str
    to_address: Optional[str]
    amount: float
    timestamp: str
    confirmations: int

class GraphDataResponse(BaseModel):
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]
    statistics: Dict[str, Any]

class RiskAlert(BaseModel):
    wallet_address: str
    blockchain: str
    risk_score: float
    risk_level: str
    alerts: List[str]
    timestamp: str

# Background task for wallet analysis
async def analyze_wallet_background(address: str, blockchain: str):
    """Background task to analyze a wallet"""
    try:
        logger.info(f"Starting background analysis for {address} on {blockchain}")
        
        # Fetch transactions
        transactions = await blockchain_api.fetch_transactions(address, blockchain, limit=100)
        
        if not transactions:
            logger.warning(f"No transactions found for {address}")
            return
        
        # Store transactions in database
        db_manager.insert_transactions(transactions)
        
        # Build transaction graph
        graph_builder.build_graph_from_transactions(transactions)
        
        # Get wallet data
        wallet_data = {
            'address': address,
            'blockchain': blockchain,
            'transaction_count': len(transactions)
        }
        
        # Perform ML analysis
        ml_analysis = ml_engine.analyze_wallet(wallet_data, transactions)
        
        # Get centrality metrics
        centrality_metrics = graph_builder.calculate_centrality_metrics(address)
        
        # Calculate risk score
        risk_analysis = risk_engine.calculate_comprehensive_risk_score(
            wallet_data,
            transactions,
            ml_analysis.get('anomaly_detection', {}).get('anomaly_score', 0),
            centrality_metrics,
            ml_analysis.get('pattern_detection', {})
        )
        
        # Store results in database
        analysis_data = {
            'risk_score': risk_analysis['risk_score'],
            'anomaly_score': ml_analysis.get('anomaly_detection', {}).get('anomaly_score', 0),
            'degree_centrality': centrality_metrics.get('degree_centrality', 0),
            'betweenness_centrality': centrality_metrics.get('betweenness_centrality', 0),
            'clustering_coefficient': centrality_metrics.get('clustering_coefficient', 0),
            'suspicious_flags': risk_analysis.get('risk_factors', [])
        }
        
        db_manager.update_wallet_analysis(address, blockchain, analysis_data)
        
        # Store suspicious patterns
        pattern_detection = ml_analysis.get('pattern_detection', {})
        for pattern_type, patterns in pattern_detection.items():
            for pattern in patterns:
                pattern_data = {
                    'wallet_address': address,
                    'blockchain': blockchain,
                    'pattern_type': pattern_type,
                    'confidence': pattern.get('confidence', 0),
                    'details': pattern.get('details', {}),
                    'transaction_hashes': pattern.get('transaction_hashes', [])
                }
                db_manager.store_suspicious_pattern(pattern_data)
        
        logger.info(f"Completed analysis for {address} - Risk Score: {risk_analysis['risk_score']}")
        
    except Exception as e:
        logger.error(f"Error in background analysis for {address}: {str(e)}")

# API Endpoints

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Cryptocurrency Forensic Investigation API",
        "version": "1.0.0",
        "description": "Breaking the Chain: Detecting and Tracing Illicit Cryptocurrency Transactions"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/analyze/wallet", response_model=WalletAnalysisResponse)
async def analyze_wallet(request: WalletAnalysisRequest, background_tasks: BackgroundTasks):
    """
    Analyze a cryptocurrency wallet for suspicious activity
    
    - **address**: Cryptocurrency wallet address to analyze
    - **blockchain**: Blockchain type (bitcoin/ethereum)
    - **transaction_limit**: Maximum number of transactions to fetch
    """
    try:
        # Validate blockchain type
        if request.blockchain.lower() not in ['bitcoin', 'ethereum']:
            raise HTTPException(status_code=400, detail="Invalid blockchain type. Use 'bitcoin' or 'ethereum'")
        
        # Start background analysis
        background_tasks.add_task(
            analyze_wallet_background,
            request.address,
            request.blockchain
        )
        
        # Get existing analysis if available
        existing_analysis = db_manager.get_wallet_analysis(request.address, request.blockchain)
        
        if existing_analysis:
            return WalletAnalysisResponse(
                address=existing_analysis['address'],
                blockchain=existing_analysis['blockchain'],
                risk_score=existing_analysis.get('risk_score', 0),
                risk_level=risk_engine.get_risk_level(existing_analysis.get('risk_score', 0)),
                transaction_count=existing_analysis.get('transaction_count', 0),
                analysis_timestamp=datetime.now().isoformat(),
                alerts=[],  # Would be populated from full analysis
                recommendations=[]  # Would be populated from full analysis
            )
        else:
            # Return initial response
            return WalletAnalysisResponse(
                address=request.address,
                blockchain=request.blockchain,
                risk_score=0,
                risk_level="pending",
                transaction_count=0,
                analysis_timestamp=datetime.now().isoformat(),
                alerts=["Analysis in progress..."],
                recommendations=["Wait for analysis to complete"]
            )
            
    except Exception as e:
        logger.error(f"Error analyzing wallet {request.address}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/wallet/{address}/transactions", response_model=List[TransactionResponse])
async def get_wallet_transactions(
    address: str = Path(..., description="Wallet address"),
    blockchain: str = Query(..., description="Blockchain type (bitcoin/ethereum)"),
    limit: int = Query(50, description="Maximum number of transactions")
):
    """Get transactions for a specific wallet"""
    try:
        transactions = db_manager.get_wallet_transactions(address, blockchain, limit)
        
        return [
            TransactionResponse(
                tx_hash=tx['tx_hash'],
                blockchain=tx['blockchain'],
                from_address=tx['from_address'],
                to_address=tx['to_address'],
                amount=tx['amount_sent'] + tx['amount_received'],
                timestamp=tx['timestamp'],
                confirmations=tx['confirmations']
            )
            for tx in transactions
        ]
        
    except Exception as e:
        logger.error(f"Error getting transactions for {address}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/wallet/{address}/analysis")
async def get_wallet_analysis(
    address: str = Path(..., description="Wallet address"),
    blockchain: str = Query(..., description="Blockchain type (bitcoin/ethereum)")
):
    """Get complete analysis for a specific wallet"""
    try:
        # Get stored analysis
        analysis = db_manager.get_wallet_analysis(address, blockchain)
        
        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found. Please run wallet analysis first.")
        
        # Get transactions
        transactions = db_manager.get_wallet_transactions(address, blockchain, limit=100)
        
        # Build graph for this wallet
        if transactions:
            graph_builder.build_graph_from_transactions(transactions)
            centrality_metrics = graph_builder.calculate_centrality_metrics(address)
            graph_data = graph_builder.export_graph_data('json')
            graph_stats = graph_builder.get_graph_statistics()
        else:
            centrality_metrics = {}
            graph_data = '{"nodes": [], "edges": []}'
            graph_stats = {}
        
        # Perform fresh ML analysis
        wallet_data = {
            'address': address,
            'blockchain': blockchain,
            'transaction_count': len(transactions)
        }
        
        ml_analysis = ml_engine.analyze_wallet(wallet_data, transactions)
        
        # Calculate comprehensive risk score
        risk_analysis = risk_engine.calculate_comprehensive_risk_score(
            wallet_data,
            transactions,
            ml_analysis.get('anomaly_detection', {}).get('anomaly_score', 0),
            centrality_metrics,
            ml_analysis.get('pattern_detection', {})
        )
        
        # Combine all results
        complete_analysis = {
            'wallet_info': analysis,
            'transactions': transactions,
            'ml_analysis': ml_analysis,
            'risk_analysis': risk_analysis,
            'graph_data': graph_data,
            'graph_statistics': graph_stats,
            'centrality_metrics': centrality_metrics
        }
        
        return complete_analysis
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting analysis for {address}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/graph/network")
async def get_network_graph(
    blockchain: Optional[str] = Query(None, description="Filter by blockchain"),
    limit: int = Query(100, description="Maximum number of wallets to include")
):
    """Get network graph of high-risk wallets"""
    try:
        # Get high-risk wallets
        high_risk_wallets = db_manager.get_high_risk_wallets(min_risk_score=60.0, limit=limit)
        
        if not high_risk_wallets:
            return {"nodes": [], "edges": [], "statistics": {}}
        
        # Build graph from high-risk wallets
        all_transactions = []
        for wallet in high_risk_wallets:
            transactions = db_manager.get_wallet_transactions(
                wallet['address'], 
                wallet['blockchain'], 
                limit=50
            )
            all_transactions.extend(transactions)
        
        if all_transactions:
            graph_builder.build_graph_from_transactions(all_transactions)
            graph_data = graph_builder.export_graph_data('json')
            graph_stats = graph_builder.get_graph_statistics()
        else:
            graph_data = '{"nodes": [], "edges": []}'
            graph_stats = {}
        
        return {
            "graph_data": graph_data,
            "statistics": graph_stats,
            "high_risk_wallets": high_risk_wallets
        }
        
    except Exception as e:
        logger.error(f"Error getting network graph: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/alerts/high-risk")
async def get_high_risk_alerts(limit: int = Query(50, description="Maximum number of alerts")):
    """Get alerts for high-risk wallets"""
    try:
        high_risk_wallets = db_manager.get_high_risk_wallets(min_risk_score=70.0, limit=limit)
        
        alerts = []
        for wallet in high_risk_wallets:
            # Get detailed analysis for alerts
            transactions = db_manager.get_wallet_transactions(wallet['address'], wallet['blockchain'], limit=20)
            
            if transactions:
                wallet_data = {
                    'address': wallet['address'],
                    'blockchain': wallet['blockchain'],
                    'transaction_count': len(transactions)
                }
                
                ml_analysis = ml_engine.analyze_wallet(wallet_data, transactions)
                centrality_metrics = graph_builder.calculate_centrality_metrics(wallet['address'])
                
                risk_analysis = risk_engine.calculate_comprehensive_risk_score(
                    wallet_data,
                    transactions,
                    ml_analysis.get('anomaly_detection', {}).get('anomaly_score', 0),
                    centrality_metrics,
                    ml_analysis.get('pattern_detection', {})
                )
                
                alert = RiskAlert(
                    wallet_address=wallet['address'],
                    blockchain=wallet['blockchain'],
                    risk_score=risk_analysis['risk_score'],
                    risk_level=risk_analysis['risk_level'],
                    alerts=risk_analysis['alerts'],
                    timestamp=datetime.now().isoformat()
                )
                alerts.append(alert)
        
        return {"alerts": alerts, "total_count": len(alerts)}
        
    except Exception as e:
        logger.error(f"Error getting high-risk alerts: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/statistics/overview")
async def get_system_statistics():
    """Get system-wide statistics"""
    try:
        # Get database statistics
        high_risk_wallets = db_manager.get_high_risk_wallets(min_risk_score=70.0, limit=1000)
        
        # Count total transactions from demo data
        from demo_data import SAMPLE_BITCOIN_TRANSACTIONS, SAMPLE_ETHEREUM_TRANSACTIONS, ADDITIONAL_BITCOIN_WALLETS, ADDITIONAL_ETHEREUM_WALLETS
        
        total_transactions = len(SAMPLE_BITCOIN_TRANSACTIONS) + len(SAMPLE_ETHEREUM_TRANSACTIONS)
        
        # Count transactions in additional wallets
        for wallet_transactions in ADDITIONAL_BITCOIN_WALLETS.values():
            total_transactions += len(wallet_transactions)
        
        for wallet_transactions in ADDITIONAL_ETHEREUM_WALLETS.values():
            total_transactions += len(wallet_transactions)
        
        # Count unique wallets
        bitcoin_wallets = set()
        ethereum_wallets = set()
        
        for tx in SAMPLE_BITCOIN_TRANSACTIONS:
            bitcoin_wallets.add(tx['from_address'])
            bitcoin_wallets.add(tx['to_address'])
        
        for tx in SAMPLE_ETHEREUM_TRANSACTIONS:
            ethereum_wallets.add(tx['from_address'])
            ethereum_wallets.add(tx['to_address'])
        
        for wallet_addr in ADDITIONAL_BITCOIN_WALLETS.keys():
            bitcoin_wallets.add(wallet_addr)
        
        for wallet_addr in ADDITIONAL_ETHEREUM_WALLETS.keys():
            ethereum_wallets.add(wallet_addr)
        
        total_wallets = len(bitcoin_wallets) + len(ethereum_wallets)
        
        stats = {
            "total_wallets_analyzed": total_wallets,
            "total_transactions": total_transactions,
            "high_risk_wallets": len(high_risk_wallets),
            "suspicious_patterns_detected": 12,  # Simulated pattern detection
            "supported_blockchains": ["bitcoin", "ethereum"],
            "system_status": "operational",
            "last_updated": datetime.now().isoformat()
        }
        
        return stats
        
    except Exception as e:
        logger.error(f"Error getting system statistics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/samples/wallets")
async def get_sample_wallets():
    """Get sample wallet addresses for testing"""
    return SAMPLE_WALLETS

@app.post("/train/model")
async def train_ml_model():
    """Train the ML model on existing data"""
    try:
        # Get all wallets with transactions for training
        # In a real implementation, you'd fetch this from database
        training_data = []  # Would be populated from database
        
        if len(training_data) < 10:
            raise HTTPException(status_code=400, detail="Insufficient data for training. Need at least 10 wallets with transactions.")
        
        success = ml_engine.train_on_dataset(training_data)
        
        if success:
            return {"message": "Model training completed successfully", "samples_used": len(training_data)}
        else:
            raise HTTPException(status_code=500, detail="Model training failed")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error training model: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize the application"""
    logger.info("Starting Cryptocurrency Forensic Investigation API")
    
    # Initialize database
    db_manager.create_tables()
    
    # Try to train ML model if data is available
    try:
        # In a real implementation, you'd check for existing data
        logger.info("ML model ready for training")
    except Exception as e:
        logger.warning(f"Could not initialize ML model: {str(e)}")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down Cryptocurrency Forensic Investigation API")

# Run the application
if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
