import { useState, useCallback, useEffect } from 'react';
import { setWalletHeader } from '../lib/api';

export function useWallet() {
  const [wallet, setWallet] = useState(null);
  const [isConnecting, setIsConnecting] = useState(false);
  const [error, setError] = useState(null);

  const connect = useCallback(async () => {
    if (typeof window.ethereum === 'undefined') {
      setError('Please install a Web3 wallet (MetaMask, Rabby, etc.)');
      return null;
    }
    setIsConnecting(true);
    setError(null);
    try {
      const accounts = await window.ethereum.request({ method: 'eth_requestAccounts' });
      const address = accounts[0];
      setWallet(address);
      setWalletHeader(address);
      localStorage.setItem('pq_wallet', address);
      return address;
    } catch (err) {
      setError(err.message || 'Wallet connection failed');
      return null;
    } finally {
      setIsConnecting(false);
    }
  }, []);

  useEffect(() => {
    const saved = localStorage.getItem('pq_wallet');
    if (saved) {
      setWallet(saved);
      setWalletHeader(saved);
    }
  }, []);

  const disconnect = useCallback(() => {
    setWallet(null);
    setWalletHeader(null);
    localStorage.removeItem('pq_wallet');
  }, []);

  return { wallet, isConnecting, error, connect, disconnect };
}
