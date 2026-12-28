import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const setWalletHeader = (walletAddress) => {
  if (walletAddress) {
    api.defaults.headers.common['X-Wallet-Address'] = walletAddress;
  } else {
    delete api.defaults.headers.common['X-Wallet-Address'];
  }
};

export const fetchMarkets = () => api.get('/api/markets');
export const fetchStatus = (walletAddress) => api.get(`/api/status/${walletAddress}`);
export const verifyPayment = (payload) => api.post('/api/verify-payment', payload);
export const whitelist = (payload, adminSecret) =>
  api.post('/api/admin/whitelist', payload, { headers: { 'X-Admin-Secret': adminSecret } });
export const linkTelegram = (walletAddress, chatId) =>
  api.post('/api/telegram/link', { wallet_address: walletAddress, chat_id: chatId });
export const saveAlertSettings = (walletAddress, settings) =>
  api.post(`/api/alerts/${walletAddress}`, settings);
