"""
Database Module
Handles SQLite database operations for storing cryptocurrency transactions
"""

import os
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
from typing import List, Dict, Optional, Any
import logging
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

Base = declarative_base()

class Transaction(Base):
    """Transaction model for storing cryptocurrency transactions"""
    __tablename__ = 'transactions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tx_hash = Column(String(100), unique=True, nullable=False, index=True)
    blockchain = Column(String(20), nullable=False, index=True)
    from_address = Column(String(100), nullable=False, index=True)
    to_address = Column(String(100), nullable=True, index=True)
    to_addresses = Column(Text, nullable=True)  # JSON string for multiple recipients
    amount_sent = Column(Float, nullable=False, default=0.0)
    amount_received = Column(Float, nullable=False, default=0.0)
    fee = Column(Float, nullable=False, default=0.0)
    timestamp = Column(DateTime, nullable=False, index=True)
    block_number = Column(Integer, nullable=True)
    confirmations = Column(Integer, nullable=False, default=0)
    gas_used = Column(Integer, nullable=True)
    gas_limit = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Wallet(Base):
    """Wallet model for storing wallet information and analysis results"""
    __tablename__ = 'wallets'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    address = Column(String(100), unique=True, nullable=False, index=True)
    blockchain = Column(String(20), nullable=False, index=True)
    balance = Column(Float, nullable=True)
    total_sent = Column(Float, nullable=False, default=0.0)
    total_received = Column(Float, nullable=False, default=0.0)
    transaction_count = Column(Integer, nullable=False, default=0)
    first_seen = Column(DateTime, nullable=True)
    last_seen = Column(DateTime, nullable=True)
    risk_score = Column(Float, nullable=True)
    anomaly_score = Column(Float, nullable=True)
    degree_centrality = Column(Float, nullable=True)
    betweenness_centrality = Column(Float, nullable=True)
    clustering_coefficient = Column(Float, nullable=True)
    suspicious_flags = Column(Text, nullable=True)  # JSON string
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class SuspiciousPattern(Base):
    """Model for storing detected suspicious patterns"""
    __tablename__ = 'suspicious_patterns'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    wallet_address = Column(String(100), nullable=False, index=True)
    blockchain = Column(String(20), nullable=False, index=True)
    pattern_type = Column(String(50), nullable=False, index=True)  # smurfing, peel_chain, etc.
    confidence = Column(Float, nullable=False)  # 0.0 to 1.0
    details = Column(Text, nullable=True)  # JSON string with pattern details
    detected_at = Column(DateTime, default=datetime.utcnow)
    transaction_hashes = Column(Text, nullable=True)  # JSON string of related tx hashes

