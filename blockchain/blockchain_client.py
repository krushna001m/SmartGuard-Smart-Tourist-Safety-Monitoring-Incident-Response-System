from web3 import Web3

# Placeholder client; configure provider via env vars
def connect(provider_uri='http://127.0.0.1:8545'):
    w3 = Web3(Web3.HTTPProvider(provider_uri))
    return w3
