import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, Shield, LogOut, User as UserIcon, AlertTriangle, ExternalLink } from 'lucide-react';
import { searchApi, authApi } from '../services/api';
import { SearchResultItem } from '../types';

export const Navbar: React.FC = () => {
  const navigate = useNavigate();
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<SearchResultItem[]>([]);
  const [isSearching, setIsSearching] = useState(false);
  const [showDropdown, setShowDropdown] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  const user = JSON.parse(localStorage.getItem('cna_user') || '{"username":"investigator","role":"INVESTIGATOR","full_name":"Chief Investigator Marcus Reed"}');

  useEffect(() => {
    if (!searchQuery.trim()) {
      setSearchResults([]);
      setShowDropdown(false);
      return;
    }

    const timer = setTimeout(async () => {
      setIsSearching(true);
      try {
        const res = await searchApi.globalSearch(searchQuery);
        setSearchResults(res.results || []);
        setShowDropdown(true);
      } catch (err) {
        console.error('Search error', err);
      } finally {
        setIsSearching(false);
      }
    }, 250);

    return () => clearTimeout(timer);
  }, [searchQuery]);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setShowDropdown(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleSelectResult = (item: SearchResultItem) => {
    setShowDropdown(false);
    setSearchQuery('');
    navigate(item.url);
  };

  const handleLogout = async () => {
    try {
      await authApi.logout();
    } catch (e) {
      console.error('Logout error', e);
    } finally {
      localStorage.removeItem('cna_token');
      localStorage.removeItem('cna_user');
      navigate('/login');
    }
  };

  return (
    <header className="sticky top-0 z-40 w-full border-b border-slate-800/80 bg-slate-950/90 backdrop-blur-md">
      {/* Mandatory Demo Banner */}
      <div className="bg-amber-500/10 border-b border-amber-500/20 px-4 py-1 text-center text-xs font-mono text-amber-400 flex items-center justify-center gap-2">
        <AlertTriangle className="w-3.5 h-3.5 text-amber-400" />
        <span className="font-semibold tracking-wider">DEMO ENVIRONMENT — SYNTHETIC DATA ONLY</span>
        <span className="text-amber-500/80 hidden md:inline">| All entities and records are fictional simulation models</span>
      </div>

      <div className="flex h-14 items-center justify-between px-4 sm:px-6">
        {/* Global Search Bar */}
        <div className="relative flex-1 max-w-lg" ref={dropdownRef}>
          <div className="relative">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
            <input
              type="text"
              placeholder="Global Search (e.g. Marcus, P014, V003, CASE-2026-001)..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              onFocus={() => {
                if (searchResults.length > 0) setShowDropdown(true);
              }}
              className="w-full rounded-lg bg-slate-900/90 border border-slate-700/80 pl-9 pr-4 py-1.5 text-xs text-slate-200 placeholder-slate-400 focus:outline-none focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 transition-all font-sans"
            />
            {isSearching && (
              <div className="absolute right-3 top-2.5 h-4 w-4 border-2 border-cyan-500 border-t-transparent rounded-full animate-spin" />
            )}
          </div>

          {/* Search Dropdown */}
          {showDropdown && searchResults.length > 0 && (
            <div className="absolute left-0 right-0 top-11 z-50 rounded-xl border border-slate-700 bg-slate-900/95 backdrop-blur-xl shadow-2xl overflow-hidden divide-y divide-slate-800">
              <div className="px-3 py-1.5 bg-slate-950/60 text-[11px] font-mono text-slate-400 uppercase tracking-wider flex justify-between">
                <span>Matching Intelligence Records ({searchResults.length})</span>
                <span>Select to inspect</span>
              </div>
              <div className="max-h-80 overflow-y-auto">
                {searchResults.map((item) => (
                  <div
                    key={`${item.type}_${item.id}`}
                    onClick={() => handleSelectResult(item)}
                    className="flex items-center justify-between px-3 py-2.5 hover:bg-slate-800/80 cursor-pointer transition-colors"
                  >
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-semibold text-slate-100">{item.title}</span>
                        <span className="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-300 font-mono border border-slate-700">
                          {item.type}
                        </span>
                      </div>
                      {item.subtitle && (
                        <div className="text-[11px] text-slate-400 mt-0.5">{item.subtitle}</div>
                      )}
                    </div>
                    {item.badge && (
                      <span className="text-[10px] px-2 py-0.5 rounded bg-cyan-950 text-cyan-400 border border-cyan-800/50 font-mono">
                        {item.badge}
                      </span>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* User Info & Actions */}
        <div className="flex items-center gap-3">
          <div className="hidden sm:flex items-center gap-2 pl-3 border-l border-slate-800">
            <div className="w-8 h-8 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center text-slate-300">
              <UserIcon className="w-4 h-4 text-cyan-400" />
            </div>
            <div className="text-left">
              <div className="text-xs font-medium text-slate-200">{user.full_name || 'Investigator'}</div>
              <div className="text-[10px] text-cyan-400 font-mono flex items-center gap-1">
                <Shield className="w-3 h-3 text-cyan-400 inline" />
                <span>{user.role || 'INVESTIGATOR'}</span>
              </div>
            </div>
          </div>

          <button
            onClick={handleLogout}
            title="Sign Out"
            className="p-2 rounded-lg hover:bg-slate-800 text-slate-400 hover:text-rose-400 transition-colors border border-transparent hover:border-slate-700"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </div>
    </header>
  );
};
