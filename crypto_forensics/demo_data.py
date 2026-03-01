"""
Demo data for testing without API keys
"""

import json
from datetime import datetime, timedelta

# Sample Bitcoin transactions for demo
SAMPLE_BITCOIN_TRANSACTIONS = [
    {
        "tx_hash": "1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r9s0t1u2v3w4x5y6z",
        "blockchain": "bitcoin",
        "from_address": "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa",
        "to_address": "bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq",
        "amount_sent": 0.5,
        "amount_received": 0.0,
        "fee": 0.0001,
        "timestamp": (datetime.now() - timedelta(hours=48)).isoformat(),
        "block_number": 750000,
        "confirmations": 100
    },
    {
        "tx_hash": "2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r9s0t1u2v3w4x5y6z7a8b9c0d",
        "blockchain": "bitcoin",
        "from_address": "bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq",
        "to_address": "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa",
        "amount_sent": 0.3,
        "amount_received": 0.0,
        "fee": 0.0001,
        "timestamp": (datetime.now() - timedelta(hours=36)).isoformat(),
        "block_number": 750001,
        "confirmations": 99
    },
    {
        "tx_hash": "3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r9s0t1u2v3w4x5y6z7a8b9c0d1e2f",
        "blockchain": "bitcoin",
        "from_address": "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa",
        "to_address": "bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh",
        "amount_sent": 0.1,
        "amount_received": 0.0,
        "fee": 0.0001,
        "timestamp": (datetime.now() - timedelta(hours=24)).isoformat(),
        "block_number": 750002,
        "confirmations": 98
    },
    {
        "tx_hash": "4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r9s0t1u2v3w4x5y6z7a8b9c0d1e2f3g4h",
        "blockchain": "bitcoin",
        "from_address": "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa",
        "to_address": "bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq",
        "amount_sent": 0.05,
        "amount_received": 0.0,
        "fee": 0.0001,
        "timestamp": (datetime.now() - timedelta(hours=12)).isoformat(),
        "block_number": 750003,
        "confirmations": 97
    },
    {
        "tx_hash": "5e6f7g8h9i0j1k2l3m4n5o6p7q8r9s0t1u2v3w4x5y6z7a8b9c0d1e2f3g4h5i6j",
        "blockchain": "bitcoin",
        "from_address": "bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq",
        "to_address": "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa",
        "amount_sent": 0.02,
        "amount_received": 0.0,
        "fee": 0.0001,
        "timestamp": (datetime.now() - timedelta(hours=6)).isoformat(),
        "block_number": 750004,
        "confirmations": 96
    }
]

