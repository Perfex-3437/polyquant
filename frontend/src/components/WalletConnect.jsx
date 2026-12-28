import { useState } from 'react';
import { Wallet, Link, Smartphone, ArrowRight } from 'lucide-react';

export function WalletConnect({ wallet, onConnect, onDisconnect }) {
  const [chatId, setChatId] = useState('');
  const [linking, setLinking] = useState(false);

  const handleLink = async () => {
    if (!chatId.trim() || !wallet) return;
    setLinking(true);
    try {
      const res = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/telegram/link`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ wallet_address: wallet, chat_id: chatId.trim() }),
      });
      if (!res.ok) throw new Error('Failed to link Telegram');
      alert('Telegram Chat ID linked! You will receive the daily digest.');
    } catch (err) {
      alert(err.message);
    } finally {
      setLinking(false);
    }
  };

  if (wallet) {
    return (
      <div className="glass-card p-4 rounded-2xl">
        <div className="flex items-center gap-3 mb-3">
          <div className="w-8 h-8 rounded-full bg-poly-accent flex items-center justify-center text-white text-xs font-bold">
            {wallet.slice(0, 2)}
          </div>
          <div className="flex-1">
            <p className="text-sm font-semibold text-slate-200 truncate">{wallet}</p>
            <p className="text-xs text-slate-500">Connected wallet</p>
          </div>
          <button onClick={onDisconnect} className="text-slate-500 hover:text-white">
            <Link className="w-4 h-4" />
          </button>
        </div>

        <div className="border-t border-slate-700/40 pt-4">
          <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">Telegram alerts</p>
          <div className="space-y-3">
            <input
              type="text"
              placeholder="Your Telegram Chat ID (e.g. 123456789)"
              className="input-field"
              value={chatId}
              onChange={(e) => setChatId(e.target.value)}
            />
            <button
              onClick={handleLink}
              disabled={linking || !chatId.trim()}
              className={`w-full py-2.5 rounded-xl font-semibold transition-all disabled:opacity-50 ${
                linking || !chatId.trim()
                  ? 'bg-slate-800 text-slate-500 border border-slate-700'
                  : 'btn-primary'
              }`}
            >
              {linking ? 'Linking…' : <><ArrowRight className="w-3 h-3 mr-2" /> Link Chat ID</>}
            </button>
            <p className="text-xs text-slate-500">
              Free tier: receive the daily top-mover digest. Pro tier: real-time threshold alerts.
            </p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <button
      onClick={onConnect}
      className="w-full btn-primary flex items-center justify-center gap-2"
    >
      <Wallet className="w-4 h-4" /> Connect Wallet
    </button>
  );
}
