"""
Machine Learning Engine
Implements anomaly detection and pattern recognition for cryptocurrency forensics
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.cluster import DBSCAN
from sklearn.decomposition import PCA
from typing import Dict, List, Tuple, Any, Optional
import logging
from datetime import datetime, timedelta
from collections import defaultdict
import json

logger = logging.getLogger(__name__)

class AnomalyDetector:
    """Machine learning engine for detecting anomalous wallet behavior"""
    
    def __init__(self, contamination: float = 0.1, random_state: int = 42):
        self.contamination = contamination
        self.random_state = random_state
        self.isolation_forest = IsolationForest(
            contamination=contamination,
            random_state=random_state,
            n_estimators=100
        )
        self.scaler = RobustScaler()
        self.feature_columns = []
        self.is_trained = False
    
    def extract_wallet_features(self, wallet_data: Dict[str, Any], transactions: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Extract features from wallet behavior for ML analysis
        
        Args:
            wallet_data: Wallet information dictionary
            transactions: List of transaction dictionaries
            
        Returns:
            Dictionary of extracted features
        """
        features = {}
        
        if not transactions:
            return features
        
        # Basic transaction statistics
        amounts_sent = [tx.get('amount_sent', 0) for tx in transactions if tx.get('amount_sent', 0) > 0]
        amounts_received = [tx.get('amount_received', 0) for tx in transactions if tx.get('amount_received', 0) > 0]
        all_amounts = amounts_sent + amounts_received
        
        if all_amounts:
            features['total_amount_mean'] = np.mean(all_amounts)
            features['total_amount_std'] = np.std(all_amounts)
            features['total_amount_median'] = np.median(all_amounts)
            features['total_amount_max'] = np.max(all_amounts)
            features['total_amount_min'] = np.min(all_amounts)
            features['total_amount_sum'] = np.sum(all_amounts)
        else:
            features.update({
                'total_amount_mean': 0, 'total_amount_std': 0, 'total_amount_median': 0,
                'total_amount_max': 0, 'total_amount_min': 0, 'total_amount_sum': 0
            })
        
        # Transaction frequency features
        timestamps = [datetime.fromisoformat(tx['timestamp'].replace('Z', '+00:00')) for tx in transactions]
        timestamps.sort()
        
        if len(timestamps) > 1:
            time_diffs = [(timestamps[i+1] - timestamps[i]).total_seconds() / 3600 for i in range(len(timestamps)-1)]
            features['avg_time_between_tx'] = np.mean(time_diffs)
            features['std_time_between_tx'] = np.std(time_diffs)
            features['min_time_between_tx'] = np.min(time_diffs)
            features['max_time_between_tx'] = np.max(time_diffs)
            features['transaction_frequency'] = len(transactions) / ((timestamps[-1] - timestamps[0]).total_seconds() / 86400) if (timestamps[-1] - timestamps[0]).total_seconds() > 0 else 0
        else:
            features.update({
                'avg_time_between_tx': 0, 'std_time_between_tx': 0,
                'min_time_between_tx': 0, 'max_time_between_tx': 0,
                'transaction_frequency': 0
            })
        
        # Directional features
        features['num_outgoing_tx'] = len(amounts_sent)
        features['num_incoming_tx'] = len(amounts_received)
        features['outgoing_to_incoming_ratio'] = len(amounts_sent) / (len(amounts_received) + 1)
        
        if amounts_sent and amounts_received:
            features['total_sent'] = np.sum(amounts_sent)
            features['total_received'] = np.sum(amounts_received)
            features['sent_to_received_ratio'] = features['total_sent'] / (features['total_received'] + 1e-8)
        else:
            features.update({
                'total_sent': np.sum(amounts_sent) if amounts_sent else 0,
                'total_received': np.sum(amounts_received) if amounts_received else 0,
                'sent_to_received_ratio': 0
            })
        
        # Counterparty diversity
        unique_counterparties = set()
        for tx in transactions:
            if tx.get('to_address') and tx.get('to_address') != wallet_data.get('address'):
                unique_counterparties.add(tx['to_address'])
            if tx.get('from_address') and tx.get('from_address') != wallet_data.get('address'):
                unique_counterparties.add(tx['from_address'])
        
        features['unique_counterparties'] = len(unique_counterparties)
        features['counterparty_diversity'] = len(unique_counterparties) / (len(transactions) + 1)
        
        # Temporal patterns
        if timestamps:
            hours_of_day = [ts.hour for ts in timestamps]
            days_of_week = [ts.weekday() for ts in timestamps]
            
            features['hour_variance'] = np.var(hours_of_day) if len(hours_of_day) > 1 else 0
            features['day_variance'] = np.var(days_of_week) if len(days_of_week) > 1 else 0
            features['weekend_tx_ratio'] = sum(1 for day in days_of_week if day >= 5) / len(days_of_week)
        else:
            features.update({'hour_variance': 0, 'day_variance': 0, 'weekend_tx_ratio': 0})
        
        # Amount pattern features
        if all_amounts:
            # Detect round numbers (potential human intervention)
            round_numbers = sum(1 for amount in all_amounts if amount > 0 and (amount * 100) % 1 == 0)
            features['round_number_ratio'] = round_numbers / len(all_amounts)
            
            # Amount variance coefficient
            features['amount_cv'] = np.std(all_amounts) / (np.mean(all_amounts) + 1e-8)
            
            # Small transaction ratio (potential smurfing)
            median_amount = np.median(all_amounts)
            small_tx_threshold = median_amount * 0.1
            features['small_tx_ratio'] = sum(1 for amount in all_amounts if amount < small_tx_threshold) / len(all_amounts)
        else:
            features.update({'round_number_ratio': 0, 'amount_cv': 0, 'small_tx_ratio': 0})
        
        # Network features (if available)
        if wallet_data:
            features['degree_centrality'] = wallet_data.get('degree_centrality', 0)
            features['betweenness_centrality'] = wallet_data.get('betweenness_centrality', 0)
            features['clustering_coefficient'] = wallet_data.get('clustering_coefficient', 0)
        else:
            features.update({'degree_centrality': 0, 'betweenness_centrality': 0, 'clustering_coefficient': 0})
        
        return features
    
    def train_model(self, feature_matrix: np.ndarray, feature_names: List[str]) -> bool:
        """
        Train the isolation forest model
        
        Args:
            feature_matrix: 2D array of features
            feature_names: List of feature column names
            
        Returns:
            True if training successful, False otherwise
        """
        try:
            if feature_matrix.shape[0] < 10:
                logger.warning("Insufficient data for training (need at least 10 samples)")
                return False
            
            # Scale features
            scaled_features = self.scaler.fit_transform(feature_matrix)
            
            # Train isolation forest
            self.isolation_forest.fit(scaled_features)
            self.feature_columns = feature_names
            self.is_trained = True
            
            logger.info(f"Model trained on {feature_matrix.shape[0]} samples with {feature_matrix.shape[1]} features")
            return True
            
        except Exception as e:
            logger.error(f"Error training model: {str(e)}")
            return False
    
    def detect_anomalies(self, features: Dict[str, float]) -> Dict[str, Any]:
        """
        Detect anomalies in wallet features
        
        Args:
            features: Dictionary of wallet features
            
        Returns:
            Dictionary with anomaly detection results
        """
        try:
            if not self.is_trained:
                return {'anomaly_score': 0.5, 'is_anomaly': False, 'error': 'Model not trained'}
            
            # Convert features to array
            feature_array = np.array([features.get(col, 0) for col in self.feature_columns]).reshape(1, -1)
            
            # Scale features
            scaled_features = self.scaler.transform(feature_array)
            
            # Predict anomaly
            anomaly_label = self.isolation_forest.predict(scaled_features)[0]
            anomaly_score = self.isolation_forest.decision_function(scaled_features)[0]
            
            # Convert score to 0-1 range (higher = more anomalous)
            normalized_score = (1 - anomaly_score) / 2
            
            return {
                'anomaly_score': float(normalized_score),
                'is_anomaly': anomaly_label == -1,
                'raw_score': float(anomaly_score),
                'features_used': self.feature_columns
            }
            
        except Exception as e:
            logger.error(f"Error detecting anomalies: {str(e)}")
            return {'anomaly_score': 0.5, 'is_anomaly': False, 'error': str(e)}
    
    def batch_anomaly_detection(self, wallets_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Perform batch anomaly detection on multiple wallets
        
        Args:
            wallets_data: List of wallet data dictionaries with features
            
        Returns:
            List of anomaly detection results
        """
        results = []
        
        for wallet_data in wallets_data:
            address = wallet_data.get('address', 'unknown')
            features = wallet_data.get('features', {})
            
            anomaly_result = self.detect_anomalies(features)
            anomaly_result['address'] = address
            anomaly_result['wallet_data'] = {k: v for k, v in wallet_data.items() if k != 'features'}
            
            results.append(anomaly_result)
        
        return results

class SuspiciousPatternDetector:
    """Detects specific suspicious patterns in cryptocurrency transactions"""
    
    def __init__(self):
        self.pattern_detectors = {
            'smurfing': self.detect_smurfing,
            'peel_chain': self.detect_peel_chain,
            'rapid_movement': self.detect_rapid_movement,
            'layering': self.detect_layering,
            'exchange_hopping': self.detect_exchange_hopping
        }
    
    def detect_smurfing(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detect smurfing pattern (multiple small transactions to avoid detection)
        
        Args:
            transactions: List of transaction dictionaries
            
        Returns:
            List of detected smurfing patterns
        """
        patterns = []
        
        # Group transactions by amount ranges
        amounts = [tx.get('amount_sent', 0) or tx.get('amount_received', 0) for tx in transactions]
        
        if len(amounts) < 5:
            return patterns
        
        median_amount = np.median(amounts)
        small_amount_threshold = median_amount * 0.1
        
        # Find sequences of small transactions
        small_tx_indices = [i for i, amount in enumerate(amounts) if amount < small_amount_threshold and amount > 0]
        
        if len(small_tx_indices) >= 3:
            # Check if small transactions occur within a short time window
            timestamps = [datetime.fromisoformat(transactions[i]['timestamp'].replace('Z', '+00:00')) for i in small_tx_indices]
            timestamps.sort()
            
            for i in range(len(timestamps) - 2):
                time_window = (timestamps[i+2] - timestamps[i]).total_seconds() / 3600  # hours
                
                if time_window <= 24:  # Within 24 hours
                    pattern = {
                        'pattern_type': 'smurfing',
                        'confidence': min(1.0, len(small_tx_indices) / 10),
                        'details': {
                            'small_transaction_count': len(small_tx_indices),
                            'time_window_hours': time_window,
                            'average_small_amount': np.mean([amounts[j] for j in small_tx_indices[i:i+3]]),
                            'transaction_indices': small_tx_indices[i:i+3]
                        },
                        'transaction_hashes': [transactions[j]['tx_hash'] for j in small_tx_indices[i:i+3]]
                    }
                    patterns.append(pattern)
        
        return patterns
    
    def detect_peel_chain(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detect peel chain pattern (large transaction followed by decreasing smaller transactions)
        
        Args:
            transactions: List of transaction dictionaries
            
        Returns:
            List of detected peel chain patterns
        """
        patterns = []
        
        if len(transactions) < 3:
            return patterns
        
        # Sort by timestamp
        sorted_tx = sorted(transactions, key=lambda x: datetime.fromisoformat(x['timestamp'].replace('Z', '+00:00')))
        
        amounts = [tx.get('amount_sent', 0) or tx.get('amount_received', 0) for tx in sorted_tx]
        
        # Look for decreasing sequences
        for i in range(len(amounts) - 2):
            if amounts[i] > amounts[i+1] > amounts[i+2] > 0:
                # Check if amounts decrease by similar proportions (peel chain characteristic)
                ratio1 = amounts[i+1] / amounts[i]
                ratio2 = amounts[i+2] / amounts[i+1]
                
                if 0.7 <= ratio1 <= 0.95 and 0.7 <= ratio2 <= 0.95:
                    time_window = (datetime.fromisoformat(sorted_tx[i+2]['timestamp'].replace('Z', '+00:00')) - 
                                 datetime.fromisoformat(sorted_tx[i]['timestamp'].replace('Z', '+00:00'))).total_seconds() / 3600
                    
                    pattern = {
                        'pattern_type': 'peel_chain',
                        'confidence': 0.8,
                        'details': {
                            'initial_amount': amounts[i],
                            'peel_ratios': [ratio1, ratio2],
                            'time_window_hours': time_window,
                            'transaction_indices': [i, i+1, i+2]
                        },
                        'transaction_hashes': [sorted_tx[j]['tx_hash'] for j in [i, i+1, i+2]]
                    }
                    patterns.append(pattern)
        
        return patterns
    
    def detect_rapid_movement(self, transactions: List[Dict[str, Any]], time_threshold_minutes: int = 30) -> List[Dict[str, Any]]:
        """
        Detect rapid movement pattern (multiple transactions in short time)
        
        Args:
            transactions: List of transaction dictionaries
            time_threshold_minutes: Time threshold for rapid movement
            
        Returns:
            List of detected rapid movement patterns
        """
        patterns = []
        
        if len(transactions) < 3:
            return patterns
        
        # Sort by timestamp
        sorted_tx = sorted(transactions, key=lambda x: datetime.fromisoformat(x['timestamp'].replace('Z', '+00:00')))
        
        # Look for rapid sequences
        timestamps = [datetime.fromisoformat(tx['timestamp'].replace('Z', '+00:00')) for tx in sorted_tx]
        
        for i in range(len(timestamps) - 2):
            time_window = (timestamps[i+2] - timestamps[i]).total_seconds() / 60  # minutes
            
            if time_window <= time_threshold_minutes:
                amounts = [(tx.get('amount_sent', 0) or tx.get('amount_received', 0)) for tx in sorted_tx[i:i+3]]
                total_amount = sum(amounts)
                
                pattern = {
                    'pattern_type': 'rapid_movement',
                    'confidence': min(1.0, 3 / time_threshold_minutes * 60),  # Higher confidence for faster movement
                    'details': {
                        'transaction_count': 3,
                        'time_window_minutes': time_window,
                        'total_amount': total_amount,
                        'average_amount': total_amount / 3,
                        'transaction_indices': [i, i+1, i+2]
                    },
                    'transaction_hashes': [sorted_tx[j]['tx_hash'] for j in [i, i+1, i+2]]
                }
                patterns.append(pattern)
        
        return patterns
    
    def detect_layering(self, transactions: List[Dict[str, Any]], min_hops: int = 3) -> List[Dict[str, Any]]:
        """
        Detect layering pattern (multiple hops between different addresses)
        
        Args:
            transactions: List of transaction dictionaries
            min_hops: Minimum number of hops to consider as layering
            
        Returns:
            List of detected layering patterns
        """
        patterns = []
        
        # Build transaction chain
        address_chains = defaultdict(list)
        
        for tx in transactions:
            from_addr = tx.get('from_address')
            to_addr = tx.get('to_address')
            
            if from_addr and to_addr and from_addr != to_addr:
                address_chains[from_addr].append(to_addr)
        
        # Find chains with multiple hops
        for start_addr, next_addrs in address_chains.items():
            for next_addr in next_addrs:
                if next_addr in address_chains:
                    # Found at least 2 hops, check for more
                    chain = [start_addr, next_addr]
                    current_addr = next_addr
                    
                    for _ in range(min_hops - 2):  # Already have 2 hops
                        if current_addr in address_chains and address_chains[current_addr]:
                            next_hop = address_chains[current_addr][0]
                            if next_hop not in chain:  # Avoid cycles
                                chain.append(next_hop)
                                current_addr = next_hop
                            else:
                                break
                        else:
                            break
                    
                    if len(chain) >= min_hops:
                        # Find corresponding transactions
                        chain_txs = []
                        for i in range(len(chain) - 1):
                            for tx in transactions:
                                if (tx.get('from_address') == chain[i] and 
                                    tx.get('to_address') == chain[i+1]):
                                    chain_txs.append(tx)
                                    break
                        
                        if len(chain_txs) >= min_hops - 1:
                            total_time = (datetime.fromisoformat(chain_txs[-1]['timestamp'].replace('Z', '+00:00')) - 
                                        datetime.fromisoformat(chain_txs[0]['timestamp'].replace('Z', '+00:00'))).total_seconds() / 3600
                            
                            pattern = {
                                'pattern_type': 'layering',
                                'confidence': min(1.0, len(chain) / 5),
                                'details': {
                                    'hop_count': len(chain) - 1,
                                    'chain_addresses': chain,
                                    'time_window_hours': total_time,
                                    'transaction_count': len(chain_txs)
                                },
                                'transaction_hashes': [tx['tx_hash'] for tx in chain_txs]
                            }
                            patterns.append(pattern)
        
        return patterns
    
    def detect_exchange_hopping(self, transactions: List[Dict[str, Any]], known_exchanges: List[str] = None) -> List[Dict[str, Any]]:
        """
        Detect exchange hopping pattern (moving funds between exchanges)
        
        Args:
            transactions: List of transaction dictionaries
            known_exchanges: List of known exchange addresses
            
        Returns:
            List of detected exchange hopping patterns
        """
        patterns = []
        
        # Known exchange addresses (simplified - in practice, this would be a comprehensive list)
        if known_exchanges is None:
            known_exchanges = [
                # Major exchange hot wallets (simplified examples)
                '1LNr2M4dw5j2wGkPGWekwghpCsF2p8zLQ',  # Example
                '0x742d35Cc6634C0532925a3b8D4C9db96C4b4Db45',  # Example
            ]
        
        # Find transactions involving exchanges
        exchange_txs = []
        for tx in transactions:
            from_addr = tx.get('from_address')
            to_addr = tx.get('to_address')
            
            if (from_addr in known_exchanges or to_addr in known_exchanges):
                exchange_txs.append(tx)
        
        # Look for patterns of moving between exchanges
        if len(exchange_txs) >= 2:
            for i in range(len(exchange_txs) - 1):
                tx1 = exchange_txs[i]
                tx2 = exchange_txs[i+1]
                
                # Check if funds move from one exchange to another
                addr1_set = {tx1.get('from_address'), tx1.get('to_address')}
                addr2_set = {tx2.get('from_address'), tx2.get('to_address')}
                
                exchange_in_tx1 = addr1_set.intersection(known_exchanges)
                exchange_in_tx2 = addr2_set.intersection(known_exchanges)
                
                if exchange_in_tx1 and exchange_in_tx2 and exchange_in_tx1 != exchange_in_tx2:
                    time_diff = (datetime.fromisoformat(tx2['timestamp'].replace('Z', '+00:00')) - 
                               datetime.fromisoformat(tx1['timestamp'].replace('Z', '+00:00'))).total_seconds() / 3600
                    
                    pattern = {
                        'pattern_type': 'exchange_hopping',
                        'confidence': 0.7,
                        'details': {
                            'exchange_from': list(exchange_in_tx1)[0],
                            'exchange_to': list(exchange_in_tx2)[0],
                            'time_gap_hours': time_diff,
                            'amount1': tx1.get('amount_sent', 0) or tx1.get('amount_received', 0),
                            'amount2': tx2.get('amount_sent', 0) or tx2.get('amount_received', 0)
                        },
                        'transaction_hashes': [tx1['tx_hash'], tx2['tx_hash']]
                    }
                    patterns.append(pattern)
        
        return patterns
    
    def detect_all_patterns(self, transactions: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Detect all suspicious patterns in transactions
        
        Args:
            transactions: List of transaction dictionaries
            
        Returns:
            Dictionary of all detected patterns by type
        """
        all_patterns = {}
        
        for pattern_name, detector in self.pattern_detectors.items():
            try:
                patterns = detector(transactions)
                all_patterns[pattern_name] = patterns
                logger.info(f"Detected {len(patterns)} {pattern_name} patterns")
            except Exception as e:
                logger.error(f"Error detecting {pattern_name} patterns: {str(e)}")
                all_patterns[pattern_name] = []
        
        return all_patterns

class MLEngine:
    """Main ML engine combining anomaly detection and pattern recognition"""
    
    def __init__(self, contamination: float = 0.1):
        self.anomaly_detector = AnomalyDetector(contamination=contamination)
        self.pattern_detector = SuspiciousPatternDetector()
    
    def analyze_wallet(self, wallet_data: Dict[str, Any], transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Perform comprehensive ML analysis on a wallet
        
        Args:
            wallet_data: Wallet information
            transactions: List of transactions
            
        Returns:
            Dictionary with complete analysis results
        """
        try:
            # Extract features
            features = self.anomaly_detector.extract_wallet_features(wallet_data, transactions)
            
            # Detect anomalies
            anomaly_result = self.anomaly_detector.detect_anomalies(features)
            
            # Detect suspicious patterns
            pattern_results = self.pattern_detector.detect_all_patterns(transactions)
            
            # Combine results
            analysis = {
                'address': wallet_data.get('address'),
                'blockchain': wallet_data.get('blockchain'),
                'features': features,
                'anomaly_detection': anomaly_result,
                'pattern_detection': pattern_results,
                'analysis_timestamp': datetime.now().isoformat()
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing wallet: {str(e)}")
            return {'error': str(e)}
    
    def train_on_dataset(self, dataset: List[Dict[str, Any]]) -> bool:
        """
        Train the ML engine on a dataset of wallets
        
        Args:
            dataset: List of wallet data with transactions
            
        Returns:
            True if training successful, False otherwise
        """
        try:
            # Extract features from all wallets
            all_features = []
            feature_names = None
            
            for wallet_data in dataset:
                transactions = wallet_data.get('transactions', [])
                features = self.anomaly_detector.extract_wallet_features(wallet_data, transactions)
                
                if features:
                    if feature_names is None:
                        feature_names = list(features.keys())
                    
                    feature_vector = [features.get(name, 0) for name in feature_names]
                    all_features.append(feature_vector)
            
            if len(all_features) < 10:
                logger.warning("Insufficient data for training")
                return False
            
            # Train the model
            feature_matrix = np.array(all_features)
            success = self.anomaly_detector.train_model(feature_matrix, feature_names)
            
            return success
            
        except Exception as e:
            logger.error(f"Error training on dataset: {str(e)}")
            return False