# Additional Bitcoin wallet addresses for testing
ADDITIONAL_BITCOIN_WALLETS = {
    "1FeexV6bxbB4vCNi4LsWP6NvFqJsn6rM1": [
        {
            "tx_hash": "6f7g8h9i0j1k2l3m4n5o6p7q8r9s0t1u2v3w4x5y6z7a8b9c0d1e2f3g4h5i6j7k",
            "blockchain": "bitcoin",
            "from_address": "1FeexV6bxbB4vCNi4LsWP6NvFqJsn6rM1",
            "to_address": "bc1qw508d6qe8j7gx5r3p8f6y4c9v2x1z2w3k4m5n6",
            "amount_sent": 1.2,
            "amount_received": 0.0,
            "fee": 0.0002,
            "timestamp": (datetime.now() - timedelta(hours=72)).isoformat(),
            "block_number": 749950,
            "confirmations": 150
        },
        {
            "tx_hash": "7g8h9i0j1k2l3m4n5o6p7q8r9s0t1u2v3w4x5y6z7a8b9c0d1e2f3g4h5i6j7k8l",
            "blockchain": "bitcoin",
            "from_address": "bc1qw508d6qe8j7gx5r3p8f6y4c9v2x1z2w3k4m5n6",
            "to_address": "1FeexV6bxbB4vCNi4LsWP6NvFqJsn6rM1",
            "amount_sent": 0.8,
            "amount_received": 0.0,
            "fee": 0.00015,
            "timestamp": (datetime.now() - timedelta(hours=60)).isoformat(),
            "block_number": 749951,
            "confirmations": 149
        }
    ],
    "bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh": [
        {
            "tx_hash": "8h9i0j1k2l3m4n5o6p7q8r9s0t1u2v3w4x5y6z7a8b9c0d1e2f3g4h5i6j7k8l9m",
            "blockchain": "bitcoin",
            "from_address": "bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh",
            "to_address": "bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq",
            "amount_sent": 0.25,
            "amount_received": 0.0,
            "fee": 0.0001,
            "timestamp": (datetime.now() - timedelta(hours=48)).isoformat(),
            "block_number": 749952,
            "confirmations": 148
        }
    ],
    "1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2": [
        {
            "tx_hash": "9i0j1k2l3m4n5o6p7q8r9s0t1u2v3w4x5y6z7a8b9c0d1e2f3g4h5i6j7k8l9m0n",
            "blockchain": "bitcoin",
            "from_address": "1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2",
            "to_address": "bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh",
            "amount_sent": 2.5,
            "amount_received": 0.0,
            "fee": 0.0003,
            "timestamp": (datetime.now() - timedelta(hours=36)).isoformat(),
            "block_number": 749953,
            "confirmations": 147
        }
    ],
    "bc1qw508d6qe8j7gx5r3p8f6y4c9v2x1z2w3k4m5n6": [
        {
            "tx_hash": "0j1k2l3m4n5o6p7q8r9s0t1u2v3w4x5y6z7a8b9c0d1e2f3g4h5i6j7k8l9m0n1o",
            "blockchain": "bitcoin",
            "from_address": "bc1qw508d6qe8j7gx5r3p8f6y4c9v2x1z2w3k4m5n6",
            "to_address": "1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2",
            "amount_sent": 1.8,
            "amount_received": 0.0,
            "fee": 0.00025,
            "timestamp": (datetime.now() - timedelta(hours=24)).isoformat(),
            "block_number": 749954,
            "confirmations": 146
        }
    ],
    "12c6DSiU4Rq3P4ZxziKxzrL5LmMBrzjrJX": [
        {
            "tx_hash": "1k2l3m4n5o6p7q8r9s0t1u2v3w4x5y6z7a8b9c0d1e2f3g4h5i6j7k8l9m0n1o2p",
            "blockchain": "bitcoin",
            "from_address": "12c6DSiU4Rq3P4ZxziKxzrL5LmMBrzjrJX",
            "to_address": "1FeexV6bxbB4vCNi4LsWP6NvFqJsn6rM1",
            "amount_sent": 0.75,
            "amount_received": 0.0,
            "fee": 0.00012,
            "timestamp": (datetime.now() - timedelta(hours=18)).isoformat(),
            "block_number": 749955,
            "confirmations": 145
        }
    ]
}

# Sample Ethereum transactions for demo
SAMPLE_ETHEREUM_TRANSACTIONS = [
    {
        "tx_hash": "0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef",
        "blockchain": "ethereum",
        "from_address": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
        "to_address": "0x742d35Cc6634C0532925a3b8D4C9db96C4b4Db45",
        "amount_sent": 1.5,
        "amount_received": 0.0,
        "fee": 0.002,
        "timestamp": (datetime.now() - timedelta(hours=24)).isoformat(),
        "block_number": 18000000,
        "confirmations": 50,
        "gas_used": 21000,
        "gas_limit": 21000
    },
    {
        "tx_hash": "0x234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef1",
        "blockchain": "ethereum",
        "from_address": "0x742d35Cc6634C0532925a3b8D4C9db96C4b4Db45",
        "to_address": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
        "amount_sent": 0.8,
        "amount_received": 0.0,
        "fee": 0.0015,
        "timestamp": (datetime.now() - timedelta(hours=18)).isoformat(),
        "block_number": 18000001,
        "confirmations": 49,
        "gas_used": 21000,
        "gas_limit": 21000
    },
    {
        "tx_hash": "0x34567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef12",
        "blockchain": "ethereum",
        "from_address": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
        "to_address": "0x742d35Cc6634C0532925a3b8D4C9db96C4b4Db45",
        "amount_sent": 0.3,
        "amount_received": 0.0,
        "fee": 0.001,
        "timestamp": (datetime.now() - timedelta(hours=12)).isoformat(),
        "block_number": 18000002,
        "confirmations": 48,
        "gas_used": 21000,
        "gas_limit": 21000
    }
]

