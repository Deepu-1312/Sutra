import React, { useEffect, useState, useRef } from 'react';
import { motion } from 'framer-motion';
import { useAuth } from '../context/AuthContext';
import MapView from '../components/MapView';
import NetworkGraph from '../components/NetworkGraph';
import AuditLog from '../components/AuditLog';
import AskSutra from '../components/AskSutra';
import SociologyOverlay from '../components/SociologyOverlay';
import InvestigatorHub from '../components/InvestigatorHub';
import { 
  getStats, getDistricts, ingestFile, getEmergingAlerts, getNetworkGraph, getCommunities,
  getKnoxTest, getForecast, getRtmSurface, getRtmExplain, getPatrolPlan, getValidationMetrics, getOffenders, getScoringConfig
} from '../services/api';

const Dashboard: React.FC = () => {
  const { user, logout } = useAuth();
  const [alerts, setAlerts] = useState<any[]>([]);
  const [mapCenter, setMapCenter] = useState<[number, number] | null>(null);
  const [stats, setStats] = useState<any>(null);
  const [districts, setDistricts] = useState<any[]>([]);
  const [selectedDistrict, setSelectedDistrict] = useState<string>('');
  const [showAudit, setShowAudit] = useState(false);
  const [ingestReport, setIngestReport] = useState<any>(null);
  const [ingesting, setIngesting] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  // Network analysis state
  const [activeTab, setActiveTab] = useState<string>('spatial');
  const [networkElements, setNetworkElements] = useState<any[]>([]);
  const [communities, setCommunities] = useState<any[]>([]);
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [selectedNode, setSelectedNode] = useState<any | null>(null);
  const [loadingNetwork, setLoadingNetwork] = useState<boolean>(false);

  // Predictions / Forecast & Patrol state
  const [patrolPlan, setPatrolPlan] = useState<any[]>([]);
  const [knoxResult, setKnoxResult] = useState<any>(null);
  const [loadingPredictions, setLoadingPredictions] = useState(false);

  // RTM state
  const [globalImportance, setGlobalImportance] = useState<any[]>([]);
  const [selectedRtmHex, setSelectedRtmHex] = useState<string | null>(null);
  const [selectedHexRtmDetail, setSelectedHexRtmDetail] = useState<any | null>(null);
  const [loadingRtm, setLoadingRtm] = useState(false);

  // Validation state
  const [validationMetrics, setValidationMetrics] = useState<any | null>(null);
  const [offendersList, setOffendersList] = useState<any[]>([]);
  const [scoringConfig, setScoringConfig] = useState<any | null>(null);
  const [expandedOffender, setExpandedOffender] = useState<string | null>(null);
  const [loadingValidation, setLoadingValidation] = useState(false);

  useEffect(() => {
    getStats().then((r) => setStats(r.data?.result)).catch(console.error);
    getDistricts().then((r) => setDistricts(r.data)).catch(console.error);
    getEmergingAlerts().then((r) => setAlerts(r.data?.result || [])).catch(console.error);
  }, []);

  useEffect(() => {
    if (activeTab === 'network' && networkElements.length === 0) {
      loadNetwork();
    } else if (activeTab === 'predictions') {
      setLoadingPredictions(true);
      Promise.all([
        getPatrolPlan(selectedDistrict || 'Bengaluru City'),
        getKnoxTest()
      ]).then(([planRes, knoxRes]) => {
        setPatrolPlan(planRes.data?.result || []);
        setKnoxResult(knoxRes.data?.result || null);
      }).catch(console.error).finally(() => setLoadingPredictions(false));
    } else if (activeTab === 'rtm') {
      setLoadingRtm(true);
      getRtmSurface(selectedDistrict || 'Bengaluru City')
        .then((r) => {
          setGlobalImportance(r.data?.result?.global_feature_importance || []);
        })
        .catch(console.error)
        .finally(() => setLoadingRtm(false));
    } else if (activeTab === 'validation') {
      setLoadingValidation(true);
      Promise.all([
        getValidationMetrics(),
        getOffenders(),
        getScoringConfig()
      ]).then(([metricsRes, offendersRes, configRes]) => {
        setValidationMetrics(metricsRes.data?.result || null);
        setOffendersList(offendersRes.data?.result || []);
        setScoringConfig(configRes.data?.result || null);
      }).catch(console.error).finally(() => setLoadingValidation(false));
    }
  }, [activeTab, selectedDistrict]);

  const loadNetwork = (query?: string) => {
    setLoadingNetwork(true);
    getNetworkGraph(query).then((r) => {
      setNetworkElements(r.data?.result?.elements || []);
    }).catch(console.error).finally(() => setLoadingNetwork(false));

    if (communities.length === 0) {
      getCommunities().then((r) => {
        setCommunities(r.data?.result || []);
      }).catch(console.error);
    }
  };

  const handleSearchNetwork = () => {
    loadNetwork(searchQuery);
  };

  const handleResetNetwork = () => {
    setSearchQuery('');
    loadNetwork('');
  };

  const handleSelectCommunity = (comm: any) => {
    if (comm.kingpin_id) {
      setSearchQuery(comm.kingpin_name);
      loadNetwork(comm.kingpin_id);
    }
  };

  const handleIngest = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setIngesting(true);
    try {
      const res = await ingestFile(file);
      setIngestReport(res.data?.result);
      // Refresh stats
      getStats().then((r) => setStats(r.data?.result));
    } catch (err) {
      console.error(err);
    } finally {
      setIngesting(false);
    }
  };

  const statCards = stats ? [
    { label: 'Total FIRs', value: stats.total_incidents?.toLocaleString(), icon: '📋', color: 'from-sutra-600 to-sutra-800' },
    { label: 'Districts', value: stats.by_district?.length, icon: '🗺️', color: 'from-emerald-600 to-emerald-800' },
    { label: 'Accused', value: stats.total_accused?.toLocaleString(), icon: '👤', color: 'from-amber-600 to-amber-800' },
    { label: 'POIs (RTM)', value: stats.total_pois?.toLocaleString(), icon: '📍', color: 'from-rose-600 to-rose-800' },
  ] : [];

  return (
    <div className="min-h-screen bg-surface-950">
      {/* Top Bar */}
      <header className="sticky top-0 z-50 glass-card rounded-none border-x-0 border-t-0 px-6 py-3 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <h1 className="text-xl font-black gradient-text tracking-tight">SUTRA</h1>
          <span className="text-xs text-gray-500 hidden md:block">Crime Intelligence Platform · KSP</span>
        </div>
        <div className="flex items-center gap-4">
          {/* Ingest Button */}
          <button
            id="ingest-btn"
            onClick={() => fileRef.current?.click()}
            className="px-4 py-1.5 bg-sutra-700/40 hover:bg-sutra-600/60 border border-sutra-600/30 rounded-lg text-xs font-medium transition"
          >
            {ingesting ? '⏳ Ingesting...' : '📂 Ingest Excel/CSV'}
          </button>
          <input ref={fileRef} type="file" accept=".xlsx,.xls,.csv" onChange={handleIngest} className="hidden" />

          <button
            id="audit-toggle"
            onClick={() => setShowAudit(!showAudit)}
            className="px-3 py-1.5 bg-surface-800 hover:bg-surface-800/80 border border-gray-800 rounded-lg text-xs transition"
          >
            🔒 Audit
          </button>
          <div className="flex items-center gap-2">
            <span className="badge badge-info">{user?.role}</span>
            <span className="text-sm text-gray-300">{user?.full_name || user?.username}</span>
          </div>
          <button onClick={logout} className="text-xs text-gray-500 hover:text-danger-400 transition">
            Logout
          </button>
        </div>
      </header>

      <main className="p-4 md:p-6 space-y-4">
        {/* Stats Row */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {statCards.map((s, i) => (
            <motion.div
              key={s.label}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              className="glass-card glass-card-hover p-4"
            >
              <div className="flex items-center justify-between mb-2">
                <span className="text-2xl">{s.icon}</span>
                <span className={`text-2xl font-bold bg-gradient-to-r ${s.color} bg-clip-text text-transparent`}>
                  {s.value ?? '—'}
                </span>
              </div>
              <p className="text-xs text-gray-400">{s.label}</p>
            </motion.div>
          ))}
        </div>

        {/* Ingest Report (if any) */}
        {ingestReport && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            className="glass-card p-5 border-l-4 border-sutra-500"
          >
            <h3 className="text-sm font-semibold mb-3 gradient-text">📊 Data Quality Report</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
              <div><span className="text-gray-400">Raw Rows:</span> <strong>{ingestReport.total_raw_rows}</strong></div>
              <div><span className="text-gray-400">Cleaned:</span> <strong className="text-green-400">{ingestReport.rows_cleaned}</strong></div>
              <div><span className="text-gray-400">Geocoded:</span> <strong className="text-blue-400">{ingestReport.rows_geocoded}</strong></div>
              <div><span className="text-gray-400">Deduped:</span> <strong className="text-yellow-400">{ingestReport.rows_deduped}</strong></div>
              <div><span className="text-gray-400">IPC→BNS:</span> <strong>{ingestReport.ipc_normalized}</strong></div>
              <div><span className="text-gray-400">Inserted:</span> <strong className="text-green-400">{ingestReport.rows_inserted}</strong></div>
              <div><span className="text-gray-400">Flagged:</span> <strong className="text-red-400">{ingestReport.rows_flagged}</strong></div>
              <div><span className="text-gray-400">Errors:</span> <strong>{ingestReport.errors?.length || 0}</strong></div>
            </div>
          </motion.div>
        )}

        {/* Tab Selection */}
        <div className="flex flex-wrap gap-2 border-b border-surface-850 pb-2">
          <button
            onClick={() => setActiveTab('spatial')}
            className={`px-4 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 ${
              activeTab === 'spatial'
                ? 'bg-sutra-700/40 text-sutra-200 border border-sutra-600/40'
                : 'text-gray-400 hover:bg-surface-900 border border-transparent'
            }`}
          >
            🗺️ Spatial Intelligence
          </button>
          <button
            onClick={() => setActiveTab('network')}
            className={`px-4 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 ${
              activeTab === 'network'
                ? 'bg-sutra-700/40 text-sutra-200 border border-sutra-600/40'
                : 'text-gray-400 hover:bg-surface-900 border border-transparent'
            }`}
          >
            🕸️ Criminal Networks
          </button>
          <button
            onClick={() => setActiveTab('predictions')}
            className={`px-4 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 ${
              activeTab === 'predictions'
                ? 'bg-sutra-700/40 text-sutra-200 border border-sutra-600/40'
                : 'text-gray-400 hover:bg-surface-900 border border-transparent'
            }`}
          >
            🔥 Forecast & Patrols
          </button>
          <button
            onClick={() => setActiveTab('rtm')}
            className={`px-4 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 ${
              activeTab === 'rtm'
                ? 'bg-sutra-700/40 text-sutra-200 border border-sutra-600/40'
                : 'text-gray-400 hover:bg-surface-900 border border-transparent'
            }`}
          >
            🌳 Environmental Risk (RTM)
          </button>
          <button
            onClick={() => setActiveTab('validation')}
            className={`px-4 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 ${
              activeTab === 'validation'
                ? 'bg-sutra-700/40 text-sutra-200 border border-sutra-600/40'
                : 'text-gray-400 hover:bg-surface-900 border border-transparent'
            }`}
          >
            ⚖️ Governance & Validation
          </button>
          <button
            onClick={() => setActiveTab('sociology')}
            className={`px-4 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 ${
              activeTab === 'sociology'
                ? 'bg-sutra-700/40 text-sutra-200 border border-sutra-600/40'
                : 'text-gray-400 hover:bg-surface-900 border border-transparent'
            }`}
          >
            🔬 Sociological Insights
          </button>
          <button
            onClick={() => setActiveTab('investigator')}
            className={`px-4 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 ${
              activeTab === 'investigator'
                ? 'bg-sutra-700/40 text-sutra-200 border border-sutra-600/40'
                : 'text-gray-400 hover:bg-surface-900 border border-transparent'
            }`}
          >
            🔍 Investigator Hub
          </button>
        </div>

        {activeTab === 'spatial' && (
          <>
            {/* Emerging Threat Alerts Feed */}
            {alerts.length > 0 && (
              <div className="glass-card p-4 border border-rose-900/30 bg-rose-950/10">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-2">
                    <span className="relative flex h-3 w-3">
                      <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
                      <span className="relative inline-flex rounded-full h-3 w-3 bg-red-500"></span>
                    </span>
                    <h3 className="text-sm font-bold text-red-400 tracking-wide uppercase">⚠️ Emerging Threat Alerts (Mann-Kendall Trend)</h3>
                  </div>
                  <span className="text-xs text-gray-500">{alerts.length} active anomalies</span>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                  {alerts.map((alert: any) => (
                    <div 
                      key={alert.h3_index} 
                      className={`p-3 rounded-lg border bg-surface-900/60 relative overflow-hidden transition-all duration-300 hover:border-red-500/40 ${
                        alert.trend_class === 'new' ? 'border-red-900/50' : 'border-orange-950/40'
                      }`}
                    >
                      <div className="flex justify-between items-start gap-2 mb-1.5">
                        <span className={`px-2 py-0.5 rounded text-[10px] font-extrabold uppercase tracking-wider ${
                          alert.trend_class === 'new' ? 'bg-red-500/20 text-red-300 border border-red-500/30' : 'bg-amber-500/20 text-amber-300 border border-amber-500/30'
                        }`}>
                          {alert.trend_class}
                        </span>
                        <span className="text-xs font-bold text-red-400">+{alert.pct_change}% surge</span>
                      </div>
                      <h4 className="text-xs font-bold text-gray-200 mb-1">{alert.alert_text}</h4>
                      <p className="text-[11px] text-gray-400 line-clamp-2 mb-2 leading-relaxed">{alert.recommended_action}</p>
                      
                      <div className="flex justify-between items-center mt-2 pt-2 border-t border-surface-800 text-[10px] text-gray-500">
                        <span>{alert.ps} · Beat {alert.beat}</span>
                        <button 
                          onClick={() => setMapCenter([alert.lon, alert.lat])}
                          className="px-2 py-0.5 bg-sutra-700/20 hover:bg-sutra-600/40 border border-sutra-600/30 rounded text-sutra-200 font-bold transition"
                        >
                          📍 Fly to Hex
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Main Content: Map + Sidebar */}
            <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
              {/* Map */}
              <div className="lg:col-span-3 glass-card overflow-hidden" style={{ height: '560px' }}>
                <MapView district={selectedDistrict} mapCenter={mapCenter} />
              </div>

              {/* Sidebar */}
              <div className="space-y-4">
                {/* District Drill-down */}
                <div className="glass-card p-4">
                  <h3 className="text-sm font-semibold text-gray-300 mb-3">🗺️ District Drill-Down</h3>
                  <button
                    onClick={() => setSelectedDistrict('')}
                    className={`w-full text-left px-3 py-1.5 rounded text-xs mb-1 transition ${!selectedDistrict ? 'bg-sutra-700/40 text-sutra-200' : 'hover:bg-surface-800 text-gray-400'}`}
                  >
                    All Karnataka
                  </button>
                  {districts.map((d: any, idx: number) => (
                    <button
                      key={`${d.district || 'unknown'}-${idx}`}
                      onClick={() => setSelectedDistrict(d.district)}
                      className={`w-full text-left px-3 py-1.5 rounded text-xs mb-0.5 transition flex justify-between ${selectedDistrict === d.district ? 'bg-sutra-700/40 text-sutra-200' : 'hover:bg-surface-800 text-gray-400'}`}
                    >
                      <span>{d.district || 'Unknown District'}</span>
                      <span className="text-gray-500">{d.count}</span>
                    </button>
                  ))}
                </div>

                {/* Crime Distribution */}
                {stats?.by_crime_head && (
                  <div className="glass-card p-4">
                    <h3 className="text-sm font-semibold text-gray-300 mb-3">📊 Top Crime Heads</h3>
                    <div className="space-y-1.5">
                      {stats.by_crime_head.slice(0, 8).map((c: any) => (
                        <div key={c.crime_head} className="flex items-center gap-2">
                          <div className="flex-1">
                            <div className="flex justify-between text-xs mb-0.5">
                              <span className="text-gray-300 capitalize">{c.crime_head.replace(/_/g, ' ')}</span>
                              <span className="text-gray-500">{c.count}</span>
                            </div>
                            <div className="h-1.5 bg-surface-900 rounded-full overflow-hidden">
                              <div
                                className="h-full bg-gradient-to-r from-sutra-600 to-sutra-400 rounded-full"
                                style={{ width: `${(c.count / stats.by_crime_head[0].count) * 100}%` }}
                              />
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          </>
        )}

        {activeTab === 'network' && (
          <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
            {/* Left side: Network Graph + search bar */}
            <div className="lg:col-span-3 flex flex-col space-y-4">
              <div className="glass-card p-4 flex flex-col md:flex-row gap-4 items-center justify-between">
                <div>
                  <h3 className="text-sm font-bold text-gray-300">🕸️ Link Analysis & Co-offending Graph</h3>
                  <p className="text-xs text-gray-500">Degree size-scaling · Louvain modularity partitions · Money trails</p>
                </div>
                {/* Search query */}
                <div className="flex w-full md:w-auto gap-2">
                  <input
                    type="text"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    placeholder="Search Accused, Case, or Account..."
                    className="px-3 py-1.5 bg-surface-900 border border-gray-800 rounded-lg text-xs w-full md:w-64 text-gray-300 focus:outline-none focus:border-sutra-600"
                  />
                  <button
                    onClick={handleSearchNetwork}
                    className="px-4 py-1.5 bg-sutra-700/40 hover:bg-sutra-600/60 border border-sutra-600/30 rounded-lg text-xs font-medium transition"
                  >
                    Search
                  </button>
                  {searchQuery && (
                    <button
                      onClick={handleResetNetwork}
                      className="px-2 py-1.5 bg-surface-800 hover:bg-surface-700 text-xs font-bold rounded-lg transition text-gray-400 border border-gray-800"
                    >
                      Clear
                    </button>
                  )}
                </div>
              </div>

              {/* Graph Container */}
              <div className="glass-card overflow-hidden relative flex-1 min-h-[500px] bg-[#0c0d12] rounded-xl border border-gray-800/40">
                {loadingNetwork ? (
                  <div className="absolute inset-0 flex items-center justify-center bg-[#0c0d12]/90 z-20">
                    <span className="text-xs text-gray-500 animate-pulse">Running centrality and community calculations...</span>
                  </div>
                ) : (
                  <NetworkGraph 
                    elements={networkElements} 
                    onNodeClick={(node) => setSelectedNode(node)} 
                    className="w-full h-full"
                  />
                )}
              </div>
            </div>

            {/* Right side: Communities / Selected Node details */}
            <div className="space-y-4 flex flex-col">
              {/* Selected Node Details Card */}
              {selectedNode ? (
                <div className="glass-card p-4 border border-sutra-700/30 bg-sutra-950/10">
                  <div className="flex items-center justify-between mb-3 border-b border-surface-800 pb-2">
                    <h4 className="text-xs font-extrabold uppercase tracking-widest text-sutra-400">Node Inspector</h4>
                    <button 
                      onClick={() => setSelectedNode(null)}
                      className="text-xs text-gray-500 hover:text-gray-355"
                    >
                      ✕
                    </button>
                  </div>
                  {/* Detailed display based on node type */}
                  {selectedNode.type === 'accused' && (
                    <div className="text-xs space-y-2 text-gray-300">
                      <div><span className="text-gray-400">ID:</span> <strong className="font-mono">{selectedNode.id}</strong></div>
                      <div><span className="text-gray-400">Name:</span> <strong className="text-sm text-gray-150">{selectedNode.label}</strong></div>
                      <div><span className="text-gray-400">Age / Gender:</span> <strong>{selectedNode.age || 'N/A'} / {selectedNode.gender}</strong></div>
                      <div>
                        <span className="text-gray-400">Rowdy Sheeter:</span>{' '}
                        <span className={`px-1.5 py-0.5 rounded text-[10px] font-extrabold ${selectedNode.rowdy_sheeter ? 'bg-danger-500/20 text-danger-300 border border-danger-500/30' : 'bg-surface-800 text-gray-450'}`}>
                          {selectedNode.rowdy_sheeter ? 'YES' : 'NO'}
                        </span>
                      </div>
                      <div className="border-t border-surface-850 pt-2 mt-2 space-y-1">
                        <div className="flex justify-between">
                          <span className="text-gray-400">Betweenness (Kingpin Score):</span>
                          <strong>{selectedNode.betweenness_centrality}</strong>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-gray-400">Louvain Community ID:</span>
                          <strong>{selectedNode.community}</strong>
                        </div>
                      </div>
                    </div>
                  )}
                  {/* Incident details */}
                  {selectedNode.type === 'incident' && (
                    <div className="text-xs space-y-2 text-gray-300">
                      <div><span className="text-gray-400">FIR:</span> <strong className="font-mono text-sm text-gray-150">{selectedNode.id}</strong></div>
                      <div><span className="text-gray-400">Crime Head:</span> <strong className="capitalize text-sutra-300">{selectedNode.crime_head.replace(/_/g, ' ')}</strong></div>
                      <div><span className="text-gray-400">Jurisdiction:</span> <strong>{selectedNode.ps}</strong></div>
                      <div><span className="text-gray-400">Value of Property:</span> <strong className="text-orange-400">Rs {selectedNode.property_value?.toLocaleString()}</strong></div>
                      <div><span className="text-gray-400">Occurrence:</span> <strong className="text-gray-400">{new Date(selectedNode.date).toLocaleDateString()}</strong></div>
                      <div className="border-t border-surface-850 pt-2 mt-2">
                        <div className="flex justify-between">
                          <span className="text-gray-400">Centrality Rank:</span>
                          <strong>{selectedNode.degree_centrality}</strong>
                        </div>
                      </div>
                    </div>
                  )}
                  {/* Account details */}
                  {selectedNode.type === 'account' && (
                    <div className="text-xs space-y-2 text-gray-300">
                      <div><span className="text-gray-400">Account ID:</span> <strong className="font-mono">{selectedNode.id}</strong></div>
                      <div><span className="text-gray-400">Bank:</span> <strong className="text-sm text-teal-400">{selectedNode.bank_name}</strong></div>
                      <div className="border-t border-surface-850 pt-2 mt-2">
                        <div className="flex justify-between">
                          <span className="text-gray-400">Louvain Community ID:</span>
                          <strong>{selectedNode.community}</strong>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              ) : null}

              {/* Modularity / Communities list */}
              <div className="glass-card p-4 flex-1 overflow-y-auto max-h-[480px]">
                <h3 className="text-xs font-extrabold text-gray-305 uppercase tracking-wider mb-3">🔍 Candidate Organized Groups (Louvain)</h3>
                <div className="space-y-3">
                  {communities.map((comm: any) => (
                    <div 
                      key={comm.community_id}
                      onClick={() => handleSelectCommunity(comm)}
                      className="p-3 bg-surface-900/60 border border-surface-800 rounded-lg hover:border-sutra-600/50 transition cursor-pointer"
                    >
                      <div className="flex justify-between items-start mb-1.5">
                        <span className="px-2 py-0.5 rounded text-[9px] bg-sutra-500/20 text-sutra-300 font-extrabold uppercase border border-sutra-500/20">
                          Group {comm.community_id}
                        </span>
                        <span className="text-[10px] text-gray-450 font-bold">{comm.members.length} members</span>
                      </div>
                      <h4 className="text-xs font-bold text-gray-200">
                        Kingpin: <span className="text-rose-400">{comm.kingpin_name}</span>
                      </h4>
                      <p className="text-[10px] text-gray-500 mt-1 capitalize">
                        Primary: {comm.primary_crime.replace(/_/g, ' ')} · {comm.total_cases} cases · {comm.total_accounts} accounts
                      </p>
                      <p className="text-[10px] text-orange-400/80 font-semibold mt-0.5">
                        Value: Rs {comm.total_value?.toLocaleString()}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'predictions' && (
          <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
            {/* Map Column */}
            <div className="lg:col-span-3 flex flex-col space-y-4">
              <div className="glass-card p-4 flex justify-between items-center">
                <div>
                  <h3 className="text-sm font-bold text-gray-305">🔥 Temporal Forecasting & Near-Repeat Analysis</h3>
                  <p className="text-xs text-gray-500">Hawkes self-exciting point process · 7-day forward risk surface</p>
                </div>
                <button
                  onClick={() => window.print()}
                  className="px-3 py-1.5 bg-sutra-700/40 hover:bg-sutra-600/60 border border-sutra-600/30 rounded-lg text-xs font-medium transition flex items-center gap-1.5"
                >
                  🖨️ Print Patrol Plan
                </button>
              </div>

              {/* Map */}
              <div className="glass-card overflow-hidden" style={{ height: '520px' }}>
                <MapView district={selectedDistrict} mapCenter={mapCenter} mode="forecast" />
              </div>
            </div>

            {/* Sidebar Column */}
            <div className="space-y-4 flex flex-col">
              {/* Knox Near-Repeat Card */}
              {knoxResult && (
                <div className="glass-card p-4 border border-orange-900/20 bg-orange-950/5">
                  <div className="flex justify-between items-center mb-2">
                    <h4 className="text-xs font-extrabold uppercase tracking-wider text-orange-400">Knox Near-Repeat Test</h4>
                    {knoxResult.p_value < 0.05 ? (
                      <span className="px-1.5 py-0.5 rounded text-[9px] bg-red-500/20 text-red-300 font-black border border-red-500/20 animate-pulse">
                        SIGNIFICANT
                      </span>
                    ) : (
                      <span className="px-1.5 py-0.5 rounded text-[9px] bg-surface-800 text-gray-500">
                        RANDOM
                      </span>
                    )}
                  </div>
                  <div className="text-xs space-y-2 text-gray-300 leading-relaxed">
                    <p className="text-gray-400">{knoxResult.conclusion}</p>
                    <div className="grid grid-cols-2 gap-2 pt-2 border-t border-surface-850 text-[11px]">
                      <div>Observed Close: <strong>{knoxResult.observed_close_pairs}</strong></div>
                      <div>Expected Mean: <strong>{knoxResult.expected_mean}</strong></div>
                      <div className="col-span-2">Monte Carlo Significance: <strong>p = {knoxResult.p_value}</strong></div>
                    </div>
                  </div>
                </div>
              )}

              {/* Patrol Allocation Plan Card */}
              <div className="glass-card p-4 flex-1 overflow-y-auto max-h-[380px] print:max-h-none">
                <h3 className="text-xs font-extrabold text-gray-305 uppercase tracking-wider mb-3">📋 Beat Patrol Schedules</h3>
                {loadingPredictions ? (
                  <div className="text-xs text-gray-500 py-4 text-center animate-pulse">Calculating optimal patrol timings...</div>
                ) : patrolPlan.length === 0 ? (
                  <div className="text-xs text-gray-500 py-4 text-center">No high-risk zones detected.</div>
                ) : (
                  <div className="space-y-2.5">
                    {patrolPlan.map((plan: any) => (
                      <div key={plan.rank} className="p-3 bg-surface-900/60 border border-surface-850 rounded-lg">
                        <div className="flex justify-between items-center mb-1">
                          <span className="text-[10px] font-bold text-gray-400">{plan.police_station} · Beat {plan.beat_no}</span>
                          <span className="px-1.5 py-0.5 rounded text-[9px] bg-red-500/10 text-red-400 font-extrabold">
                            Rank #{plan.rank}
                          </span>
                        </div>
                        <div className="text-xs font-black text-rose-400 mb-1 flex items-center gap-1.5">
                          <span>⏰ Patrol: {plan.recommended_hours}</span>
                        </div>
                        <p className="text-[10px] text-gray-500">{plan.basis}</p>
                        <div className="mt-2 flex justify-between text-[10px] text-gray-400 border-t border-surface-850/60 pt-1.5">
                          <span>Risk Coverage: <strong>{plan.risk_coverage_pct}%</strong></span>
                          <span>Score: <strong>{plan.risk_score.toFixed(3)}</strong></span>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {activeTab === 'rtm' && (
          <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
            {/* Map Column */}
            <div className="lg:col-span-3 flex flex-col space-y-4">
              <div className="glass-card p-4">
                <h3 className="text-sm font-bold text-gray-355">🌳 Risk Terrain Modeling (RTM)</h3>
                <p className="text-xs text-gray-500">Environmental-only features (POI density/distance) · Strictly zero past-crime bias</p>
              </div>

              {/* Map */}
              <div className="glass-card overflow-hidden" style={{ height: '520px' }}>
                <MapView 
                  district={selectedDistrict} 
                  mapCenter={mapCenter} 
                  mode="rtm"
                  onHexClick={(h3Index) => {
                    setSelectedRtmHex(h3Index);
                    setLoadingRtm(true);
                    getRtmExplain(h3Index, selectedDistrict || 'Bengaluru City')
                      .then(r => setSelectedHexRtmDetail(r.data?.result))
                      .catch(console.error)
                      .finally(() => setLoadingRtm(false));
                  }}
                />
              </div>
            </div>

            {/* Sidebar Column */}
            <div className="space-y-4 flex flex-col">
              {/* Local Inspector */}
              <div className="glass-card p-4">
                <h4 className="text-xs font-extrabold uppercase tracking-wider text-sutra-400 mb-3 border-b border-surface-850 pb-2">
                  Local Risk Inspector
                </h4>
                {loadingRtm ? (
                  <div className="text-xs text-gray-500 py-4 text-center animate-pulse">Running local SHAP explanation...</div>
                ) : !selectedRtmHex ? (
                  <div className="text-xs text-gray-500 py-4 text-center leading-relaxed">
                    Click any colored H3 cell on the map to inspect local environmental risk drivers and SHAP attributions.
                  </div>
                ) : selectedHexRtmDetail ? (
                  <div className="space-y-3">
                    <div className="text-xs">
                      <div className="flex justify-between items-center mb-1">
                        <span className="text-gray-400">Selected Cell:</span>
                        <strong className="font-mono">{selectedRtmHex}</strong>
                      </div>
                      <div className="flex justify-between items-center mb-2">
                        <span className="text-gray-400">RTM Risk Score:</span>
                        <strong className="text-sm text-rose-400">{(selectedHexRtmDetail.risk_score * 100).toFixed(1)}%</strong>
                      </div>
                    </div>
                    
                    <div className="space-y-2 border-t border-surface-850 pt-2.5">
                      <span className="text-[10px] font-extrabold uppercase tracking-wider text-gray-500">SHAP Driver Weights</span>
                      {selectedHexRtmDetail.raw_contributions && Object.entries(selectedHexRtmDetail.raw_contributions).map(([feat, val]: any) => {
                        const pct = Math.min(100, Math.max(0, Math.abs(val) * 100));
                        return (
                          <div key={feat} className="text-[10px]">
                            <div className="flex justify-between text-gray-355 mb-0.5">
                              <span>{feat}</span>
                              <span className={val >= 0 ? 'text-rose-400 font-bold' : 'text-emerald-400 font-bold'}>
                                {val >= 0 ? '+' : ''}{val.toFixed(2)}
                              </span>
                            </div>
                            <div className="h-1 bg-surface-900 rounded-full overflow-hidden">
                              <div 
                                className={`h-full rounded-full ${val >= 0 ? 'bg-rose-500' : 'bg-emerald-500'}`}
                                style={{ width: `${pct}%` }}
                              />
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                ) : null}
              </div>

              {/* Global coefficients */}
              <div className="glass-card p-4 flex-1 overflow-y-auto max-h-[320px]">
                <h4 className="text-xs font-extrabold uppercase tracking-wider text-gray-305 mb-3 border-b border-surface-850 pb-2">
                  Global Predictor Weights
                </h4>
                <div className="space-y-2.5">
                  {globalImportance.map((item: any) => (
                    <div key={item.feature} className="flex items-center justify-between text-xs">
                      <span className="text-gray-300 capitalize">{item.feature.replace(/_/g, ' ')}</span>
                      <div className="flex items-center gap-2">
                        <span className={`text-[10px] font-extrabold px-1.5 py-0.5 rounded ${
                          item.coefficient >= 0 ? 'bg-rose-500/10 text-rose-400' : 'bg-emerald-500/10 text-emerald-400'
                        }`}>
                          {item.coefficient >= 0 ? 'Exposes' : 'Protects'}
                        </span>
                        <strong className="font-mono w-10 text-right">{item.coefficient.toFixed(2)}</strong>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'validation' && (
          <div className="space-y-4">
            {/* Validation Metrics Row */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {validationMetrics && (
                <>
                  <div className="glass-card p-5 border-l-4 border-indigo-500 bg-indigo-950/5">
                    <div className="text-2xl font-black text-indigo-400">{validationMetrics.pai}</div>
                    <div className="text-xs font-bold text-gray-200 mt-1">Predictive Accuracy Index (PAI)</div>
                    <p className="text-[10px] text-gray-500 mt-1.5">Measures hotspot spatial prediction efficiency on the holdout week. Ideal score &gt; 1.0.</p>
                  </div>
                  <div className="glass-card p-5 border-l-4 border-emerald-500 bg-emerald-950/5">
                    <div className="text-2xl font-black text-emerald-400">{validationMetrics.hit_rate}%</div>
                    <div className="text-xs font-bold text-gray-200 mt-1">Model Capture Hit-Rate</div>
                    <p className="text-[10px] text-gray-500 mt-1.5">Percentage of holdout week crimes that occurred inside SUTRA's top 5% predicted beats.</p>
                  </div>
                  <div className="glass-card p-5 border-l-4 border-rose-500 bg-rose-950/5">
                    <h4 className="text-xs font-extrabold uppercase tracking-wide text-rose-400 mb-2">Planted Signal Validation</h4>
                    <div className="space-y-1 text-[10px] text-gray-300">
                      {validationMetrics.planted_signals_status && Object.entries(validationMetrics.planted_signals_status).map(([sig, status]: any) => (
                        <div key={sig} className="flex items-start gap-1.5">
                          <span>✅</span>
                          <div>
                            <strong className="capitalize text-gray-200">{sig.replace(/_/g, ' ')}:</strong>
                            <span className="text-gray-400 block">{status}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </>
              )}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-5 gap-4">
              {/* Left Column: Bias Configuration */}
              <div className="lg:col-span-2 space-y-4">
                <div className="glass-card p-4">
                  <h3 className="text-xs font-extrabold uppercase tracking-wider text-sutra-400 mb-3 border-b border-surface-850 pb-2 flex items-center gap-1.5">
                    🔒 Bias Safeguards & Strict Exclusions
                  </h3>
                  <div className="space-y-3 leading-relaxed">
                    <p className="text-xs text-gray-400">
                      SUTRA enforces mathematical and structural guarantees to prevent algorithmic discrimination and feedback loops.
                    </p>
                    <div className="p-3 bg-red-950/10 border border-red-900/20 rounded-lg text-xs">
                      <strong className="text-red-400 block mb-1">Strictly Excluded Demographic Features:</strong>
                      <div className="flex flex-wrap gap-1.5 mt-2">
                        {scoringConfig?.strictly_excluded_features?.map((f: string) => (
                          <span key={f} className="px-2 py-0.5 bg-red-900/20 text-red-300 rounded font-mono text-[9px] line-through decoration-red-500 decoration-2">
                            {f}
                          </span>
                        ))}
                      </div>
                    </div>
                    {scoringConfig?.rules && (
                      <div className="space-y-2.5 pt-2 border-t border-surface-850">
                        <span className="text-[10px] font-extrabold uppercase tracking-wider text-gray-500">Auditable Scoring Config:</span>
                        {scoringConfig.rules.map((rule: any) => (
                          <div key={rule.name} className="text-xs">
                            <strong className="text-gray-200">{rule.name} (Max {rule.max_points} pts)</strong>
                            <p className="text-[10px] text-gray-500">{rule.description}</p>
                            <code className="text-[9px] block bg-surface-900/60 p-1.5 rounded font-mono text-sutra-300 mt-1 border border-surface-850/60">
                              {rule.formula}
                            </code>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              </div>

              {/* Right Column: Offender Risk Scores */}
              <div className="lg:col-span-3 space-y-4">
                <div className="glass-card p-4 border border-rose-900/20 bg-rose-950/5">
                  <div className="flex items-center gap-2 text-xs text-rose-300 font-bold mb-3">
                    <span>⚠️ Human-in-the-Loop Advisory</span>
                  </div>
                  <p className="text-xs text-gray-400 leading-relaxed">
                    All calculations are advisory only. Under the Bharatiya Nagarik Suraksha Sanhita (BNSS) and KSP rules, final intervention decisions require independent judicial and executive approval by designated officers.
                  </p>
                </div>

                <div className="glass-card p-4">
                  <h3 className="text-xs font-extrabold uppercase tracking-wider text-gray-305 mb-3 border-b border-surface-850 pb-2">
                    Behavioral Offender Risk Scoring
                  </h3>
                  <div className="space-y-2">
                    {offendersList.slice(0, 10).map((offender: any) => (
                      <div key={offender.accused_id} className="border border-surface-850 rounded-lg overflow-hidden bg-surface-900/40">
                        <div 
                          onClick={() => setExpandedOffender(expandedOffender === offender.accused_id ? null : offender.accused_id)}
                          className="p-3 flex justify-between items-center cursor-pointer hover:bg-surface-800/40 transition"
                        >
                          <div>
                            <span className="text-xs font-bold text-gray-200">{offender.name}</span>
                            <span className="text-[10px] text-gray-500 block">ID: {offender.accused_id} · Age: {offender.age || 'N/A'} · Gen: {offender.gender}</span>
                          </div>
                          <div className="flex items-center gap-3">
                            {offender.rowdy_sheeter && (
                              <span className="px-1.5 py-0.5 rounded text-[8px] bg-danger-500/20 text-danger-300 border border-danger-500/20 font-black uppercase">
                                ROWDY
                              </span>
                            )}
                            <span className={`px-2 py-0.5 rounded-lg text-xs font-black ${
                              offender.risk_score >= 70 ? 'bg-red-500/20 text-red-300 border border-red-500/30' : offender.risk_score >= 40 ? 'bg-amber-500/20 text-amber-300 border border-amber-500/30' : 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30'
                            }`}>
                              Score: {offender.risk_score}
                            </span>
                          </div>
                        </div>
                        {expandedOffender === offender.accused_id && (
                          <div className="p-3 border-t border-surface-850 bg-[#0c0d12]/60 text-[11px] space-y-2 text-gray-300 leading-relaxed">
                            <span className="text-[9px] font-extrabold uppercase tracking-wider text-gray-500 block mb-1">Explainable Scoring Weights</span>
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                              {offender.breakdown?.map((b: any) => (
                                <div key={b.factor} className="p-2 bg-surface-900 border border-surface-850/60 rounded">
                                  <div className="flex justify-between font-bold text-[10px] mb-0.5 text-gray-200">
                                    <span>{b.factor}</span>
                                    <span>{b.points} / {b.max} pts</span>
                                  </div>
                                  <span className="text-[10px] text-gray-500 block">{b.detail}</span>
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'sociology' && (
          <SociologyOverlay district={selectedDistrict || 'Bengaluru City'} />
        )}

        {activeTab === 'investigator' && (
          <InvestigatorHub />
        )}

        {/* Audit Log */}
        {showAudit && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <AuditLog />
          </motion.div>
        )}
      </main>
      <AskSutra onRoute={(route) => setActiveTab(route)} />
    </div>
  );
};

export default Dashboard;
