"""
Blockchain API Integration Module
Handles fetching Bitcoin and Ethereum transactions from various APIs
"""

import os
import asyncio
import aiohttp
from typing import List, Dict, Optional, Any
from datetime import datetime
import logging
from dotenv import load_dotenv

# Import demo data for testing
try:
    from demo_data import get_demo_transactions
    DEMO_MODE_AVAILABLE = True
except ImportError:
    DEMO_MODE_AVAILABLE = False

load_dotenv()

logger = logging.getLogger(__name__)

class BlockchainAPI:
    """Main class for blockchain API interactions"""
    
    def __init__(self):
        self.blockcypher_api_key = os.getenv('BLOCKCYPHER_API_KEY')
        self.etherscan_api_key = os.getenv('ETHERSCAN_API_KEY')
        self.base_urls = {
            'blockcypher': 'https://api.blockcypher.com/v1/btc/main',
            'etherscan': 'https://api.etherscan.io/api'
        }
    
    async def fetch_bitcoin_transactions(self, address: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Fetch Bitcoin transactions for a given address using BlockCypher API
        
        Args:
            address: Bitcoin wallet address
            limit: Maximum number of transactions to fetch
            
        Returns:
            List of transaction dictionaries
        """
        try:
            url = f"{self.base_urls['blockcypher']}/addrs/{address}/full"
            params = {
                'limit': limit,
                'token': self.blockcypher_api_key,
                'includeHex': 'false'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._parse_bitcoin_transactions(data, address)
                    else:
                        logger.error(f"BlockCypher API error: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"Error fetching Bitcoin transactions: {str(e)}")
            return []
    
    def _parse_bitcoin_transactions(self, data: Dict, address: str) -> List[Dict[str, Any]]:
        """Parse Bitcoin transaction data from BlockCypher response"""
        transactions = []
        
        if not data.get('txs'):
            return transactions
            
        for tx in data['txs']:
            # Calculate total amount sent/received
            total_received = 0
            total_sent = 0
            
            for output in tx.get('outputs', []):
                if any(addr['address'] == address for addr in output.get('addresses', [])):
                    total_received += output.get('value', 0) / 1e8  # Convert satoshis to BTC
            
            for input_tx in tx.get('inputs', []):
                if any(addr['address'] == address for addr in input_tx.get('addresses', [])):
                    total_sent += input_tx.get('output_value', 0) / 1e8
            
            transaction = {
                'tx_hash': tx.get('hash'),
                'block_height': tx.get('block_height'),
                'timestamp': datetime.fromtimestamp(tx.get('received', 0)).isoformat(),
                'from_address': address,
                'to_addresses': [addr['address'] for output in tx.get('outputs', []) 
                                for addr in output.get('addresses', []) if addr['address'] != address],
                'amount_received': total_received,
                'amount_sent': total_sent,
                'fee': tx.get('fees', 0) / 1e8,
                'confirmations': tx.get('confirmations', 0),
                'blockchain': 'bitcoin'
            }
            
            transactions.append(transaction)
        
        return transactions
    
    async def fetch_ethereum_transactions(self, address: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Fetch Ethereum transactions for a given address using Etherscan API
        
        Args:
            address: Ethereum wallet address
            limit: Maximum number of transactions to fetch
            
        Returns:
            List of transaction dictionaries
        """
        try:
            url = self.base_urls['etherscan']
            params = {
                'module': 'account',
                'action': 'txlist',
                'address': address,
                'startblock': 0,
                'endblock': 99999999,
                'page': 1,
                'offset': limit,
                'sort': 'desc',
                'apikey': self.etherscan_api_key
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data.get('status') == '1':
                            return self._parse_ethereum_transactions(data.get('result', []), address)
                    else:
                        logger.error(f"Etherscan API error: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"Error fetching Ethereum transactions: {str(e)}")
            return []
    
    def _parse_ethereum_transactions(self, txs: List[Dict], address: str) -> List[Dict[str, Any]]:
        """Parse Ethereum transaction data from Etherscan response"""
        transactions = []
        
        for tx in txs:
            # Convert values from Wei to Ether
            value_ether = int(tx.get('value', 0)) / 1e18
            gas_price_ether = int(tx.get('gasPrice', 0)) / 1e18
            fee_ether = int(tx.get('gas', 0)) * gas_price_ether
            
            transaction = {
                'tx_hash': tx.get('hash'),
                'block_number': int(tx.get('blockNumber', 0)),
                'timestamp': datetime.fromtimestamp(int(tx.get('timeStamp', 0))).isoformat(),
                'from_address': tx.get('from'),
                'to_address': tx.get('to'),
                'amount': value_ether,
                'fee': fee_ether,
                'gas_used': int(tx.get('gasUsed', 0)),
                'gas_limit': int(tx.get('gas', 0)),
                'confirmations': int(tx.get('confirmations', 0)),
                'blockchain': 'ethereum'
            }
            
            # Determine if this is incoming or outgoing for the target address
            if tx.get('from', '').lower() == address.lower():
                transaction['amount_sent'] = value_ether
                transaction['amount_received'] = 0
            elif tx.get('to', '').lower() == address.lower():
                transaction['amount_received'] = value_ether
                transaction['amount_sent'] = 0
            else:
                continue  # Skip transactions not involving the target address
            
            transactions.append(transaction)
        
        return transactions
    
    async def fetch_transactions(self, address: str, blockchain: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Fetch transactions for a given address based on blockchain type
        
        Args:
            address: Wallet address
            blockchain: 'bitcoin' or 'ethereum'
            limit: Maximum number of transactions
            
        Returns:
            List of transaction dictionaries
        """
        # Check if we're in demo mode (using test API keys)
        if (self.blockcypher_api_key == 'test_key' or 
            self.etherscan_api_key == 'test_key' or 
            not self.blockcypher_api_key or 
            not self.etherscan_api_key):
            
            if DEMO_MODE_AVAILABLE:
                logger.info(f"Using demo data for {address} on {blockchain}")
                return get_demo_transactions(address, blockchain)
            else:
                logger.warning("Demo mode not available, returning empty transactions")
                return []
        
        # Use real API calls
        if blockchain.lower() == 'bitcoin':
            return await self.fetch_bitcoin_transactions(address, limit)
        elif blockchain.lower() == 'ethereum':
            return await self.fetch_ethereum_transactions(address, limit)
        else:
            logger.error(f"Unsupported blockchain: {blockchain}")
            return []
    
    async def get_address_balance(self, address: str, blockchain: str) -> Optional[float]:
        """
        Get current balance for a given address
        
        Args:
            address: Wallet address
            blockchain: 'bitcoin' or 'ethereum'
            
        Returns:
            Current balance in native currency
        """
        try:
            if blockchain.lower() == 'bitcoin':
                url = f"{self.base_urls['blockcypher']}/addrs/{address}/balance"
                params = {'token': self.blockcypher_api_key}
                
                async with aiohttp.ClientSession() as session:
                    async with session.get(url, params=params) as response:
                        if response.status == 200:
                            data = await response.json()
                            return data.get('balance', 0) / 1e8  # Convert satoshis to BTC
                            
            elif blockchain.lower() == 'ethereum':
                url = self.base_urls['etherscan']
                params = {
                    'module': 'account',
                    'action': 'balance',
                    'address': address,
                    'tag': 'latest',
                    'apikey': self.etherscan_api_key
                }
                
                async with aiohttp.ClientSession() as session:
                    async with session.get(url, params=params) as response:
                        if response.status == 200:
                            data = await response.json()
                            if data.get('status') == '1':
                                return int(data.get('result', 0)) / 1e18  # Convert Wei to Ether
                                
        except Exception as e:
            logger.error(f"Error fetching balance: {str(e)}")
            
        return None

# Sample test wallets for demonstration
SAMPLE_WALLETS = {
    'bitcoin': [
        '1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa',  # Bitcoin Genesis address
        'bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq',  # Example address
        '1FeexV6bxbB4vCNi4LsWP6NvFqJsn6rM1',  # Additional wallet 1
        'bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh',  # Additional wallet 2
        '1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2',  # Additional wallet 3
        'bc1qw508d6qe8j7gx5r3p8f6y4c9v2x1z2w3k4m5n6',  # Additional wallet 4
        '12c6DSiU4Rq3P4ZxziKxzrL5LmMBrzjrJX',  # Additional wallet 5
        # Add your Ganache/MetaMask Bitcoin wallets here
    ],
    'ethereum': [
        '0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045',  # Vitalik Buterin's address
        '0x742d35Cc6634C0532925a3b8D4C9db96C4b4Db45',  # Example address
        '0xAb5801a7D398351b8bE11C439e05C5B3259aeC9B',  # Additional wallet 1
        '0x00f89e817cd7f94c6a0c78f5d865f4759c1f88d6',  # Additional wallet 2
        '0x281055afc982d96fab65b3a49cac8b1687888862',  # Additional wallet 3
        '0x4760d59d6c842bc22c85f6c6a0d21d07a42c55d6',  # Additional wallet 4
        '0x5aAeb6053f3E94C9b9A09f33669435E7Ef1BeAed',  # Additional wallet 5
        # Add your Ganache/MetaMask Ethereum wallets here
        'YOUR_GANACHE_WALLET_1',  # Replace with your Ganache wallet
        'YOUR_METAMASK_WALLET_1',  # Replace with your MetaMask wallet
        '0xYourRealMetaMaskWallet1234567890abcdef',  # Real MetaMask wallet that opens extension
    ]
}