# Additional Ethereum wallet addresses for testing
ADDITIONAL_ETHEREUM_WALLETS = {
    "0xAb5801a7D398351b8bE11C439e05C5B3259aeC9B": [
        {
            "tx_hash": "0x4567890abcdef1234567890abcdef1234567890abcdef123",
            "blockchain": "ethereum",
            "from_address": "0xAb5801a7D398351b8bE11C439e05C5B3259aeC9B",
            "to_address": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
            "amount_sent": 2.3,
            "amount_received": 0.0,
            "fee": 0.0025,
            "timestamp": (datetime.now() - timedelta(hours=36)).isoformat(),
            "block_number": 18000003,
            "confirmations": 47,
            "gas_used": 21000,
            "gas_limit": 21000
        },
        {
            "tx_hash": "0x567890abcdef1234567890abcdef1234567890abcdef1234",
            "blockchain": "ethereum",
            "from_address": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
            "to_address": "0xAb5801a7D398351b8bE11C439e05C5B3259aeC9B",
            "amount_sent": 1.2,
            "amount_received": 0.0,
            "fee": 0.0018,
            "timestamp": (datetime.now() - timedelta(hours=30)).isoformat(),
            "block_number": 18000004,
            "confirmations": 46,
            "gas_used": 21000,
            "gas_limit": 21000
        }
    ],
    "0x00f89e817cd7f94c6a0c78f5d865f4759c1f88d6": [
        {
            "tx_hash": "0x67890abcdef1234567890abcdef1234567890abcdef12345",
            "blockchain": "ethereum",
            "from_address": "0x00f89e817cd7f94c6a0c78f5d865f4759c1f88d6",
            "to_address": "0x742d35Cc6634C0532925a3b8D4C9db96C4b4Db45",
            "amount_sent": 0.95,
            "amount_received": 0.0,
            "fee": 0.0012,
            "timestamp": (datetime.now() - timedelta(hours=24)).isoformat(),
            "block_number": 18000005,
            "confirmations": 45,
            "gas_used": 21000,
            "gas_limit": 21000
        }
    ],
    "0x281055afc982d96fab65b3a49cac8b1687888862": [
        {
            "tx_hash": "0x7890abcdef1234567890abcdef1234567890abcdef123456",
            "blockchain": "ethereum",
            "from_address": "0x281055afc982d96fab65b3a49cac8b1687888862",
            "to_address": "0x00f89e817cd7f94c6a0c78f5d865f4759c1f88d6",
            "amount_sent": 3.7,
            "amount_received": 0.0,
            "fee": 0.0032,
            "timestamp": (datetime.now() - timedelta(hours=18)).isoformat(),
            "block_number": 18000006,
            "confirmations": 44,
            "gas_used": 21000,
            "gas_limit": 21000
        }
    ],
    "0x4760d59d6c842bc22c85f6c6a0d21d07a42c55d6": [
        {
            "tx_hash": "0x890abcdef1234567890abcdef1234567890abcdef1234567",
            "blockchain": "ethereum",
            "from_address": "0x4760d59d6c842bc22c85f6c6a0d21d07a42c55d6",
            "to_address": "0x281055afc982d96fab65b3a49cac8b1687888862",
            "amount_sent": 1.85,
            "amount_received": 0.0,
            "fee": 0.0021,
            "timestamp": (datetime.now() - timedelta(hours=12)).isoformat(),
            "block_number": 18000007,
            "confirmations": 43,
            "gas_used": 21000,
            "gas_limit": 21000
        }
    ],
    "0x5aAeb6053f3E94C9b9A09f33669435E7Ef1BeAed": [
        {
            "tx_hash": "0x90abcdef1234567890abcdef1234567890abcdef12345678",
            "blockchain": "ethereum",
            "from_address": "0x5aAeb6053f3E94C9b9A09f33669435E7Ef1BeAed",
            "to_address": "0x4760d59d6c842bc22c85f6c6a0d21d07a42c55d6",
            "amount_sent": 0.65,
            "amount_received": 0.0,
            "fee": 0.0011,
            "timestamp": (datetime.now() - timedelta(hours=6)).isoformat(),
            "block_number": 18000008,
            "confirmations": 42,
            "gas_used": 21000,
            "gas_limit": 21000
        }
    ],
    "YOUR_GANACHE_WALLET_1": [
        {
            "tx_hash": "0xganache1234567890abcdef1234567890abcdef12345678",
            "blockchain": "ethereum",
            "from_address": "YOUR_GANACHE_WALLET_1",
            "to_address": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
            "amount_sent": 1.0,
            "amount_received": 0.0,
            "fee": 0.0015,
            "timestamp": (datetime.now() - timedelta(hours=8)).isoformat(),
            "block_number": 18000009,
            "confirmations": 41,
            "gas_used": 21000,
            "gas_limit": 21000
        }
    ],
    "YOUR_METAMASK_WALLET_1": [
        {
            "tx_hash": "0xmetamask1234567890abcdef1234567890abcdef123456",
            "blockchain": "ethereum",
            "from_address": "YOUR_METAMASK_WALLET_1",
            "to_address": "0x742d35Cc6634C0532925a3b8D4C9db96C4b4Db45",
            "amount_sent": 2.5,
            "amount_received": 0.0,
            "fee": 0.0028,
            "timestamp": (datetime.now() - timedelta(hours=4)).isoformat(),
            "block_number": 18000010,
            "confirmations": 40,
            "gas_used": 21000,
            "gas_limit": 21000
        }
    ],
    "0xYourRealMetaMaskWallet1234567890abcdef": [
        {
            "tx_hash": "0xrealwallet1234567890abcdef1234567890abcdef123456",
            "blockchain": "ethereum",
            "from_address": "0xYourRealMetaMaskWallet1234567890abcdef",
            "to_address": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
            "amount_sent": 5.0,
            "amount_received": 0.0,
            "fee": 0.0035,
            "timestamp": (datetime.now() - timedelta(hours=2)).isoformat(),
            "block_number": 18000011,
            "confirmations": 39,
            "gas_used": 21000,
            "gas_limit": 21000
        }
    ]
}

