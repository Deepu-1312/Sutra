import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import api from '../services/api';

const FEATURED_CASES = [
  { fir_no: 'RING-000/2026-KOR', label: '🕸️ Organized Ring Incident (Koramangala)', type: 'ring' },
  { fir_no: 'WAVE-001/2026-KOR', label: '🏠 Near-Repeat Burglary (Koramangala)', type: 'near_repeat' },
  { fir_no: 'EH1-W0I00/2026-JAY', label: '🔥 Emerging Hotspot Chain Snatch (Jayanagar)', type: 'emerging' },
  { fir_no: 'ANOM-001/2026-KLB', label: '⚠️ Anomalous High-Value Robbery (Kalaburagi)', type: 'anomaly' },
];

export const InvestigatorHub: React.FC = () => {
  const [selectedFir, setSelectedFir] = useState<string>('RING-000/2026-KOR');
  const [timeline, setTimeline] = useState<any[]>([]);
  const [similarCases, setSimilarCases] = useState<any[]>([]);
  const [leads, setLeads] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');

  const loadCaseData = (fir: string) => {
    setLoading(true);
    setSelectedFir(fir);
    Promise.all([
      api.get('/decision_support/timeline', { params: { fir_no: fir } }),
      api.get('/decision_support/similar', { params: { fir_no: fir } }),
      api.get('/decision_support/leads', { params: { fir_no: fir } })
    ])
      .then(([timeRes, simRes, leadsRes]) => {
        setTimeline(timeRes.data?.result?.timeline || []);
        setSimilarCases(simRes.data?.result?.similar_cases || []);
        setLeads(leadsRes.data?.result?.leads || []);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadCaseData(selectedFir);
  }, []);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      loadCaseData(searchQuery.trim());
    }
  };

  return (
    <div className="space-y-6">
      {/* Search and Quick Selection */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
        {/* Left: Quick Select list */}
        <div className="glass-card p-4 lg:col-span-1 space-y-3">
          <h3 className="text-xs font-extrabold uppercase tracking-wider text-gray-300 border-b border-surface-850 pb-2">
            Planted Cases of Interest
          </h3>
          <div className="space-y-1.5">
            {FEATURED_CASES.map((c) => (
              <button
                key={c.fir_no}
                onClick={() => loadCaseData(c.fir_no)}
                className={`w-full text-left p-2.5 rounded-lg text-xs transition border flex flex-col gap-1 ${
                  selectedFir === c.fir_no
                    ? 'bg-sutra-700/35 border-sutra-600/40 text-sutra-200'
                    : 'bg-surface-900/60 hover:bg-surface-800 border-surface-850 text-gray-400 hover:text-gray-200'
                }`}
              >
                <span className="font-semibold">{c.label}</span>
                <span className="font-mono text-[10px] text-gray-500">{c.fir_no}</span>
              </button>
            ))}
          </div>
        </div>

        {/* Right: Search / Main Input */}
        <div className="glass-card p-5 lg:col-span-3 flex flex-col justify-between">
          <div className="space-y-2">
            <h2 className="text-sm font-bold text-gray-200">Investigator Decision Support Portal</h2>
            <p className="text-xs text-gray-400 leading-relaxed">
              Retrieve investigative timelines, detect similar modus operandi (MO) patterns from past registers, 
              and generate actionable investigative leads using spatiotemporal and social network linkages.
            </p>
          </div>

          <form onSubmit={handleSearch} className="flex gap-2 mt-4">
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search Case by FIR Number (e.g. 01024/2026-DEV)..."
              className="flex-1 px-3 py-2 bg-surface-900 border border-gray-800 rounded-lg text-xs text-gray-300 focus:outline-none focus:border-sutra-600"
            />
            <button
              type="submit"
              className="px-4 py-2 bg-sutra-600 hover:bg-sutra-500 text-white font-semibold rounded-lg text-xs transition"
            >
              Search
            </button>
          </form>
        </div>
      </div>

      {loading ? (
        <div className="text-xs text-gray-500 py-12 text-center animate-pulse">
          Retrieving timeline, scanning database for similar MOs, and running link analysis...
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Timeline View */}
          <div className="glass-card p-4 space-y-4">
            <h3 className="text-xs font-extrabold uppercase tracking-wider text-gray-300 border-b border-surface-850 pb-2">
              📅 Chronological Case Timeline
            </h3>
            
            <div className="relative pl-4 border-l border-surface-800 space-y-6">
              {timeline.map((item, idx) => (
                <div key={idx} className="relative space-y-1">
                  {/* Bullet */}
                  <span className="absolute -left-[22px] top-0 flex items-center justify-center w-3 h-3 rounded-full bg-surface-900 border border-surface-700 text-[10px]">
                    {item.icon}
                  </span>
                  
                  <div className="flex justify-between items-center">
                    <span className="text-[10px] text-sutra-400 font-bold font-mono">
                      {new Date(item.date).toLocaleString()}
                    </span>
                    <span className={`px-1.5 py-0.5 rounded text-[8px] uppercase font-black ${
                      item.type === 'occurrence' ? 'bg-red-500/10 text-red-400' :
                      item.type === 'registration' ? 'bg-blue-500/10 text-blue-400' :
                      item.type === 'suspect' ? 'bg-amber-500/10 text-amber-400' : 'bg-teal-500/10 text-teal-400'
                    }`}>
                      {item.type}
                    </span>
                  </div>
                  <h4 className="text-xs font-bold text-gray-200">{item.event}</h4>
                  <p className="text-[11px] text-gray-450 leading-relaxed">{item.detail}</p>
                </div>
              ))}
              {timeline.length === 0 && (
                <div className="text-xs text-gray-500 py-4">No events found for this case.</div>
              )}
            </div>
          </div>

          {/* Similar Cases View */}
          <div className="glass-card p-4 space-y-4">
            <h3 className="text-xs font-extrabold uppercase tracking-wider text-gray-300 border-b border-surface-850 pb-2">
              🔗 Similar Past Cases (MO Matches)
            </h3>
            
            <div className="space-y-3">
              {similarCases.map((c) => (
                <div key={c.fir_no} className="p-3 bg-surface-900/60 border border-surface-850 rounded-lg space-y-2">
                  <div className="flex justify-between items-start">
                    <div>
                      <h4 className="text-xs font-bold text-gray-200 font-mono">{c.fir_no}</h4>
                      <span className="text-[10px] text-gray-500">{c.ps_jurisdiction} · {new Date(c.datetime).toLocaleDateString()}</span>
                    </div>
                    <span className={`px-2 py-0.5 rounded-lg text-xs font-black ${
                      c.similarity_score >= 80 ? 'bg-red-500/20 text-red-300' : 'bg-amber-500/20 text-amber-300'
                    }`}>
                      {c.similarity_score}% Match
                    </span>
                  </div>
                  
                  <div className="flex flex-wrap gap-1">
                    {c.mo_tags.map((tag: string) => (
                      <span key={tag} className="px-1.5 py-0.5 bg-surface-800 text-gray-400 rounded text-[9px] font-mono">
                        {tag}
                      </span>
                    ))}
                  </div>
                  
                  <p className="text-[10px] text-gray-450 border-t border-surface-850/60 pt-1.5 leading-relaxed">
                    <strong>Match reasons:</strong> {c.reasons.join(', ')}
                  </p>
                </div>
              ))}
              {similarCases.length === 0 && (
                <div className="text-xs text-gray-500 py-4 text-center">No similar MO cases detected.</div>
              )}
            </div>
          </div>

          {/* Actionable Leads View */}
          <div className="glass-card p-4 space-y-4">
            <h3 className="text-xs font-extrabold uppercase tracking-wider text-gray-300 border-b border-surface-850 pb-2">
              💡 Suggested Investigative Leads
            </h3>
            
            <div className="space-y-3">
              {leads.map((l, idx) => (
                <div key={idx} className="p-3 bg-surface-900/60 border border-surface-850 rounded-lg space-y-1.5">
                  <div className="flex justify-between items-center">
                    <span className="text-[10px] text-gray-400 font-bold uppercase tracking-wider">{l.lead_type}</span>
                    <span className={`px-1.5 py-0.5 rounded text-[8px] font-black uppercase ${
                      l.confidence === 'High' ? 'bg-rose-500/10 text-rose-400' :
                      l.confidence === 'Medium' ? 'bg-amber-500/10 text-amber-400' : 'bg-surface-800 text-gray-500'
                    }`}>
                      {l.confidence} Conf.
                    </span>
                  </div>
                  <h4 className="text-xs font-bold text-gray-200">{l.title}</h4>
                  <p className="text-[11px] text-gray-450 leading-relaxed">{l.detail}</p>
                </div>
              ))}
              {leads.length === 0 && (
                <div className="text-xs text-gray-500 py-4 text-center">No leads could be automatically generated.</div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default InvestigatorHub;
