import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Shuffle, ArrowRight, FolderSearch, Users, Sparkles } from 'lucide-react';
import { randomApi } from '../services/api';

export const RandomDemoBar: React.FC = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);

  const handleRandomPerson = async () => {
    setLoading(true);
    try {
      const res = await randomApi.getRandomPerson();
      if (res?.id) {
        navigate(`/person/${res.id}`);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleRandomCase = async () => {
    setLoading(true);
    try {
      const res = await randomApi.getRandomCase();
      if (res?.id) {
        navigate(`/cases/${res.id}`);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleRandomCommunity = async () => {
    setLoading(true);
    try {
      const res = await randomApi.getRandomCommunity();
      if (res?.community_id) {
        navigate(`/analytics?community=${res.community_id}`);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-wrap items-center justify-between gap-3 bg-gradient-to-r from-slate-900/90 via-slate-900/95 to-slate-900/90 border border-cyan-500/20 px-4 py-2.5 rounded-xl shadow-lg">
      <div className="flex items-center gap-2 text-xs text-cyan-400 font-mono">
        <Sparkles className="w-4 h-4 text-cyan-400 animate-pulse" />
        <span className="font-semibold tracking-wide uppercase text-slate-300">Fast Demo Navigator:</span>
      </div>

      <div className="flex flex-wrap items-center gap-2">
        <button
          onClick={handleRandomPerson}
          disabled={loading}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-blue-600/20 hover:bg-blue-600/30 text-blue-300 border border-blue-500/30 text-xs font-medium transition-all hover:scale-[1.02]"
        >
          <Shuffle className="w-3.5 h-3.5" />
          <span>Explore Random Investigation</span>
        </button>

        <button
          onClick={handleRandomPerson}
          disabled={loading}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 text-xs font-medium transition-all hover:scale-[1.02]"
        >
          <span>Next Entity</span>
          <ArrowRight className="w-3.5 h-3.5 text-slate-400" />
        </button>

        <button
          onClick={handleRandomCase}
          disabled={loading}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-rose-600/20 hover:bg-rose-600/30 text-rose-300 border border-rose-500/30 text-xs font-medium transition-all hover:scale-[1.02]"
        >
          <FolderSearch className="w-3.5 h-3.5" />
          <span>Random Case</span>
        </button>

        <button
          onClick={handleRandomCommunity}
          disabled={loading}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 border border-emerald-500/30 text-xs font-medium transition-all hover:scale-[1.02]"
        >
          <Users className="w-3.5 h-3.5" />
          <span>Explore Another Community</span>
        </button>
      </div>
    </div>
  );
};
