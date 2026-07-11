import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';

interface SociologyOverlayProps {
  district: string;
}

import api from '../services/api';

export const SociologyOverlay: React.FC<SociologyOverlayProps> = ({ district }) => {
  const [correlations, setCorrelations] = useState<any[]>([]);
  const [overlays, setOverlays] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setLoading(true);
    Promise.all([
      api.get('/sociology/correlation', { params: { district } }),
      api.get('/sociology/theory', { params: { district } })
    ])
      .then(([corrRes, theoryRes]) => {
        setCorrelations(corrRes.data?.result?.correlations || []);
        setOverlays(theoryRes.data?.result?.overlays || []);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [district]);

  return (
    <div className="space-y-6">
      {/* Theories Explainer Banner */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="glass-card p-5 border-l-4 border-indigo-500 bg-indigo-950/5">
          <div className="flex items-center gap-2 mb-2">
            <span className="text-xl">🏃</span>
            <h4 className="font-bold text-sm text-indigo-300">Routine Activity Theory (RAT)</h4>
          </div>
          <p className="text-xs text-gray-400 leading-relaxed">
            RAT posits that crime occurs when three elements converge in space and time: a <strong>motivated offender</strong>, a <strong>suitable target</strong>, and the <strong>absence of a capable guardian</strong>. Rather than focusing on offender psychology, RAT evaluates localized vulnerabilities.
          </p>
        </div>
        <div className="glass-card p-5 border-l-4 border-emerald-500 bg-emerald-950/5">
          <div className="flex items-center gap-2 mb-2">
            <span className="text-xl">🗺️</span>
            <h4 className="font-bold text-sm text-emerald-300">Crime Pattern Theory (CPT)</h4>
          </div>
          <p className="text-xs text-gray-400 leading-relaxed">
            CPT describes how offenders discover targets during their daily routines. Crime is concentrated around key <strong>nodes</strong> (home, workplace, shopping areas), along transit <strong>paths</strong>, and at the boundaries or <strong>edges</strong> of distinct neighborhoods.
          </p>
        </div>
      </div>

      {loading ? (
        <div className="text-xs text-gray-500 py-12 text-center animate-pulse">
          Computing socio-economic Pearson correlations and theory maps...
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
          {/* Left: Correlation Matrix */}
          <div className="lg:col-span-2 space-y-4">
            <div className="glass-card p-4">
              <h3 className="text-xs font-extrabold uppercase tracking-wider text-gray-300 mb-3 border-b border-surface-850 pb-2">
                Socio-Economic Pearson Correlation (r)
              </h3>
              <div className="space-y-4">
                {correlations.map((c) => {
                  const val = c.correlation;
                  const absVal = Math.min(100, Math.round(Math.abs(val) * 100));
                  const isPositive = val >= 0;
                  
                  return (
                    <div key={c.factor} className="space-y-1.5">
                      <div className="flex justify-between text-xs">
                        <span className="font-semibold text-gray-200">{c.factor}</span>
                        <div className="flex items-center gap-2">
                          <span className={`px-1.5 py-0.5 rounded text-[9px] font-extrabold ${
                            isPositive ? 'bg-rose-500/10 text-rose-400' : 'bg-emerald-500/10 text-emerald-400'
                          }`}>
                            {val > 0 ? '+' : ''}{val.toFixed(2)}
                          </span>
                          <span className="text-[10px] text-gray-500 font-mono">p {c.p_value}</span>
                        </div>
                      </div>
                      <div className="h-1.5 bg-surface-900 rounded-full overflow-hidden flex">
                        {/* Bi-directional bar chart */}
                        <div className="w-1/2 flex justify-end">
                          {!isPositive && (
                            <div 
                              className="h-full bg-emerald-500 rounded-l" 
                              style={{ width: `${absVal}%` }}
                            />
                          )}
                        </div>
                        <div className="w-1/2">
                          {isPositive && (
                            <div 
                              className="h-full bg-rose-500 rounded-r" 
                              style={{ width: `${absVal}%` }}
                            />
                          )}
                        </div>
                      </div>
                      <p className="text-[10px] text-gray-500 italic leading-snug">{c.explanation}</p>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>

          {/* Right: Localized theoretical overlay */}
          <div className="lg:col-span-3 space-y-4">
            <div className="glass-card p-4">
              <h3 className="text-xs font-extrabold uppercase tracking-wider text-gray-300 mb-3 border-b border-surface-850 pb-2">
                Localized Criminological Diagnoses
              </h3>
              <div className="space-y-4">
                {overlays.map((o, idx) => (
                  <motion.div
                    initial={{ opacity: 0, y: 15 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: idx * 0.1 }}
                    key={o.ps}
                    className="p-4 bg-surface-900/40 border border-surface-850 rounded-lg space-y-2.5"
                  >
                    <div className="flex justify-between items-start">
                      <div>
                        <h4 className="text-xs font-bold text-gray-200">{o.ps}</h4>
                        <span className="text-[10px] text-gray-400 font-mono">{o.theory} · {o.core_concept}</span>
                      </div>
                      <span className="px-2 py-0.5 rounded text-[9px] bg-sutra-700/20 text-sutra-300 font-extrabold uppercase border border-sutra-600/30">
                        DIAGNOSIS
                      </span>
                    </div>
                    <p className="text-xs text-gray-400 leading-relaxed">{o.analysis}</p>
                    <div className="pt-2 border-t border-surface-850/60 flex items-start gap-2">
                      <span className="text-xs">💡</span>
                      <div>
                        <strong className="text-[10px] text-emerald-400 block uppercase tracking-wider font-extrabold">Socio-Environmental Remedy</strong>
                        <span className="text-xs text-gray-300">{o.sociological_remedy}</span>
                      </div>
                    </div>
                  </motion.div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default SociologyOverlay;
