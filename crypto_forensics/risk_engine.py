"""
Risk Scoring Engine
Calculates comprehensive risk scores for cryptocurrency wallets
"""

import numpy as np
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime, timedelta
from collections import defaultdict

logger = logging.getLogger(__name__)

class RiskScoringEngine:
    """Calculates risk scores based on multiple factors"""
    
    def __init__(self):
        self.risk_weights = {
            'anomaly_score': 0.40,      # 40% weight for anomaly score
            'centrality': 0.20,         # 20% weight for network centrality
            'suspicious_patterns': 0.20, # 20% weight for suspicious pattern flags
            'transaction_velocity': 0.20  # 20% weight for transaction velocity
        }
        
        self.risk_thresholds = {
            'low': 30.0,
            'medium': 60.0,
            'high': 80.0,
            'critical': 90.0
        }
    
    def calculate_anomaly_risk(self, anomaly_score: float) -> float:
        """
        Calculate risk component from anomaly score
        
        Args:
            anomaly_score: Anomaly score from ML engine (0-1)
            
        Returns:
            Risk score component (0-100)
        """
        # Convert anomaly score to risk score
        return anomaly_score * 100
    
    def calculate_centrality_risk(self, centrality_metrics: Dict[str, float]) -> float:
        """
        Calculate risk component from network centrality metrics
        
        Args:
            centrality_metrics: Dictionary with centrality measures
            
        Returns:
            Risk score component (0-100)
        """
        if not centrality_metrics:
            return 0.0
        
        risk_scores = []
        
        # Degree centrality risk (higher = more central = potentially higher risk)
        degree_centrality = centrality_metrics.get('degree_centrality', 0)
        degree_risk = degree_centrality * 100
        risk_scores.append(degree_risk)
        
        # Betweenness centrality risk (higher = bridge node = higher risk)
        betweenness_centrality = centrality_metrics.get('betweenness_centrality', 0)
        betweenness_risk = betweenness_centrality * 100
        risk_scores.append(betweenness_risk)
        
        # Clustering coefficient risk (lower = more unusual connections = higher risk)
        clustering_coefficient = centrality_metrics.get('clustering_coefficient', 0)
        clustering_risk = (1 - clustering_coefficient) * 100
        risk_scores.append(clustering_risk)
        
        # PageRank risk (higher = more influential = higher risk)
        pagerank = centrality_metrics.get('pagerank', 0)
        pagerank_risk = pagerank * 100
        risk_scores.append(pagerank_risk)
        
        # Average the centrality risk scores
        return np.mean(risk_scores)
    
    def calculate_pattern_risk(self, suspicious_patterns: Dict[str, List[Dict[str, Any]]]) -> float:
        """
        Calculate risk component from suspicious pattern detection
        
        Args:
            suspicious_patterns: Dictionary of detected patterns
            
        Returns:
            Risk score component (0-100)
        """
        if not suspicious_patterns:
            return 0.0
        
        pattern_risk_weights = {
            'smurfing': 0.30,
            'peel_chain': 0.25,
            'rapid_movement': 0.20,
            'layering': 0.20,
            'exchange_hopping': 0.05
        }
        
        total_risk = 0.0
        total_weight = 0.0
        
        for pattern_type, patterns in suspicious_patterns.items():
            if not patterns:
                continue
            
            weight = pattern_risk_weights.get(pattern_type, 0.1)
            
            # Calculate risk for this pattern type
            pattern_risk = 0.0
            for pattern in patterns:
                confidence = pattern.get('confidence', 0)
                pattern_risk += confidence * 100
            
            # Average risk for this pattern type
            avg_pattern_risk = pattern_risk / len(patterns)
            
            # Add to total risk
            total_risk += avg_pattern_risk * weight
            total_weight += weight
        
        # Normalize to 0-100 range
        if total_weight > 0:
            return min(100.0, total_risk / total_weight)
        else:
            return 0.0
    
    def calculate_velocity_risk(self, transactions: List[Dict[str, Any]], time_window_hours: int = 24) -> float:
        """
        Calculate risk component from transaction velocity
        
        Args:
            transactions: List of transaction dictionaries
            time_window_hours: Time window for velocity calculation
            
        Returns:
            Risk score component (0-100)
        """
        if not transactions:
            return 0.0
        
        try:
            # Filter transactions within time window
            current_time = datetime.now()
            time_threshold = current_time - timedelta(hours=time_window_hours)
            
            recent_tx = []
            for tx in transactions:
                tx_time = datetime.fromisoformat(tx['timestamp'].replace('Z', '+00:00'))
                if tx_time >= time_threshold:
                    recent_tx.append(tx)
            
            if not recent_tx:
                return 0.0
            
            # Calculate velocity metrics
            transaction_count = len(recent_tx)
            total_amount = sum(tx.get('amount_sent', 0) or tx.get('amount_received', 0) for tx in recent_tx)
            
            # Transaction frequency risk (more transactions = higher risk)
            frequency_risk = min(100.0, transaction_count * 5)  # 5 points per transaction
            
            # Amount velocity risk (higher amounts = higher risk)
            amount_risk = min(100.0, total_amount * 10)  # 10 points per unit of currency
            
            # Time compression risk (transactions in short time = higher risk)
            if len(recent_tx) > 1:
                timestamps = [datetime.fromisoformat(tx['timestamp'].replace('Z', '+00:00')) for tx in recent_tx]
                timestamps.sort()
                time_span = (timestamps[-1] - timestamps[0]).total_seconds() / 3600  # hours
                
                if time_span > 0:
                    compression_risk = min(100.0, (transaction_count / time_span) * 2)
                else:
                    compression_risk = 100.0  # Instant transactions = maximum risk
            else:
                compression_risk = 0.0
            
            # Combine velocity risks
            velocity_risk = np.mean([frequency_risk, amount_risk, compression_risk])
            
            return velocity_risk
            
        except Exception as e:
            logger.error(f"Error calculating velocity risk: {str(e)}")
            return 0.0
    
    def calculate_behavioral_risk(self, wallet_data: Dict[str, Any], transactions: List[Dict[str, Any]]) -> float:
        """
        Calculate additional behavioral risk factors
        
        Args:
            wallet_data: Wallet information
            transactions: List of transactions
            
        Returns:
            Behavioral risk score (0-100)
        """
        risk_factors = []
        
        try:
            # Round number transactions (potential human intervention)
            amounts = [tx.get('amount_sent', 0) or tx.get('amount_received', 0) for tx in transactions if tx.get('amount_sent', 0) or tx.get('amount_received', 0) > 0]
            
            if amounts:
                round_numbers = sum(1 for amount in amounts if amount > 0 and (amount * 100) % 1 == 0)
                round_ratio = round_numbers / len(amounts)
                round_risk = round_ratio * 50  # Max 50 points for all round numbers
                risk_factors.append(round_risk)
            
            # Unusual transaction timing (weekend/late night)
            timestamps = [datetime.fromisoformat(tx['timestamp'].replace('Z', '+00:00')) for tx in transactions]
            unusual_times = sum(1 for ts in timestamps if ts.hour >= 22 or ts.hour <= 4 or ts.weekday() >= 5)
            
            if timestamps:
                unusual_ratio = unusual_times / len(timestamps)
                timing_risk = unusual_ratio * 30  # Max 30 points for unusual timing
                risk_factors.append(timing_risk)
            
            # High transaction variance (inconsistent amounts)
            if len(amounts) > 1:
                amount_cv = np.std(amounts) / (np.mean(amounts) + 1e-8)
                variance_risk = min(40.0, amount_cv * 20)  # Max 40 points for high variance
                risk_factors.append(variance_risk)
            
            # New wallet risk (recently created)
            if wallet_data.get('first_seen'):
                first_seen = datetime.fromisoformat(wallet_data['first_seen'].replace('Z', '+00:00'))
                wallet_age_days = (datetime.now() - first_seen).days
                
                if wallet_age_days < 7:
                    new_wallet_risk = 30.0
                elif wallet_age_days < 30:
                    new_wallet_risk = 15.0
                else:
                    new_wallet_risk = 0.0
                
                risk_factors.append(new_wallet_risk)
            
            # Average behavioral risk
            if risk_factors:
                return np.mean(risk_factors)
            else:
                return 0.0
                
        except Exception as e:
            logger.error(f"Error calculating behavioral risk: {str(e)}")
            return 0.0
    
    def calculate_comprehensive_risk_score(self, 
                                         wallet_data: Dict[str, Any],
                                         transactions: List[Dict[str, Any]],
                                         anomaly_score: float,
                                         centrality_metrics: Dict[str, float],
                                         suspicious_patterns: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        """
        Calculate comprehensive risk score for a wallet
        
        Args:
            wallet_data: Wallet information
            transactions: List of transactions
            anomaly_score: Anomaly score from ML engine (0-1)
            centrality_metrics: Network centrality metrics
            suspicious_patterns: Detected suspicious patterns
            
        Returns:
            Dictionary with comprehensive risk analysis
        """
        try:
            # Calculate individual risk components
            anomaly_risk = self.calculate_anomaly_risk(anomaly_score)
            centrality_risk = self.calculate_centrality_risk(centrality_metrics)
            pattern_risk = self.calculate_pattern_risk(suspicious_patterns)
            velocity_risk = self.calculate_velocity_risk(transactions)
            behavioral_risk = self.calculate_behavioral_risk(wallet_data, transactions)
            
            # Calculate weighted risk score
            weighted_risk = (
                anomaly_risk * self.risk_weights['anomaly_score'] +
                centrality_risk * self.risk_weights['centrality'] +
                pattern_risk * self.risk_weights['suspicious_patterns'] +
                velocity_risk * self.risk_weights['transaction_velocity']
            )
            
            # Add behavioral risk as bonus (not weighted)
            final_risk_score = min(100.0, weighted_risk + (behavioral_risk * 0.2))
            
            # Determine risk level
            risk_level = self.get_risk_level(final_risk_score)
            
            # Generate risk factors breakdown
            risk_breakdown = {
                'anomaly_risk': anomaly_risk,
                'centrality_risk': centrality_risk,
                'pattern_risk': pattern_risk,
                'velocity_risk': velocity_risk,
                'behavioral_risk': behavioral_risk,
                'weighted_risk': weighted_risk,
                'final_risk_score': final_risk_score
            }
            
            # Generate risk alerts
            alerts = self.generate_risk_alerts(risk_breakdown, suspicious_patterns)
            
            return {
                'address': wallet_data.get('address'),
                'blockchain': wallet_data.get('blockchain'),
                'risk_score': final_risk_score,
                'risk_level': risk_level,
                'risk_breakdown': risk_breakdown,
                'risk_factors': self.identify_key_risk_factors(risk_breakdown),
                'alerts': alerts,
                'recommendations': self.generate_risk_recommendations(final_risk_score, risk_breakdown),
                'analysis_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error calculating comprehensive risk score: {str(e)}")
            return {
                'error': str(e),
                'risk_score': 0.0,
                'risk_level': 'unknown'
            }
    
    def get_risk_level(self, risk_score: float) -> str:
        """
        Determine risk level from risk score
        
        Args:
            risk_score: Risk score (0-100)
            
        Returns:
            Risk level string
        """
        if risk_score >= self.risk_thresholds['critical']:
            return 'critical'
        elif risk_score >= self.risk_thresholds['high']:
            return 'high'
        elif risk_score >= self.risk_thresholds['medium']:
            return 'medium'
        elif risk_score >= self.risk_thresholds['low']:
            return 'low'
        else:
            return 'minimal'
    
    def identify_key_risk_factors(self, risk_breakdown: Dict[str, float]) -> List[str]:
        """
        Identify the main risk factors contributing to the score
        
        Args:
            risk_breakdown: Risk component scores
            
        Returns:
            List of key risk factors
        """
        factors = []
        
        # Sort risk components by score
        sorted_components = sorted(risk_breakdown.items(), key=lambda x: x[1], reverse=True)
        
        for component, score in sorted_components[:3]:  # Top 3 factors
            if score >= 50:  # Only include significant factors
                if component == 'anomaly_risk':
                    factors.append("Unusual behavioral patterns detected")
                elif component == 'centrality_risk':
                    factors.append("High network centrality (hub/bridge node)")
                elif component == 'pattern_risk':
                    factors.append("Suspicious transaction patterns identified")
                elif component == 'velocity_risk':
                    factors.append("High transaction velocity")
                elif component == 'behavioral_risk':
                    factors.append("Unusual transaction behavior")
        
        return factors
    
    def generate_risk_alerts(self, risk_breakdown: Dict[str, float], suspicious_patterns: Dict[str, List[Dict[str, Any]]]) -> List[str]:
        """
        Generate specific risk alerts based on analysis
        
        Args:
            risk_breakdown: Risk component scores
            suspicious_patterns: Detected patterns
            
        Returns:
            List of risk alerts
        """
        alerts = []
        
        # High anomaly score alert
        if risk_breakdown.get('anomaly_risk', 0) >= 70:
            alerts.append("HIGH ANOMALY: Wallet behavior significantly deviates from normal patterns")
        
        # High centrality alert
        if risk_breakdown.get('centrality_risk', 0) >= 70:
            alerts.append("NETWORK HUB: Wallet acts as central node in transaction network")
        
        # Suspicious pattern alerts
        for pattern_type, patterns in suspicious_patterns.items():
            if patterns:
                confidence_avg = np.mean([p.get('confidence', 0) for p in patterns])
                if confidence_avg >= 0.7:
                    alert_msg = f"SUSPICIOUS PATTERN: {pattern_type.replace('_', ' ').title()} detected"
                    alerts.append(alert_msg)
        
        # High velocity alert
        if risk_breakdown.get('velocity_risk', 0) >= 70:
            alerts.append("HIGH VELOCITY: Unusually high transaction frequency detected")
        
        # Behavioral alerts
        if risk_breakdown.get('behavioral_risk', 0) >= 60:
            alerts.append("UNUSUAL BEHAVIOR: Irregular transaction patterns observed")
        
        return alerts
    
    def generate_risk_recommendations(self, risk_score: float, risk_breakdown: Dict[str, float]) -> List[str]:
        """
        Generate recommendations based on risk assessment
        
        Args:
            risk_score: Overall risk score
            risk_breakdown: Risk component scores
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        if risk_score >= 80:
            recommendations.append("IMMEDIATE INVESTIGATION REQUIRED: High-risk wallet needs urgent review")
            recommendations.append("Consider enhanced monitoring and potential reporting to authorities")
        elif risk_score >= 60:
            recommendations.append("ENHANCED MONITORING: Increase surveillance of wallet activities")
            recommendations.append("Review associated transactions for compliance")
        elif risk_score >= 40:
            recommendations.append("PERIODIC REVIEW: Monitor wallet for suspicious activity changes")
        else:
            recommendations.append("STANDARD MONITORING: Continue routine observation")
        
        # Specific recommendations based on risk factors
        if risk_breakdown.get('anomaly_risk', 0) >= 70:
            recommendations.append("Investigate source of anomalous behavior patterns")
        
        if risk_breakdown.get('centrality_risk', 0) >= 70:
            recommendations.append("Analyze wallet's role in transaction network")
        
        if risk_breakdown.get('velocity_risk', 0) >= 70:
            recommendations.append("Monitor for potential rapid fund movement or layering")
        
        return recommendations
    
    def batch_risk_scoring(self, wallet_analyses: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Perform batch risk scoring on multiple wallets
        
        Args:
            wallet_analyses: List of wallet analysis dictionaries
            
        Returns:
            List of risk scoring results
        """
        results = []
        
        for analysis in wallet_analyses:
            wallet_data = analysis.get('wallet_data', {})
            transactions = analysis.get('transactions', [])
            anomaly_score = analysis.get('anomaly_detection', {}).get('anomaly_score', 0)
            centrality_metrics = analysis.get('centrality_metrics', {})
            suspicious_patterns = analysis.get('pattern_detection', {})
            
            risk_result = self.calculate_comprehensive_risk_score(
                wallet_data, transactions, anomaly_score, centrality_metrics, suspicious_patterns
            )
            
            results.append(risk_result)
        
        return results
    
    def get_risk_distribution(self, risk_scores: List[float]) -> Dict[str, Any]:
        """
        Get distribution of risk scores across a dataset
        
        Args:
            risk_scores: List of risk scores
            
        Returns:
            Dictionary with risk distribution statistics
        """
        if not risk_scores:
            return {}
        
        scores = np.array(risk_scores)
        
        distribution = {
            'total_wallets': len(scores),
            'mean_risk_score': float(np.mean(scores)),
            'median_risk_score': float(np.median(scores)),
            'std_risk_score': float(np.std(scores)),
            'min_risk_score': float(np.min(scores)),
            'max_risk_score': float(np.max(scores))
        }
        
        # Count wallets by risk level
        risk_counts = {'minimal': 0, 'low': 0, 'medium': 0, 'high': 0, 'critical': 0}
        
        for score in scores:
            level = self.get_risk_level(score)
            risk_counts[level] += 1
        
        distribution['risk_level_counts'] = risk_counts
        distribution['risk_level_percentages'] = {
            level: (count / len(scores)) * 100 for level, count in risk_counts.items()
        }
        
        return distribution
