import { useState } from 'react';
import { X, Copy, CheckCircle2, AlertCircle, Loader2, ArrowRight, Wallet, Smartphone } from 'lucide-react';

export function PricingModal({ open, onClose, onUpgrade }) {
  const [step, setStep] = useState('intro'); // intro | pay | verify | success
  const [txHash, setTxHash] = useState('');
  const [verifying, setVerifying] = useState(false);
  const [verifyError, setVerifyError] = useState(null);

  const ownerWallet = '0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359';

  const handleVerify = async () => {
    if (!txHash.trim()) {
      setVerifyError('Please paste your transaction hash.');
      return;
    }
    setVerifying(true);
    setVerifyError(null);
    try {
      const res = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/verify-payment`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ tx_hash: txHash.trim() }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Verification failed');
      setStep('success');
    } catch (err) {
      setVerifyError(err.message || 'Verification failed');
    } finally {
      setVerifying(false);
    }
  };

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      <div className="fixed inset-0 bg-black/60 backdrop-blur-sm" onClick={onClose} />
      <div className="relative w-full max-w-lg mx-auto p-6 glass-card scale-95 animate-[scale-95_0.2s_ease-out_forward]">
        <div className="flex justify-between items-start mb-6">
          <h2 className="text-xl font-bold text-white">Upgrade to PolyQuant Pro</h2>
          <button onClick={onClose} className="text-slate-400 hover:text-white transition">
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Step 1: Intro */}
        {step === 'intro' && (
          <div className="space-y-5">
            <div className="flex items-center gap-3 mb-1">
              <span className="w-2 h-2 rounded-full bg-poly-green animate-pulse" />
              <span className="text-poly-green text-sm font-semibold">30 days of Pro access</span>
            </div>
            <div className="space-y-3">
              <div className="flex items-start gap-3">
                <CheckCircle2 className="w-5 h-5 text-poly-accent mt-0.5 shrink-0" />
                <p className="text-sm text-slate-300">Unlock top 3 Pro Alpha &amp; arbitrage cards</p>
              </div>
              <div className="flex items-start gap-3">
                <CheckCircle2 className="w-5 h-5 text-poly-accent mt-0.5 shrink-0" />
                <p className="text-sm text-slate-300">Real-time Telegram threshold alerts</p>
              </div>
              <div className="flex items-start gap-3">
                <CheckCircle2 className="w-5 h-5 text-poly-accent mt-0.5 shrink-0" />
                <p className="text-sm text-slate-300">X-ready chart cards (edge score ≥ 8.2)</p>
              </div>
            </div>
            <div className="bg-slate-900/50 border border-slate-700/50 rounded-xl p-4">
              <p className="text-xs text-slate-400 mb-2">Payment details</p>
              <div className="flex items-center gap-2 text-xs font-mono text-slate-300">
                <Wallet className="w-3 h-3 text-slate-500" />
                <span className="truncate">0x3c49…3359</span>
              </div>
              <p className="text-xs text-slate-500 mt-1">Send exactly <span className="text-white font-mono">15 USDC</span> (6 decimals) on <strong>Polygon</strong>.</p>
            </div>
            <div className="flex gap-3 pt-4">
              <button
                onClick={() => setStep('pay')}
                className="flex-1 btn-primary"
              >
                <ArrowRight className="w-4 h-4" /> I've sent the payment
              </button>
              <button
                onClick={onClose}
                className="flex-1 btn-ghost"
              >
                Not now
              </button>
            </div>
          </div>
        )}

        {/* Step 2: Paste tx hash */}
        {step === 'pay' && (
          <div className="space-y-4">
            <div>
              <p className="text-sm font-semibold text-slate-200 mb-2">Transaction hash</p>
              <input
                type="text"
                className="input-field mb-3"
                placeholder="0x..."
                value={txHash}
                onChange={(e) => setTxHash(e.target.value)}
              />
              <button
                onClick={() => {
                  navigator.clipboard.writeText(ownerWallet);
                  // no-op feedback handled by UI
                }}
                className="w-full btn-ghost text-xs"
              >
                <Copy className="w-3 h-3 mr-2" /> Copy owner wallet address
              </button>
            </div>
            <p className="text-xs text-slate-500">
              Once confirmed on Polygon, paste the tx hash below. We verify it trustlessly via the public RPC — no signup required.
            </p>
            <button
              onClick={handleVerify}
              disabled={verifying || !txHash.trim()}
              className={`w-full py-3 rounded-xl font-semibold transition-all disabled:opacity-50 ${
                verifying || !txHash.trim()
                  ? 'bg-slate-800 text-slate-500 border border-slate-700'
                  : 'btn-primary'
              }`}
            >
              {verifying ? (
                <div className="flex items-center justify-center gap-2">
                  <Loader2 className="w-4 h-4" /> Verifying on Polygon…
                </div>
              ) : (
                <ArrowRight className="w-4 h-4" /> Verify &amp; Activate Pro
              )}
            </button>
            {verifyError && (
              <div className="flex items-start gap-2 text-xs text-red-400 bg-red-500/10 border border-red-500/20 rounded-lg p-3">
                <AlertCircle className="w-4 h-4 mt-0.5" />
                <span>{verifyError}</span>
              </div>
            )}
            <button onClick={() => setStep('intro')} className="text-xs text-slate-400 underline underline-offset-4 hover:text-white mt-3">
              Back
            </button>
          </div>
        )}

        {/* Step 3: Success */}
        {step === 'success' && (
          <div className="text-center space-y-5">
            <div className="w-16 h-16 rounded-full bg-poly-green/20 flex items-center justify-center mx-auto mb-4">
              <CheckCircle2 className="w-8 h-8 text-poly-green" />
            </div>
            <h3 className="text-xl font-bold text-white">Pro activated! 🎉</h3>
            <p className="text-slate-400 text-sm">Your wallet now has 30 days of PolyQuant Pro access.</p>
            <div className="space-y-3 text-left">
              <div className="flex items-start gap-3">
                <Smartphone className="w-5 h-5 text-poly-accent mt-0.5 shrink-0" />
                <p className="text-sm text-slate-300">Link your Telegram Chat ID to receive real-time alerts.</p>
              </div>
              <div className="flex items-start gap-3">
                <X className="w-5 h-5 text-poly-accent mt-0.5 shrink-0" />
                <p className="text-sm text-slate-300">Owner chart cards are posted to X automatically.</p>
              </div>
            </div>
            <button onClick={onClose} className="w-full btn-primary">
              Go to Markets
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
