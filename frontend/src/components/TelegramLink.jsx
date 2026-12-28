import { useState } from 'react';
import { Smartphone, Send } from 'lucide-react';

export function TelegramLink({ wallet }) {
  const [chatId, setChatId] = useState('');
  const [linking, setLinking] = useState(false);

  const handleLink = async (e) => {
    e.preventDefault();
    if (!chatId.trim() || !wallet) return;
    setLinking(true);
    try {
      const res = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/telegram/link`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ wallet_address: wallet, chat_id: chatId.trim() }),
      });
      if (!res.ok) throw new Error('Failed to link');
      alert('Telegram linked! You will receive the free daily digest.');
    } catch (err) {
      alert(err.message);
    } finally {
      setLinking(false);
    }
  };

  return (
    <form onSubmit={handleLink} className="space-y-3">
      <label className="text-xs font-semibold text-slate-400 uppercase tracking-wider flex items-center gap-2">
        <Smartphone className="w-3 h-3" /> Link Telegram Chat ID
      </label>
      <div className="relative">
        <input
          type="text"
          placeholder="123456789"
          className="input-field pr-10"
          value={chatId}
          onChange={(e) => setChatId(e.target.value)}
        />
        <button
          type="submit"
          disabled={linking || !chatId.trim()}
          className="absolute right-2 top-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg p-1.5 transition disabled:opacity-50"
        >
          <Send className="w-3 h-3" />
        </button>
      </div>
      <p className="text-xs text-slate-500">
        Free tier: daily top-mover digest.{' '}
        <span className="text-poly-accent">Pro tier:</span> real-time threshold alerts.
      </p>
    </form>
  );
}
