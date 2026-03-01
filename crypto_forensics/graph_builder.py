"""
Graph Analysis Module
Builds and analyzes cryptocurrency transaction graphs using NetworkX
"""

import networkx as nx
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any, Optional
import json
import logging
from datetime import datetime, timedelta
from collections import defaultdict

logger = logging.getLogger(__name__)

class TransactionGraphBuilder:
    """Builds and analyzes cryptocurrency transaction graphs"""
    
    def __init__(self):
        self.graph = nx.DiGraph()  # Directed graph for transaction flow
        self.undirected_graph = nx.Graph()  # Undirected for clustering analysis
        
    def build_graph_from_transactions(self, transactions: List[Dict[str, Any]]) -> nx.DiGraph:
        """
        Build transaction graph from transaction data
        
        Args:
            transactions: List of transaction dictionaries
            
        Returns:
            NetworkX directed graph
        """
        self.graph = nx.DiGraph()
        
        for tx in transactions:
            from_addr = tx.get('from_address')
            to_addr = tx.get('to_address')
            amount = tx.get('amount_sent', 0) or tx.get('amount_received', 0)
            timestamp = tx.get('timestamp')
            tx_hash = tx.get('tx_hash')
            blockchain = tx.get('blockchain')
            
            if not from_addr or not to_addr:
                continue
                
            # Add nodes with attributes
            if not self.graph.has_node(from_addr):
                self.graph.add_node(from_addr, 
                                  blockchain=blockchain,
                                  first_seen=timestamp,
                                  last_seen=timestamp,
                                  total_sent=0,
                                  total_received=0,
                                  transaction_count=0)
            
            if not self.graph.has_node(to_addr):
                self.graph.add_node(to_addr,
                                  blockchain=blockchain,
                                  first_seen=timestamp,
                                  last_seen=timestamp,
                                  total_sent=0,
                                  total_received=0,
                                  transaction_count=0)
            
            # Update node attributes
            self.graph.nodes[from_addr]['last_seen'] = max(
                self.graph.nodes[from_addr]['last_seen'], timestamp
            )
            self.graph.nodes[from_addr]['first_seen'] = min(
                self.graph.nodes[from_addr]['first_seen'], timestamp
            )
            self.graph.nodes[from_addr]['total_sent'] += amount
            self.graph.nodes[from_addr]['transaction_count'] += 1
            
            self.graph.nodes[to_addr]['last_seen'] = max(
                self.graph.nodes[to_addr]['last_seen'], timestamp
            )
            self.graph.nodes[to_addr]['first_seen'] = min(
                self.graph.nodes[to_addr]['first_seen'], timestamp
            )
            self.graph.nodes[to_addr]['total_received'] += amount
            self.graph.nodes[to_addr]['transaction_count'] += 1
            
            # Add edge with transaction attributes
            if self.graph.has_edge(from_addr, to_addr):
                # Update existing edge
                edge_data = self.graph[from_addr][to_addr]
                edge_data['total_amount'] += amount
                edge_data['transaction_count'] += 1
                edge_data['transactions'].append({
                    'hash': tx_hash,
                    'amount': amount,
                    'timestamp': timestamp
                })
            else:
                # Create new edge
                self.graph.add_edge(from_addr, to_addr,
                                  total_amount=amount,
                                  transaction_count=1,
                                  transactions=[{
                                      'hash': tx_hash,
                                      'amount': amount,
                                      'timestamp': timestamp
                                  }])
        
        logger.info(f"Built graph with {self.graph.number_of_nodes()} nodes and {self.graph.number_of_edges()} edges")
        return self.graph
    
    def calculate_centrality_metrics(self, address: str = None) -> Dict[str, Dict[str, float]]:
        """
        Calculate centrality metrics for all nodes or specific address
        
        Args:
            address: Specific address to calculate metrics for (optional)
            
        Returns:
            Dictionary of centrality metrics
        """
        if self.graph.number_of_nodes() == 0:
            return {}
        
        metrics = {}
        
        # Calculate degree centrality
        in_degree = dict(self.graph.in_degree())
        out_degree = dict(self.graph.out_degree())
        total_degree = {node: in_degree.get(node, 0) + out_degree.get(node, 0) 
                       for node in self.graph.nodes()}
        
        # Normalize degree centrality
        max_degree = max(total_degree.values()) if total_degree else 1
        degree_centrality = {node: degree / max_degree for node, degree in total_degree.items()}
        
        # Calculate betweenness centrality
        try:
            betweenness = nx.betweenness_centrality(self.graph, normalized=True)
        except:
            betweenness = {node: 0.0 for node in self.graph.nodes()}
        
        # Calculate clustering coefficient (using undirected version)
        self.undirected_graph = self.graph.to_undirected()
        try:
            clustering = nx.clustering(self.undirected_graph)
        except:
            clustering = {node: 0.0 for node in self.graph.nodes()}
        
        # Calculate PageRank
        try:
            pagerank = nx.pagerank(self.graph)
        except:
            pagerank = {node: 0.0 for node in self.graph.nodes()}
        
        # Calculate eigenvector centrality
        try:
            eigenvector = nx.eigenvector_centrality_numpy(self.graph)
        except:
            eigenvector = {node: 0.0 for node in self.graph.nodes()}
        
        # Combine metrics
        for node in self.graph.nodes():
            if address is None or node == address:
                metrics[node] = {
                    'degree_centrality': degree_centrality.get(node, 0.0),
                    'in_degree': in_degree.get(node, 0),
                    'out_degree': out_degree.get(node, 0),
                    'betweenness_centrality': betweenness.get(node, 0.0),
                    'clustering_coefficient': clustering.get(node, 0.0),
                    'pagerank': pagerank.get(node, 0.0),
                    'eigenvector_centrality': eigenvector.get(node, 0.0)
                }
        
        return metrics
    
    def find_shortest_paths(self, source: str, target: str = None, max_paths: int = 10) -> List[List[str]]:
        """
        Find shortest paths between addresses
        
        Args:
            source: Source address
            target: Target address (optional)
            max_paths: Maximum number of paths to return
            
        Returns:
            List of paths (each path is a list of addresses)
        """
        try:
            if target:
                # Find shortest path between specific source and target
                if nx.has_path(self.graph, source, target):
                    path = nx.shortest_path(self.graph, source, target)
                    return [path]
                else:
                    return []
            else:
                # Find shortest paths from source to all other nodes
                paths = []
                lengths = nx.single_source_shortest_path_length(self.graph, source)
                
                # Sort by path length and return top paths
                sorted_targets = sorted(lengths.items(), key=lambda x: x[1])[:max_paths]
                
                for target, length in sorted_targets:
                    if target != source:
                        path = nx.shortest_path(self.graph, source, target)
                        paths.append(path)
                
                return paths
                
        except Exception as e:
            logger.error(f"Error finding shortest paths: {str(e)}")
            return []
    
    def detect_communities(self) -> Dict[str, int]:
        """
        Detect communities in the transaction graph
        
        Returns:
            Dictionary mapping addresses to community IDs
        """
        try:
            # Use Louvain community detection on undirected graph
            import community as community_louvain
            
            communities = community_louvain.best_partition(self.undirected_graph)
            return communities
            
        except ImportError:
            logger.warning("python-louvain not installed, using simple connected components")
            # Fallback to connected components
            communities = {}
            for i, component in enumerate(nx.connected_components(self.undirected_graph)):
                for node in component:
                    communities[node] = i
            return communities
        except Exception as e:
            logger.error(f"Error detecting communities: {str(e)}")
            return {}
    
    def find_suspicious_structures(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Find suspicious graph structures
        
        Returns:
            Dictionary of suspicious structures by type
        """
        suspicious = {
            'hub_nodes': [],
            'bridge_nodes': [],
            'isolated_clusters': [],
            'circular_transactions': []
        }
        
        try:
            # Find hub nodes (high degree centrality)
            centrality = self.calculate_centrality_metrics()
            degree_threshold = np.percentile([m['degree_centrality'] for m in centrality.values()], 95)
            
            for addr, metrics in centrality.items():
                if metrics['degree_centrality'] >= degree_threshold:
                    suspicious['hub_nodes'].append({
                        'address': addr,
                        'degree_centrality': metrics['degree_centrality'],
                        'in_degree': metrics['in_degree'],
                        'out_degree': metrics['out_degree']
                    })
            
            # Find bridge nodes (high betweenness centrality)
            betweenness_threshold = np.percentile([m['betweenness_centrality'] for m in centrality.values()], 95)
            
            for addr, metrics in centrality.items():
                if metrics['betweenness_centrality'] >= betweenness_threshold:
                    suspicious['bridge_nodes'].append({
                        'address': addr,
                        'betweenness_centrality': metrics['betweenness_centrality']
                    })
            
            # Find isolated clusters
            communities = self.detect_communities()
            community_sizes = defaultdict(int)
            for addr, comm_id in communities.items():
                community_sizes[comm_id] += 1
            
            # Find small isolated communities (size < 5)
            small_communities = [comm_id for comm_id, size in community_sizes.items() if size < 5 and size > 1]
            
            for comm_id in small_communities:
                cluster_nodes = [addr for addr, c in communities.items() if c == comm_id]
                suspicious['isolated_clusters'].append({
                    'community_id': comm_id,
                    'nodes': cluster_nodes,
                    'size': len(cluster_nodes)
                })
            
            # Find circular transactions (cycles)
            try:
                cycles = list(nx.simple_cycles(self.graph))
                for cycle in cycles[:10]:  # Limit to first 10 cycles
                    if len(cycle) >= 3:  # Only consider cycles with 3+ nodes
                        suspicious['circular_transactions'].append({
                            'cycle': cycle,
                            'length': len(cycle)
                        })
            except:
                pass
            
        except Exception as e:
            logger.error(f"Error finding suspicious structures: {str(e)}")
        
        return suspicious
    
    def get_transaction_flow_analysis(self, address: str, time_window_hours: int = 24) -> Dict[str, Any]:
        """
        Analyze transaction flow for a specific address within a time window
        
        Args:
            address: Target address
            time_window_hours: Time window in hours
            
        Returns:
            Dictionary with flow analysis results
        """
        try:
            if not self.graph.has_node(address):
                return {}
            
            node_data = self.graph.nodes[address]
            
            # Get incoming and outgoing transactions within time window
            current_time = datetime.now()
            time_threshold = current_time - timedelta(hours=time_window_hours)
            
            incoming_flows = []
            outgoing_flows = []
            
            # Analyze incoming edges
            for pred in self.graph.predecessors(address):
                edge_data = self.graph[pred][address]
                for tx in edge_data.get('transactions', []):
                    tx_time = datetime.fromisoformat(tx['timestamp'].replace('Z', '+00:00'))
                    if tx_time >= time_threshold:
                        incoming_flows.append({
                            'from_address': pred,
                            'amount': tx['amount'],
                            'timestamp': tx['timestamp'],
                            'tx_hash': tx['hash']
                        })
            
            # Analyze outgoing edges
            for succ in self.graph.successors(address):
                edge_data = self.graph[address][succ]
                for tx in edge_data.get('transactions', []):
                    tx_time = datetime.fromisoformat(tx['timestamp'].replace('Z', '+00:00'))
                    if tx_time >= time_threshold:
                        outgoing_flows.append({
                            'to_address': succ,
                            'amount': tx['amount'],
                            'timestamp': tx['timestamp'],
                            'tx_hash': tx['hash']
                        })
            
            # Calculate flow metrics
            total_incoming = sum(flow['amount'] for flow in incoming_flows)
            total_outgoing = sum(flow['amount'] for flow in outgoing_flows)
            net_flow = total_incoming - total_outgoing
            
            # Calculate transaction velocity (transactions per hour)
            total_transactions = len(incoming_flows) + len(outgoing_flows)
            velocity = total_transactions / time_window_hours if time_window_hours > 0 else 0
            
            return {
                'address': address,
                'time_window_hours': time_window_hours,
                'incoming_flows': incoming_flows,
                'outgoing_flows': outgoing_flows,
                'total_incoming': total_incoming,
                'total_outgoing': total_outgoing,
                'net_flow': net_flow,
                'transaction_velocity': velocity,
                'unique_counterparties': len(set(flow['from_address'] for flow in incoming_flows) | 
                                           set(flow['to_address'] for flow in outgoing_flows))
            }
            
        except Exception as e:
            logger.error(f"Error in transaction flow analysis: {str(e)}")
            return {}
    
    def get_graph_statistics(self) -> Dict[str, Any]:
        """
        Get overall graph statistics
        
        Returns:
            Dictionary with graph statistics
        """
        try:
            if self.graph.number_of_nodes() == 0:
                return {}
            
            # Basic statistics
            stats = {
                'nodes': self.graph.number_of_nodes(),
                'edges': self.graph.number_of_edges(),
                'density': nx.density(self.graph),
                'is_strongly_connected': nx.is_strongly_connected(self.graph),
                'is_weakly_connected': nx.is_weakly_connected(self.graph),
                'number_of_strongly_connected_components': nx.number_strongly_connected_components(self.graph),
                'number_of_weakly_connected_components': nx.number_weakly_connected_components(self.graph)
            }
            
            # Degree statistics
            in_degrees = [d for n, d in self.graph.in_degree()]
            out_degrees = [d for n, d in self.graph.out_degree()]
            
            if in_degrees:
                stats['in_degree_stats'] = {
                    'mean': np.mean(in_degrees),
                    'median': np.median(in_degrees),
                    'std': np.std(in_degrees),
                    'max': max(in_degrees),
                    'min': min(in_degrees)
                }
            
            if out_degrees:
                stats['out_degree_stats'] = {
                    'mean': np.mean(out_degrees),
                    'median': np.median(out_degrees),
                    'std': np.std(out_degrees),
                    'max': max(out_degrees),
                    'min': min(out_degrees)
                }
            
            # Path statistics
            if nx.is_weakly_connected(self.graph):
                try:
                    avg_path_length = nx.average_shortest_path_length(self.undirected_graph)
                    stats['average_path_length'] = avg_path_length
                except:
                    pass
            
            return stats
            
        except Exception as e:
            logger.error(f"Error calculating graph statistics: {str(e)}")
            return {}
    
    def export_graph_data(self, format: str = 'json') -> str:
        """
        Export graph data for visualization
        
        Args:
            format: Export format ('json', 'gexf', 'graphml')
            
        Returns:
            String representation of graph data or file path
        """
        try:
            if format == 'json':
                # Convert to JSON format for web visualization
                nodes = []
                edges = []
                
                for node in self.graph.nodes():
                    node_data = self.graph.nodes[node]
                    nodes.append({
                        'id': node,
                        'blockchain': node_data.get('blockchain'),
                        'transaction_count': node_data.get('transaction_count', 0),
                        'total_sent': node_data.get('total_sent', 0),
                        'total_received': node_data.get('total_received', 0)
                    })
                
                for source, target in self.graph.edges():
                    edge_data = self.graph[source][target]
                    edges.append({
                        'source': source,
                        'target': target,
                        'total_amount': edge_data.get('total_amount', 0),
                        'transaction_count': edge_data.get('transaction_count', 0)
                    })
                
                return json.dumps({'nodes': nodes, 'edges': edges}, indent=2)
            
            elif format == 'gexf':
                import tempfile
                temp_file = tempfile.NamedTemporaryFile(suffix='.gexf', delete=False)
                nx.write_gexf(self.graph, temp_file.name)
                return temp_file.name
            
            elif format == 'graphml':
                import tempfile
                temp_file = tempfile.NamedTemporaryFile(suffix='.graphml', delete=False)
                nx.write_graphml(self.graph, temp_file.name)
                return temp_file.name
            
        except Exception as e:
            logger.error(f"Error exporting graph data: {str(e)}")
            return ""
