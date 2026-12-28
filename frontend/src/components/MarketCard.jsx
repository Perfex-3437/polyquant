import { BarChart2, Zap, ArrowUpRight, Shield, Clock } from 'lucide-react';
import { formatDistanceToNow } from 'date-fns';

export function MarketCard({ market, isPro = false, isProCard = false }) {
  const polyProb = market.polymarket_prob ?? 0;
  const kalshiProb = market.kalshi_prob ?? 0;
  const spread = Math.abs(polyProb - kalshiProb);
  const edgeScore = market.edge_score ?? 0;
  const isProLocked = isProCard && !isPro;

  return (
    <div className={`glass-card rounded-2xl p-5 relative overflow-hidden group ${
      isProLocked ? 'border-slate-700/40' : 'border-slate-700/60'
    }`}>
      {/* Lock overlay for Pro cards */}
      {isProLocked && (
        <div className="absolute inset-0 bg-black/60 flex items-center justify-center z-10">
          <div className="text-center">
            <Shield className="w-10 h-10 text-poly-accent/50 mx-auto mb-3" />
            <h3 className="text-sm font-bold text-slate-300 mb-1">Pro Alpha</h3>
            <p className="text-xs text-slate-500 mb-4">Upgrade to Pro (15 USDC/mo) to view full odds & edge score.</p>
            <button className="text-xs text-poly-accent underline underline-offset-2 hover:text-poly-accent/80">
              Upgrade now →
            </button>
          </div>
        </div>
      )}

      {!isProLocked && (
        <>
          <div className="flex justify-between items-start mb-3 z-10">
            <h3 className="font-bold text-slate-100 text-sm leading-tight group-hover:text-white transition">
              {market.question || market.title || 'Untitled Market'}
            </h3>
            {edgeScore >= 8.2 && (
              <span className="badge bg-poly-green/10 border-poly-green/30 text-poly-green">
                <Zap className="w-3 h-3 mr-1" /> Edge {edgeScore.toFixed(1)}
              </span>
            )}
          </div>

          <div className="space-y-4 mb-4 z-10">
            <div className="grid grid-cols-2 gap-4">
              <OddsPanel label="Polymarket" value={polyProb} color="text-poly-accent" />
              <OddsPanel label="Kalshi" value={kalshiProb} color="text-poly-accent2" />
            </div>

            <div className="bg-slate-900/50 border border-slate-700/50 rounded-xl p-3">
              <div className="flex justify-between text-xs mb-1">
                <span className="text-slate-400">Arbitrage spread</span>
                <span className={`font-mono font-semibold ${spread > 0.06 ? 'text-poly-green' : 'text-slate-300'}`}>
                  {(spread * 100).toFixed(1)}%
                </span>
              </div>
              <div className="flex justify-between text-xs">
                <span className="text-slate-400">Volume / Liquidity</span>
                <span className="font-mono text-slate-300">
                  ${(market.volume_24h ?? 0).toLocaleString()} / ${(market.liquidity ?? 0).toLocaleString()}
                </span>
              </div>
            </div>

            {market.updated_at && (
              <div className="flex items-center gap-2 text-xs text-slate-500">
                <Clock className="w-3 h-3" />
                <span>Updated {formatDistanceToNow(new Date(market.updated_at), { addSuffix: true })}</span>
              </div>
            )}
          </div>

          <div className="z-10">
            <button className="w-full btn-ghost text-xs flex items-center justify-center gap-2">
              <ArrowUpRight className="w-3 h-3" /> View on Polymarket
            </button>
          </div>
        </>
      )}
    </div>
  );
}

function OddsPanel({ label, value, color }) {
  const pct = Math.round(value * 100);
  return (
    <div className="space-y-1">
      <span className="text-xs text-slate-500 uppercase tracking-wider">{label}</span>
      <div className="flex items-end gap-1">
        <span className={`font-mono font-bold text-lg ${color}`}>{pct}%</span>
      </div>
      <div className="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden">
        <div className={`h-full ${color === 'text-poly-accent' ? 'bg-poly-accent' : 'bg-poly-accent2'}` style={{ width: `${Math.max(pct, 5)}%` }} />
      </div>
    </div>
  );
}