def get_demo_transactions(address: str, blockchain: str):
    """Get demo transactions for testing"""
    all_transactions = []
    
    if blockchain == "bitcoin":
        # Get original sample transactions
        all_transactions.extend([tx for tx in SAMPLE_BITCOIN_TRANSACTIONS if tx["from_address"] == address or tx["to_address"] == address])
        
        # Get additional wallet transactions
        if address in ADDITIONAL_BITCOIN_WALLETS:
            all_transactions.extend(ADDITIONAL_BITCOIN_WALLETS[address])
            
        # Also check if address appears as recipient in additional wallets
        for wallet_addr, transactions in ADDITIONAL_BITCOIN_WALLETS.items():
            for tx in transactions:
                if tx["to_address"] == address or tx["from_address"] == address:
                    all_transactions.append(tx)
                    
    elif blockchain == "ethereum":
        # Get original sample transactions
        all_transactions.extend([tx for tx in SAMPLE_ETHEREUM_TRANSACTIONS if tx["from_address"] == address or tx["to_address"] == address])
        
        # Get additional wallet transactions
        if address in ADDITIONAL_ETHEREUM_WALLETS:
            all_transactions.extend(ADDITIONAL_ETHEREUM_WALLETS[address])
            
        # Also check if address appears as recipient in additional wallets
        for wallet_addr, transactions in ADDITIONAL_ETHEREUM_WALLETS.items():
            for tx in transactions:
                if tx["to_address"] == address or tx["from_address"] == address:
                    all_transactions.append(tx)
    
    return all_transactions
