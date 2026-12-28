import { useState } from 'react';
import { PricingBanner } from './components/PricingBanner';
import { WalletConnect } from './components/WalletConnect';
import { MarketsFeed } from './components/MarketsFeed';
import { useMarkets } from './hooks/useMarkets';
import { useWallet } from './hooks/useWallet';
import { TelegramLink } from './components/TelegramLink';
import { fetchStatus } from './lib/api';

export default function App() {
  const { wallet, isConnecting, error, connect, disconnect } = useWallet();
  const { markets, loading, error: marketsError } = useMarkets();
  const [status, setStatus] = useState(null);

  const isPro = status?.tier === 'pro';

  return (
    <div className="min-h-screen bg-poly-dark text-slate-100">
      {/* Header */}
      <header className="sticky top-0 z-40 bg-black/80 backdrop-blur-md border-b border-slate-800/60">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4 py-4">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-poly-accent to-poly-accent2 flex items-center justify-center text-white font-bold text-xs shadow-lg shadow-poly-accent/30">
                PQ
              </div>
              <span className="font-bold text-xl tracking-tight">PolyQuant</span>
            </div>

            <nav className="hidden md:flex items-center gap-6 text-xs font-medium text-slate-400">
              <a href="#" className="hover:text-white transition">Markets</a>
              <a href="#" className="hover:text-white transition">Alpha</a>
              <a href="#" className="hover:text-white transition">Arbitrage</a>
              <a href="#" className="hover:text-white transition">Telegram</a>
            </nav>

            <div className="flex items-center gap-3">
              {wallet ? (
                <WalletConnect wallet={wallet} onConnect={connect} onDisconnect={disconnect} />
              ) : (
                <button onClick={connect} disabled={isConnecting} className="btn-primary">
                  {isConnecting ? 'Connecting…' : 'Connect Wallet'}
                </button>
              )}
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Pricing banner / modal */}
        <PricingBanner onUpgrade={() => {}} />

        {/* Status + wallet section (when connected) */}
        {wallet && (
          <div className="mt-8 flex flex-col lg:flex-row lg:items-start justify-between gap-6">
            <div className="lg:w-1/4 flex-shrink-0">
              <WalletConnect wallet={wallet} onConnect={connect} onDisconnect={disconnect} />
            </div>

            <div className="lg:w-3/4">
              <div className="mb-6 flex items-center justify-between">
                <h2 className="text-lg font-bold text-slate-100">Live Markets Feed</h2>
                <span className={`text-xs font-semibold px-2.5 py-1 rounded-full ${
                  isPro ? 'bg-poly-green/20 text-poly-green border border-poly-green/30' : 'bg-slate-800 text-slate-500 border border-slate-700/60'
                }`}>
                  {isPro ? 'Pro Active' : 'Free Tier'}
                </span>
              </div>
              <MarketsFeed markets={markets} isPro={isPro} />
            </div>
          </div>
        )}

        {!wallet && (
          <div className="mt-12 text-center">
            <MarketsFeed markets={markets} isPro={false} />
            <div className="mt-10 glass-card rounded-2xl p-8">
              <h3 className="text-lg font-bold text-slate-100 mb-4">Connect your wallet to unlock the full feed</h3>
              <p className="text-slate-400 text-sm mb-6">
                Link your Polygon wallet to save alert settings, verify Pro payments, and link your Telegram Chat ID for the free daily digest.
              </p>
              <button onClick={connect} className="btn-primary">
                Connect Wallet
              </button>
            </div>
          </div>
        )}

        {error && (
          <div className="mt-6 p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm">
            {error}
          </div>
        )}
      </main>

      <footer className="border-t border-slate-800/60 py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col md:flex-row justify-between items-center gap-4 text-xs text-slate-500">
          <p>PolyQuant — Prediction market intelligence. Not financial advice.</p>
          <p>
            Free tier: $0 forever • Pro: 15 USDC/mo on Polygon
          </p>
        </div>
      </footer>
    </div>
  );
}
