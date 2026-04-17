import hashlib
import json
from typing import Dict, Any, Optional
from web3 import Web3
from web3.middleware import geth_poa_middleware
import os
from config import config

class BlockchainService:
    """Service for storing security report hashes on blockchain"""

    def __init__(self):
        # Connect to Polygon (Matic) network for low-cost transactions
        self.w3 = Web3(Web3.HTTPProvider(config.BLOCKCHAIN_RPC_URL or "https://polygon-rpc.com/"))

        # Add PoA middleware for Polygon
        self.w3.middleware_onion.inject(geth_poa_middleware, layer=0)

        # Contract address for storing hashes (you'd deploy a simple contract)
        self.contract_address = config.BLOCKCHAIN_CONTRACT_ADDRESS
        self.private_key = config.BLOCKCHAIN_PRIVATE_KEY

        # Simple hash storage contract ABI
        self.contract_abi = [
            {
                "inputs": [{"internalType": "bytes32", "name": "hash", "type": "bytes32"}],
                "name": "storeHash",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "bytes32", "name": "hash", "type": "bytes32"}],
                "name": "getHash",
                "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
                "stateMutability": "view",
                "type": "function"
            }
        ]

        self.contract = None
        if self.contract_address and self.w3.is_connected():
            self.contract = self.w3.eth.contract(
                address=self.w3.to_checksum_address(self.contract_address),
                abi=self.contract_abi
            )

    def calculate_report_hash(self, report_data: Dict[str, Any]) -> str:
        """Calculate SHA-256 hash of security report"""
        # Create a canonical JSON representation for consistent hashing
        canonical_data = {
            "api_url": report_data.get("api_url"),
            "analysis_timestamp": report_data.get("analysis_timestamp"),
            "total_risk_score": report_data.get("total_risk_score"),
            "risk_level": report_data.get("risk_level"),
            "vulnerabilities_count": len(report_data.get("vulnerabilities", [])),
            "endpoints_analyzed": report_data.get("endpoints_analyzed")
        }

        # Sort keys for consistent hashing
        canonical_json = json.dumps(canonical_data, sort_keys=True, separators=(',', ':'))
        return hashlib.sha256(canonical_json.encode()).hexdigest()

    def store_hash_on_blockchain(self, hash_value: str) -> Optional[str]:
        """Store hash on blockchain and return transaction hash"""
        if not self.contract or not self.private_key:
            print("Blockchain not configured - skipping hash storage")
            return None

        try:
            # Get account from private key
            account = self.w3.eth.account.from_key(self.private_key)
            nonce = self.w3.eth.get_transaction_count(account.address)

            # Build transaction
            tx = self.contract.functions.storeHash(
                self.w3.to_bytes(hexstr=hash_value)
            ).build_transaction({
                'chainId': 137,  # Polygon mainnet
                'gas': 200000,
                'gasPrice': self.w3.eth.gas_price,
                'nonce': nonce,
            })

            # Sign and send transaction
            signed_tx = self.w3.eth.account.sign_transaction(tx, self.private_key)
            tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)

            # Wait for transaction receipt
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)

            return self.w3.to_hex(receipt.transactionHash)

        except Exception as e:
            print(f"Blockchain storage failed: {e}")
            return None

    def verify_hash(self, hash_value: str) -> bool:
        """Verify if hash exists on blockchain"""
        if not self.contract:
            return False

        try:
            return self.contract.functions.getHash(
                self.w3.to_bytes(hexstr=hash_value)
            ).call()
        except Exception as e:
            print(f"Hash verification failed: {e}")
            return False

# Global blockchain service instance
blockchain_service = BlockchainService()