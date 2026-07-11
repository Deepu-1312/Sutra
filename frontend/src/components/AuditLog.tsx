import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { getAuditLog } from '../services/api';

interface AuditEntry {
  log_id: number;
  ts: string;
  user_id: string;
  role: string;
  action: string;
  detail: string;
  row_hash: string;
}

const AuditLog: React.FC = () => {
  const [entries, setEntries] = useState<AuditEntry[]>([]);
  const [integrity, setIntegrity] = useState<{ valid: boolean; total_rows: number } | null>(null);

  useEffect(() => {
    getAuditLog(30).then((r) => {
      setEntries(r.data.entries || []);
      setIntegrity(r.data.chain_integrity);
    }).catch(console.error);
  }, []);

  return (
    <div className="glass-card p-5">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold text-gray-300">
          🔒 Hash-Chained Audit Log
        </h3>
        {integrity && (
          <span className={`badge ${integrity.valid ? 'badge-success' : 'badge-danger'}`}>
            {integrity.valid ? '✓ Chain intact' : '✗ Chain broken'}
            {' · '}{integrity.total_rows} entries
          </span>
        )}
      </div>
      <div className="max-h-60 overflow-y-auto space-y-1.5">
        {entries.map((e, i) => (
          <motion.div
            key={e.log_id || i}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.03 }}
            className="flex items-center gap-3 text-xs py-1.5 px-2 rounded hover:bg-surface-800/50"
          >
            <span className="text-gray-500 w-32 shrink-0">
              {new Date(e.ts).toLocaleString('en-IN', { hour12: false })}
            </span>
            <span className="badge badge-info w-24 text-center shrink-0">{e.role}</span>
            <span className="text-gray-300 font-medium">{e.action}</span>
            <span className="text-gray-500 truncate flex-1">{e.detail}</span>
            <span className="text-gray-600 font-mono text-[10px] w-16 shrink-0">
              {e.row_hash?.substring(0, 8)}…
            </span>
          </motion.div>
        ))}
        {entries.length === 0 && (
          <p className="text-gray-500 text-center py-4">No audit entries yet</p>
        )}
      </div>
    </div>
  );
};

export default AuditLog;
