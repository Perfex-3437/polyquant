import { useState } from 'react';
import { BarChart3, Filter, Clock, X, ArrowRight } from 'lucide-react';
import { MarketCard } from './MarketCard';

export function MarketsFeed({ markets, isPro = false }) {
  const [view, setView] = useState('all'); // all | pro | alpha

  const proCards = markets.filter((m) => m.is_pro_card || m.edge_score >= 8).slice(0, 3);
  const standardCards = markets.filter((m) => !m.is_pro_card && (m.edge_score ?? 0) < 8);

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-2">
          <BarChart3 className="w-5 h-5 text-poly-accent" />
          <h2 className="text-lg font-bold text-slate-100">Live Markets</h2>
        </div>
        <div className="flex gap-2">
          <SegmentedControl
            value={view}
            onChange={setView}
            options={[
              { key: 'all', label: 'All' },
              { key: 'pro', label: 'Pro Alpha' },
              { key: 'alpha', label: 'Arbitrage' },
            ]}
          />
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {view === 'all' || view === 'pro'
          ? proCards.map((m, i) => (
              <MarketCard key={i} market={m} isPro={isPro} isProCard={true} />
            ))
          : standardCards.map((m, i) => (
              <MarketCard key={i} market={m} isPro={isPro} isProCard={false} />
            ))}
      </div>

      {view === 'pro' && !isPro && (
        <div className="glass-card rounded-xl p-6 text-center border-dashed border-slate-700/50">
          <X className="w-8 h-8 text-slate-500 mx-auto mb-3" />
          <h3 className="text-sm font-bold text-slate-300 mb-2">Pro Alpha cards locked</h3>
          <p className="text-xs text-slate-500 mb-4">Upgrade to Pro (15 USDC/mo) to see the top 3 alpha & arbitrage opportunities.</p>
          <button className="text-xs text-poly-accent underline underline-offset-2 hover:text-poly-accent/80 flex items-center justify-center gap-1">
            Upgrade now <ArrowRight className="w-3 h-3" />
          </button>
        </div>
      )}
    </div>
  );
}

function SegmentedControl({ value, onChange, options }) {
  return (
    <div className="inline-flex rounded-xl bg-slate-900/60 border border-slate-700/60 p-1">
      {options.map((opt) => (
        <button
          key={opt.key}
          onClick={() => onChange(opt.key)}
          className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
            value === opt.key
              ? 'bg-white text-poly-dark shadow-sm'
              : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          {opt.label}
        </button>
      ))}
    </div>
  );
}
