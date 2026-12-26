import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Radar, Shield, Key, UserCheck, AlertCircle } from 'lucide-react';
import { authApi } from '../services/api';

export const Login: React.FC = () => {
  const navigate = useNavigate();
  const [username, setUsername] = useState('investigator');
  const [password, setPassword] = useState('demo123');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const res = await authApi.login({ username, password });
      localStorage.setItem('cna_token', res.access_token);
      localStorage.setItem('cna_user', JSON.stringify({
        username: res.username,
        role: res.role,
        full_name: res.full_name
      }));
      navigate('/');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Authentication failed. Please verify credentials.');
    } finally {
      setLoading(false);
    }
  };

  const setDemoRole = (u: string, p: string) => {
    setUsername(u);
    setPassword(p);
  };

  return (
    <div className="min-h-screen bg-[#070b14] flex flex-col justify-center items-center p-4 relative overflow-hidden">
      {/* Background Decorative Gradients */}
      <div className="absolute -top-40 -left-40 w-96 h-96 bg-cyan-500/10 rounded-full blur-3xl pointer-events-none" />
      <div className="absolute -bottom-40 -right-40 w-96 h-96 bg-blue-600/10 rounded-full blur-3xl pointer-events-none" />

      {/* Mandatory Demo Banner */}
      <div className="mb-6 px-4 py-1.5 rounded-full bg-amber-500/10 border border-amber-500/30 text-amber-400 text-xs font-mono flex items-center gap-2">
        <span className="w-2 h-2 rounded-full bg-amber-400 animate-ping" />
        <span>DEMO ENVIRONMENT — SYNTHETIC DATA</span>
      </div>

      <div className="w-full max-w-md bg-slate-900/80 backdrop-blur-xl border border-slate-800 rounded-2xl shadow-2xl p-8 z-10">
        {/* Header */}
        <div className="flex flex-col items-center text-center mb-8">
          <div className="w-14 h-14 rounded-2xl bg-gradient-to-tr from-cyan-600 to-blue-600 flex items-center justify-center shadow-xl shadow-cyan-500/20 mb-4 ring-1 ring-white/20">
            <Radar className="w-7 h-7 text-white" />
          </div>
          <h1 className="text-xl font-bold text-slate-100 tracking-tight">
            AI-Powered Criminal Network Analysis System
          </h1>
          <p className="text-xs text-cyan-400 font-mono mt-1 uppercase tracking-wider">
            Intelligence & Network Analysis Platform
          </p>
        </div>

        {/* Error Alert */}
        {error && (
          <div className="mb-4 p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs flex items-center gap-2">
            <AlertCircle className="w-4 h-4 flex-shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* Form */}
        <form onSubmit={handleLogin} className="space-y-4 text-xs">
          <div>
            <label className="block text-slate-300 font-medium mb-1.5 font-mono">
              INVESTIGATOR CREDENTIAL ID
            </label>
            <div className="relative">
              <UserCheck className="absolute left-3 top-2.5 w-4 h-4 text-slate-400" />
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
                className="w-full rounded-lg bg-slate-950/80 border border-slate-700 pl-9 pr-3 py-2.5 text-slate-200 focus:outline-none focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500"
                placeholder="investigator"
              />
            </div>
          </div>

          <div>
            <label className="block text-slate-300 font-medium mb-1.5 font-mono">
              SECURITY ACCESS TOKEN (PASSWORD)
            </label>
            <div className="relative">
              <Key className="absolute left-3 top-2.5 w-4 h-4 text-slate-400" />
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="w-full rounded-lg bg-slate-950/80 border border-slate-700 pl-9 pr-3 py-2.5 text-slate-200 focus:outline-none focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500"
                placeholder="demo123"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 px-4 rounded-lg bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white font-medium text-xs tracking-wide shadow-lg shadow-cyan-600/20 transition-all transform active:scale-[0.99] disabled:opacity-50 mt-2"
          >
            {loading ? 'Authenticating Session...' : 'Authenticate & Access Platform'}
          </button>
        </form>

        {/* Demo Fast Logins */}
        <div className="mt-6 pt-5 border-t border-slate-800/80">
          <div className="text-[11px] font-mono text-slate-400 mb-2 uppercase tracking-wider text-center">
            Fast Select Role Credentials:
          </div>
          <div className="grid grid-cols-2 gap-2 text-[11px]">
            <button
              onClick={() => setDemoRole('investigator', 'demo123')}
              type="button"
              className="px-2.5 py-1.5 rounded-lg bg-slate-800/60 hover:bg-slate-800 border border-slate-700/80 text-left hover:border-cyan-500/50 transition-colors"
            >
              <div className="text-cyan-400 font-mono font-medium">Investigator</div>
              <div className="text-slate-400 text-[10px]">investigator / demo123</div>
            </button>
            <button
              onClick={() => setDemoRole('analyst', 'analyst2026')}
              type="button"
              className="px-2.5 py-1.5 rounded-lg bg-slate-800/60 hover:bg-slate-800 border border-slate-700/80 text-left hover:border-cyan-500/50 transition-colors"
            >
              <div className="text-blue-400 font-mono font-medium">Senior Analyst</div>
              <div className="text-slate-400 text-[10px]">analyst / analyst2026</div>
            </button>
            <button
              onClick={() => setDemoRole('admin', 'admin2026')}
              type="button"
              className="px-2.5 py-1.5 rounded-lg bg-slate-800/60 hover:bg-slate-800 border border-slate-700/80 text-left hover:border-cyan-500/50 transition-colors"
            >
              <div className="text-purple-400 font-mono font-medium">Administrator</div>
              <div className="text-slate-400 text-[10px]">admin / admin2026</div>
            </button>
            <button
              onClick={() => setDemoRole('viewer', 'viewer2026')}
              type="button"
              className="px-2.5 py-1.5 rounded-lg bg-slate-800/60 hover:bg-slate-800 border border-slate-700/80 text-left hover:border-cyan-500/50 transition-colors"
            >
              <div className="text-emerald-400 font-mono font-medium">Audit Viewer</div>
              <div className="text-slate-400 text-[10px]">viewer / viewer2026</div>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
