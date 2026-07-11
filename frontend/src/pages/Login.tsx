import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { useAuth } from '../context/AuthContext';

const DEMO_ACCOUNTS = [
  { username: 'inspector_raj', role: 'Investigator', name: 'Inspector Rajesh Kumar' },
  { username: 'analyst_priya', role: 'Analyst', name: 'Priya Sharma' },
  { username: 'sp_kumar', role: 'Supervisor', name: 'SP Anil Kumar' },
  { username: 'igs_officer', role: 'Policymaker', name: 'IGS Meera Nair' },
];

const Login: React.FC = () => {
  const { login } = useAuth();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleLogin = async (user?: string) => {
    setLoading(true);
    setError('');
    try {
      await login(user || username, user ? 'sutra2026' : password);
    } catch {
      setError('Invalid credentials');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center relative overflow-hidden">
      {/* Background gradient */}
      <div className="absolute inset-0 bg-gradient-to-br from-surface-950 via-sutra-950 to-surface-950" />
      <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-sutra-600/10 rounded-full blur-3xl" />
      <div className="absolute bottom-1/4 right-1/4 w-80 h-80 bg-danger-500/5 rounded-full blur-3xl" />

      <motion.div
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
        className="relative z-10 w-full max-w-md mx-4"
      >
        {/* Logo */}
        <div className="text-center mb-8">
          <h1 className="text-5xl font-black tracking-tight gradient-text mb-2">SUTRA</h1>
          <p className="text-gray-400 text-sm tracking-widest uppercase">
            State Unified Threat & Relationship Analytics
          </p>
          <p className="text-gray-500 text-xs mt-1">Karnataka State Police · SCRB</p>
        </div>

        {/* Login Form */}
        <div className="glass-card p-8">
          <h2 className="text-lg font-semibold mb-6 text-center">Sign In</h2>

          <div className="space-y-4">
            <div>
              <label className="block text-xs font-medium text-gray-400 mb-1.5">Username</label>
              <input
                id="login-username"
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="w-full px-4 py-2.5 bg-surface-900 border border-sutra-900/30 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-sutra-500 transition"
                placeholder="Enter username"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-400 mb-1.5">Password</label>
              <input
                id="login-password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleLogin()}
                className="w-full px-4 py-2.5 bg-surface-900 border border-sutra-900/30 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-sutra-500 transition"
                placeholder="Enter password"
              />
            </div>

            {error && <p className="text-danger-400 text-sm text-center">{error}</p>}

            <button
              id="login-submit"
              onClick={() => handleLogin()}
              disabled={loading}
              className="w-full py-2.5 bg-sutra-600 hover:bg-sutra-500 text-white font-semibold rounded-lg transition disabled:opacity-50"
            >
              {loading ? 'Signing in...' : 'Sign In'}
            </button>
          </div>

          {/* Quick Login */}
          <div className="mt-6 pt-6 border-t border-gray-800">
            <p className="text-xs text-gray-500 text-center mb-3">Quick Demo Login</p>
            <div className="grid grid-cols-2 gap-2">
              {DEMO_ACCOUNTS.map((acc) => (
                <button
                  key={acc.username}
                  id={`quick-login-${acc.username}`}
                  onClick={() => handleLogin(acc.username)}
                  className="px-3 py-2 bg-surface-900 hover:bg-surface-800 border border-gray-800 hover:border-sutra-700 rounded-lg text-xs transition"
                >
                  <span className="font-medium text-gray-200">{acc.role}</span>
                  <br />
                  <span className="text-gray-500">{acc.name}</span>
                </button>
              ))}
            </div>
          </div>
        </div>
      </motion.div>
    </div>
  );
};

export default Login;
