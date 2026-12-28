import { useState } from 'react';
import { ArrowRight, Crown, ShieldCheck, Bell, Zap, BarChart3, Link, X } from 'lucide-react';
import { PricingModal } from './PricingModal';

export function PricingBanner({ onUpgrade }) {
  const [modalOpen, setModalOpen] = useState(false);

  return (
    <>
      <section className="relative overflow-hidden">
        {/* Decorative gradient glow */}
        <div className="absolute -inset-1 bg-gradient-to-r from-poly-accent/10 via-poly-accent2/10 to-poly-accent/10 blur-3xl -z-10 rounded-2xl" />

        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="glass-card relative">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-6">
              <div>
                <h2 className="text-2xl font-bold text-white tracking-tight">
                  PolyQuant Pro <span className="text-poly-accent">— Prediction Edge, Delivered.</span>
                </h2>
                <p className="mt-1 text-slate-400 text-sm">
                  Real-time Polymarket × Kalshi arbitrage detection, AI edge scoring, and instant Telegram alerts.
                </p>
              </div>
              <div className="flex items-center gap-3">
                <span className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-poly-accent/10 border border-poly-accent/20 text-poly-accent text-xs font-semibold">
                  <span className="w-2 h-2 rounded-full bg-poly-accent animate-pulse" /> Free tier forever
                </span>
                <button
                  onClick={() => { setModalOpen(true); }}
                  className="btn-primary hidden sm:flex"
                >
                  <Crown className="w-4 h-4" /> Upgrade to Pro — 15 USDC/mo
                </button>
              </div>
            </div>

            {/* Side-by-side comparison table */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="glass-card border-slate-700/60 p-6">
                <div className="flex items-center gap-3 mb-5">
                  <div className="w-8 h-8 rounded-xl bg-slate-800 flex items-center justify-center">
                    <span className="text-slate-400 text-xs font-mono">$0</span>
                  </div>
                  <h3 className="text-lg font-bold text-slate-200">Free Tier</h3>
                </div>
                <div className="space-y-3">
                  <FeatureRow
                    icon={<ShieldCheck className="w-5 h-5 text-slate-400" />}
                    text="Standard market feed (Polymarket & Kalshi)"
                    available
                  />
                  <FeatureRow
                    icon={<BarChart3 className="w-5 h-5 text-slate-400" />}
                    text="5-minute market scans & snapshots"
                    available
                  />
                  <FeatureRow
                    icon={<Bell className="w-5 h-5 text-slate-400" />}
                    text="Daily digest (1 top mover per 24h via Telegram)"
                    available
                  />
                  <FeatureRow
                    icon={<Link className="w-5 h-5 text-slate-400" />}
                    text="Wallet-linked Telegram alerts"
                    available
                  />
                  <FeatureRow
                    icon={<Zap className="w-5 h-5 text-slate-500" />}
                    text="Pro Alpha & Arbitrage cards (redacted)"
                    available={false}
                  />
                  <FeatureRow
                    icon={<X className="w-5 h-5 text-slate-500" />}
                    text="X-ready chart cards (edge >= 8.2)"
                    available={false}
                  />
                  <FeatureRow
                    icon={<Bell className="w-5 h-5 text-slate-500" />}
                    text="Real-time threshold alerts (2h cooldown)"
                    available={false}
                  />
                </div>
              </div>

              <div className="glass-card border-poly-accent/30 p-6 relative overflow-hidden">
                {/* Pro badge */}
                <div className="absolute top-4 right-4 flex items-center gap-2 px-3 py-1 rounded-full bg-poly-accent/20 border border-poly-accent/40 text-poly-accent text-xs font-bold uppercase tracking-wider">
                  <Crown className="w-3 h-3" /> Pro
                </div>

                <div className="flex items-baseline gap-2 mb-5">
                  <span className="text-3xl font-bold text-white">15</span>
                  <span className="text-slate-400 text-sm">USDC / mo</span>
                  <span className="ml-auto text-xs text-slate-500">cancel anytime</span>
                </div>

                <div className="space-y-3">
                  <FeatureRow
                    icon={<ShieldCheck className="w-5 h-5 text-poly-accent" />}
                    text="Everything in Free, plus:"
                    available
                  />
                  <FeatureRow
                    icon={<BarChart3 className="w-5 h-5 text-poly-accent" />}
                    text="Top 3 Pro Alpha cards (unredacted)"
                    available
                  />
                  <FeatureRow
                    icon={<Zap className="w-5 h-5 text-poly-accent" />}
                    text="Cross-platform arbitrage spreads (>6%)"
                    available
                  />
                  <FeatureRow
                    icon={<Bell className="w-5 h-5 text-poly-accent" />}
                    text="Real-time Telegram alerts (custom thresholds)"
                    available
                  />
                  <FeatureRow
                    icon={<X className="w-5 h-5 text-poly-accent" />}
                    text="X-ready chart cards delivered to owner"
                    available
                  />
                  <FeatureRow
                    icon={<ShieldCheck className="w-5 h-5 text-poly-accent" />}
                    text="Trustless USDC payment on Polygon"
                    available
                  />
                </div>

                <button
                  onClick={() => { setModalOpen(true); }}
                  className="w-full btn-primary mt-6"
                >
                  <ArrowRight className="w-4 h-4" /> Get Pro — 15 USDC/mo
                </button>
                <p className="text-center text-xs text-slate-500 mt-3">
                  Pay 15 USDC (6 decimals) to owner wallet on Polygon. Verify instantly via /api/verify-payment.
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <PricingModal open={modalOpen} onClose={() => setModalOpen(false)} onUpgrade={onUpgrade} />
    </>
  );
}

function FeatureRow({ icon, text, available = true }) {
  return (
    <div className="flex items-center gap-3">
      <div className={`w-5 h-5 rounded-lg flex items-center justify-center shrink-0 ${
        available ? 'bg-poly-green/20 text-poly-green border border-poly-green/30' : 'bg-slate-800 text-slate-500 border border-slate-700'
      }`}>
        {icon}
      </div>
      <span className={`text-sm ${available ? 'text-slate-300' : 'text-slate-500'} ${available ? '' : 'line-through'}`}>
        {text}
      </span>
    </div>
  );
}
