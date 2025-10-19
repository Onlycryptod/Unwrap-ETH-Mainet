import time
import random
from web3 import Web3

INFURA_URL = 'https://ethereum.publicnode.com'
WETH_CONTRACT_ADDRESS = '0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2'
WETH_ABI = [
    {
        "constant": False,
        "inputs": [{"name": "wad", "type": "uint256"}],
        "name": "withdraw",
        "outputs": [],
        "payable": False,
        "stateMutability": "Nonpayable",
        "type": "function",
    },
    {
        "constant": True,
        "inputs": [{"name": "owner", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"name": "balance", "type": "uint256"}],
        "payable": False,
        "stateMutability": "View",
        "type": "function",
    },
]

def unwrap_all_weth(web3, private_key):
    account = web3.eth.account.from_key(private_key)
    address = account.address
    weth = web3.eth.contract(address=WETH_CONTRACT_ADDRESS, abi=WETH_ABI)
    balance = weth.functions.balanceOf(address).call()
    print(f"Баланс WETH для {address}: {web3.from_wei(balance, 'ether')} WETH")

    if balance == 0:
        print(f"Баланс WETH на {address} равен 0, пропуск")
        return False

    nonce = web3.eth.get_transaction_count(address)
    txn = weth.functions.withdraw(balance).build_transaction({
        'from': address,
        'nonce': nonce,
        'gas': 120000,
        'gasPrice': web3.eth.gas_price,
    })

    signed_txn = web3.eth.account.sign_transaction(txn, private_key)
    tx_hash = web3.eth.send_raw_transaction(signed_txn.rawTransaction)
    print(f"Unwrap TX отправлена для {address}: {web3.to_hex(tx_hash)}")
    return True

def main():
    web3 = Web3(Web3.HTTPProvider(INFURA_URL))
    if not web3.is_connected():
        print("Ошибка подключения к Ethereum узлу")
        return

    with open('pks.txt', 'r') as f:
        private_keys = [line.strip() for line in f if line.strip()]

    for idx, pk in enumerate(private_keys):
        success = unwrap_all_weth(web3, pk)
        if success and idx < len(private_keys) - 1:
            delay = random.randint(10, 30)
            print(f"Пауза {delay} секунд перед следующим аккаунтом...")
            time.sleep(delay)

if __name__ == "__main__":
    main()