class DatabaseManager:
    """Main database management class"""
    
    def __init__(self, database_url: str = None):
        if database_url is None:
            database_url = os.getenv('DATABASE_URL', 'sqlite:///./crypto_forensics.db')
        
        self.engine = create_engine(database_url, echo=False)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self.create_tables()
    
    def create_tables(self):
        """Create all database tables"""
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Error creating database tables: {str(e)}")
    
    def get_session(self) -> Session:
        """Get a new database session"""
        return self.SessionLocal()
    
    def insert_transactions(self, transactions: List[Dict[str, Any]]) -> bool:
        """
        Insert multiple transactions into the database
        
        Args:
            transactions: List of transaction dictionaries
            
        Returns:
            True if successful, False otherwise
        """
        try:
            session = self.get_session()
            
            for tx_data in transactions:
                # Check if transaction already exists
                existing_tx = session.query(Transaction).filter(
                    Transaction.tx_hash == tx_data['tx_hash']
                ).first()
                
                if existing_tx:
                    continue  # Skip duplicate transactions
                
                # Convert timestamp string to datetime object
                if isinstance(tx_data['timestamp'], str):
                    tx_data['timestamp'] = datetime.fromisoformat(tx_data['timestamp'].replace('Z', '+00:00'))
                
                # Handle multiple to_addresses for Bitcoin
                to_addresses_json = None
                if 'to_addresses' in tx_data and tx_data['to_addresses']:
                    import json
                    to_addresses_json = json.dumps(tx_data['to_addresses'])
                
                # Create transaction record
                transaction = Transaction(
                    tx_hash=tx_data['tx_hash'],
                    blockchain=tx_data['blockchain'],
                    from_address=tx_data['from_address'],
                    to_address=tx_data.get('to_address'),
                    to_addresses=to_addresses_json,
                    amount_sent=tx_data.get('amount_sent', 0.0),
                    amount_received=tx_data.get('amount_received', 0.0),
                    fee=tx_data.get('fee', 0.0),
                    timestamp=tx_data['timestamp'],
                    block_number=tx_data.get('block_number') or tx_data.get('block_height'),
                    confirmations=tx_data.get('confirmations', 0),
                    gas_used=tx_data.get('gas_used'),
                    gas_limit=tx_data.get('gas_limit')
                )
                
                session.add(transaction)
            
            session.commit()
            session.close()
            
            logger.info(f"Inserted {len(transactions)} transactions")
            return True
            
        except Exception as e:
            logger.error(f"Error inserting transactions: {str(e)}")
            if session:
                session.rollback()
                session.close()
            return False
    
    def get_wallet_transactions(self, address: str, blockchain: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get all transactions for a specific wallet address
        
        Args:
            address: Wallet address
            blockchain: Optional blockchain filter
            limit: Maximum number of transactions to return
            
        Returns:
            List of transaction dictionaries
        """
        try:
            session = self.get_session()
            
            query = session.query(Transaction).filter(
                (Transaction.from_address == address) | 
                (Transaction.to_address == address)
            )
            
            if blockchain:
                query = query.filter(Transaction.blockchain == blockchain)
            
            transactions = query.order_by(Transaction.timestamp.desc()).limit(limit).all()
            
            result = []
            for tx in transactions:
                tx_dict = {
                    'id': tx.id,
                    'tx_hash': tx.tx_hash,
                    'blockchain': tx.blockchain,
                    'from_address': tx.from_address,
                    'to_address': tx.to_address,
                    'to_addresses': tx.to_addresses,
                    'amount_sent': tx.amount_sent,
                    'amount_received': tx.amount_received,
                    'fee': tx.fee,
                    'timestamp': tx.timestamp.isoformat(),
                    'block_number': tx.block_number,
                    'confirmations': tx.confirmations,
                    'gas_used': tx.gas_used,
                    'gas_limit': tx.gas_limit
                }
                result.append(tx_dict)
            
            session.close()
            return result
            
        except Exception as e:
            logger.error(f"Error getting wallet transactions: {str(e)}")
            return []
    
    def update_wallet_analysis(self, address: str, blockchain: str, analysis_data: Dict[str, Any]) -> bool:
        """
        Update wallet with analysis results
        
        Args:
            address: Wallet address
            blockchain: Blockchain type
            analysis_data: Dictionary containing analysis results
            
        Returns:
            True if successful, False otherwise
        """
        try:
            session = self.get_session()
            
            # Get or create wallet record
            wallet = session.query(Wallet).filter(
                Wallet.address == address,
                Wallet.blockchain == blockchain
            ).first()
            
            if not wallet:
                wallet = Wallet(address=address, blockchain=blockchain)
                session.add(wallet)
            
            # Update analysis fields
            if 'risk_score' in analysis_data:
                wallet.risk_score = analysis_data['risk_score']
            if 'anomaly_score' in analysis_data:
                wallet.anomaly_score = analysis_data['anomaly_score']
            if 'degree_centrality' in analysis_data:
                wallet.degree_centrality = analysis_data['degree_centrality']
            if 'betweenness_centrality' in analysis_data:
                wallet.betweenness_centrality = analysis_data['betweenness_centrality']
            if 'clustering_coefficient' in analysis_data:
                wallet.clustering_coefficient = analysis_data['clustering_coefficient']
            if 'suspicious_flags' in analysis_data:
                import json
                wallet.suspicious_flags = json.dumps(analysis_data['suspicious_flags'])
            
            # Update wallet statistics
            transactions = session.query(Transaction).filter(
                (Transaction.from_address == address) | 
                (Transaction.to_address == address),
                Transaction.blockchain == blockchain
            ).all()
            
            if transactions:
                wallet.transaction_count = len(transactions)
                wallet.total_sent = sum(tx.amount_sent for tx in transactions)
                wallet.total_received = sum(tx.amount_received for tx in transactions)
                wallet.first_seen = min(tx.timestamp for tx in transactions)
                wallet.last_seen = max(tx.timestamp for tx in transactions)
            
            session.commit()
            session.close()
            
            logger.info(f"Updated wallet analysis for {address}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating wallet analysis: {str(e)}")
            if session:
                session.rollback()
                session.close()
            return False
    
    def store_suspicious_pattern(self, pattern_data: Dict[str, Any]) -> bool:
        """
        Store detected suspicious pattern
        
        Args:
            pattern_data: Dictionary containing pattern information
            
        Returns:
            True if successful, False otherwise
        """
        try:
            session = self.get_session()
            
            import json
            
            pattern = SuspiciousPattern(
                wallet_address=pattern_data['wallet_address'],
                blockchain=pattern_data['blockchain'],
                pattern_type=pattern_data['pattern_type'],
                confidence=pattern_data['confidence'],
                details=json.dumps(pattern_data.get('details', {})),
                transaction_hashes=json.dumps(pattern_data.get('transaction_hashes', []))
            )
            
            session.add(pattern)
            session.commit()
            session.close()
            
            logger.info(f"Stored suspicious pattern: {pattern_data['pattern_type']}")
            return True
            
        except Exception as e:
            logger.error(f"Error storing suspicious pattern: {str(e)}")
            if session:
                session.rollback()
                session.close()
            return False
    
    def get_wallet_analysis(self, address: str, blockchain: str) -> Optional[Dict[str, Any]]:
        """
        Get wallet analysis results
        
        Args:
            address: Wallet address
            blockchain: Blockchain type
            
        Returns:
            Dictionary with wallet analysis data or None
        """
        try:
            session = self.get_session()
            
            wallet = session.query(Wallet).filter(
                Wallet.address == address,
                Wallet.blockchain == blockchain
            ).first()
            
            if not wallet:
                session.close()
                return None
            
            import json
            
            result = {
                'address': wallet.address,
                'blockchain': wallet.blockchain,
                'balance': wallet.balance,
                'total_sent': wallet.total_sent,
                'total_received': wallet.total_received,
                'transaction_count': wallet.transaction_count,
                'first_seen': wallet.first_seen.isoformat() if wallet.first_seen else None,
                'last_seen': wallet.last_seen.isoformat() if wallet.last_seen else None,
                'risk_score': wallet.risk_score,
                'anomaly_score': wallet.anomaly_score,
                'degree_centrality': wallet.degree_centrality,
                'betweenness_centrality': wallet.betweenness_centrality,
                'clustering_coefficient': wallet.clustering_coefficient,
                'suspicious_flags': json.loads(wallet.suspicious_flags) if wallet.suspicious_flags else []
            }
            
            session.close()
            return result
            
        except Exception as e:
            logger.error(f"Error getting wallet analysis: {str(e)}")
            return None
    
    def get_high_risk_wallets(self, min_risk_score: float = 70.0, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get wallets with risk scores above threshold
        
        Args:
            min_risk_score: Minimum risk score threshold
            limit: Maximum number of wallets to return
            
        Returns:
            List of high-risk wallet dictionaries
        """
        try:
            session = self.get_session()
            
            wallets = session.query(Wallet).filter(
                Wallet.risk_score >= min_risk_score
            ).order_by(Wallet.risk_score.desc()).limit(limit).all()
            
            result = []
            for wallet in wallets:
                wallet_dict = {
                    'address': wallet.address,
                    'blockchain': wallet.blockchain,
                    'risk_score': wallet.risk_score,
                    'transaction_count': wallet.transaction_count,
                    'total_sent': wallet.total_sent,
                    'total_received': wallet.total_received
                }
                result.append(wallet_dict)
            
            session.close()
            return result
            
        except Exception as e:
            logger.error(f"Error getting high-risk wallets: {str(e)}")
            return []

# Global database instance
db_manager = DatabaseManager()
