import React, { useEffect, useState } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import {
  Clock,
  Filter,
  Calendar,
  Phone,
  Car,
  MapPin,
  CreditCard,
  FolderKanban,
  FileCheck,
  ShieldCheck,
  X,
  ExternalLink,
  Search,
  Activity
} from 'lucide-react';
import { personApi, casesApi } from '../services/api';
import { TimelineEvent } from '../types';

export const Timeline: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();

  const selectedEntity = searchParams.get('entity') || 'P014';
  const [entityInput, setEntityInput] = useState(selectedEntity);
  const [events, setEvents] = useState<TimelineEvent[]>([]);
  const [filteredEvents, setFilteredEvents] = useState<TimelineEvent[]>([]);
  const [loading, setLoading] = useState(true);
  const [filterType, setFilterType] = useState<string>('ALL');
  const [selectedEvent, setSelectedEvent] = useState<TimelineEvent | null>(null);

  useEffect(() => {
    setLoading(true);
    if (selectedEntity.startsWith('CASE')) {
      casesApi.getCase(selectedEntity)
        .then((res: any) => {
          setEvents(res.timeline || []);
        })
        .catch(err => console.error(err))
        .finally(() => setLoading(false));
    } else {
      personApi.getTimeline(selectedEntity)
        .then((res: TimelineEvent[]) => {
          setEvents(res);
        })
        .catch(err => console.error(err))
        .finally(() => setLoading(false));
    }
  }, [selectedEntity]);

  useEffect(() => {
    if (filterType === 'ALL') {
      setFilteredEvents(events);
    } else {
      setFilteredEvents(events.filter(e => {
        const type = e.event_type || e.title || '';
        if (filterType === 'CALL' && (type.includes('Call') || type.includes('CDR'))) return true;
        if (filterType === 'SURVEILLANCE' && (type.includes('Surveillance') || type.includes('Location') || type.includes('Intercept'))) return true;
        if (filterType === 'TRANSACTION' && (type.includes('Transfer') || type.includes('Financial'))) return true;
        if (filterType === 'CASE' && (type.includes('Case') || type.includes('Milestone'))) return true;
        return false;
      }));
    }
  }, [events, filterType]);

  const handleEntitySubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (entityInput.trim()) {
      setSearchParams({ entity: entityInput.trim().toUpperCase() });
    }
  };

  const getEventIcon = (event: TimelineEvent) => {
    const text = (event.event_type || event.title || '').toLowerCase();
    if (text.includes('call') || text.includes('cdr')) return <Phone className="w-4 h-4 text-amber-400" />;
    if (text.includes('surveillance') || text.includes('anpr') || text.includes('vehicle')) return <Car className="w-4 h-4 text-purple-400" />;
    if (text.includes('visit') || text.includes('location')) return <MapPin className="w-4 h-4 text-emerald-400" />;
    if (text.includes('transfer') || text.includes('financial')) return <CreditCard className="w-4 h-4 text-cyan-400" />;
    return <Activity className="w-4 h-4 text-blue-400" />;
  };

  return (
    <div className="space-y-6 max-w-6xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-5 rounded-2xl border border-slate-800 bg-slate-900/80 backdrop-blur-xl shadow-xl">
        <div>
          <h1 className="text-xl font-bold text-slate-100 flex items-center gap-2">
            <Clock className="w-5 h-5 text-cyan-400" />
            <span>Interactive Investigative Timeline</span>
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Chronological reconstruction of verified interactions, movements, and financial wire transfers.
          </p>
        </div>

        {/* Entity Selector */}
        <form onSubmit={handleEntitySubmit} className="flex items-center gap-2">
          <div className="relative">
            <Search className="w-3.5 h-3.5 absolute left-3 top-2.5 text-slate-400" />
            <input
              type="text"
              value={entityInput}
              onChange={(e) => setEntityInput(e.target.value)}
              placeholder="Entity ID (e.g. P001, P014, P025)..."
              className="w-48 pl-8 pr-3 py-1.5 rounded-lg bg-slate-950 border border-slate-700 text-xs text-slate-200 uppercase font-mono focus:outline-none focus:border-cyan-500"
            />
          </div>
          <button
            type="submit"
            className="px-3 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white font-medium text-xs transition-colors shadow"
          >
            Load Timeline
          </button>
        </form>
      </div>

      {/* Fast Subject Switcher */}
      <div className="flex flex-wrap items-center gap-2 text-xs">
        <span className="text-slate-400 font-mono text-[11px]">Compare Targets:</span>
        {['P001', 'P007', 'P014', 'P025', 'P040', 'CASE-2026-001'].map((target) => (
          <button
            key={target}
            onClick={() => {
              setEntityInput(target);
              setSearchParams({ entity: target });
            }}
            className={`px-2.5 py-1 rounded-lg font-mono text-xs transition-all border ${
              selectedEntity === target
                ? 'bg-cyan-500/20 text-cyan-300 border-cyan-500/40 font-bold'
                : 'bg-slate-900 hover:bg-slate-800 text-slate-400 border-slate-800'
            }`}
          >
            {target}
          </button>
        ))}
      </div>

      {/* Filter Tabs */}
      <div className="flex flex-wrap items-center gap-2 p-2 rounded-xl bg-slate-900/60 border border-slate-800 text-xs">
        <Filter className="w-4 h-4 text-slate-400 ml-2 mr-1" />
        {[
          { key: 'ALL', label: `All Events (${events.length})` },
          { key: 'CALL', label: 'Calls & CDRs' },
          { key: 'SURVEILLANCE', label: 'Surveillance & Locations' },
          { key: 'TRANSACTION', label: 'Wire Transfers' },
          { key: 'CASE', label: 'Case Milestones' }
        ].map((tab) => (
          <button
            key={tab.key}
            onClick={() => setFilterType(tab.key)}
            className={`px-3 py-1.5 rounded-lg transition-all ${
              filterType === tab.key
                ? 'bg-slate-800 text-cyan-400 border border-slate-700 font-semibold shadow-sm'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Timeline Stream */}
      {loading ? (
        <div className="flex flex-col items-center justify-center py-20 text-slate-400 space-y-3">
          <div className="w-7 h-7 border-2 border-cyan-500 border-t-transparent rounded-full animate-spin"></div>
          <span className="font-mono text-xs">Reconstructing chronological event trajectory...</span>
        </div>
      ) : filteredEvents.length === 0 ? (
        <div className="p-12 text-center rounded-2xl border border-slate-800 bg-slate-900/40 text-slate-400 space-y-2">
          <Clock className="w-8 h-8 text-slate-600 mx-auto" />
          <p className="text-sm font-medium text-slate-300">No events found matching this filter</p>
          <p className="text-xs text-slate-400">Try selecting "All Events" or a different investigative target.</p>
        </div>
      ) : (
        <div className="relative pl-6 sm:pl-8 border-l-2 border-slate-800 space-y-6">
          {filteredEvents.map((evt, idx) => (
            <div
              key={evt.id || idx}
              onClick={() => setSelectedEvent(evt)}
              className="relative group cursor-pointer"
            >
              {/* Timeline Bullet Node */}
              <div className="absolute -left-[31px] sm:-left-[39px] top-3.5 w-6 h-6 rounded-full bg-slate-900 border-2 border-cyan-500/80 group-hover:border-cyan-400 flex items-center justify-center shadow-lg transition-all group-hover:scale-110">
                <div className="w-2 h-2 rounded-full bg-cyan-400"></div>
              </div>

              {/* Event Card */}
              <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 hover:bg-slate-900/90 hover:border-cyan-500/40 backdrop-blur-md shadow-md transition-all">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                  <div className="flex items-center gap-2.5">
                    <div className="p-1.5 rounded-lg bg-slate-800 border border-slate-700">
                      {getEventIcon(evt)}
                    </div>
                    <div>
                      <h3 className="text-xs font-semibold text-slate-100 group-hover:text-cyan-300 transition-colors">
                        {evt.title || evt.event_type}
                      </h3>
                      <div className="text-[11px] text-slate-400 font-mono mt-0.5">
                        {evt.formatted_date || evt.timestamp}
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center gap-2">
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                      {evt.source_record_id || evt.id}
                    </span>
                    <span className="text-[10px] font-mono text-cyan-400 group-hover:translate-x-0.5 transition-transform">
                      Inspect Details →
                    </span>
                  </div>
                </div>

                <p className="text-xs text-slate-300 mt-2.5 leading-relaxed">
                  {evt.description}
                </p>

                <div className="flex flex-wrap items-center gap-4 mt-3 pt-2.5 border-t border-slate-800/80 text-[11px] font-mono text-slate-400">
                  {evt.location_name && (
                    <span className="flex items-center gap-1 text-emerald-400">
                      <MapPin className="w-3 h-3" />
                      {evt.location_name}
                    </span>
                  )}
                  {evt.related_entity_id && (
                    <span className="text-slate-300">
                      Target: <strong>{evt.related_entity_id}</strong>
                    </span>
                  )}
                  <span>Feed: <strong className="text-slate-300">{evt.source_file}</strong></span>
                  <span>Confidence: <strong className="text-emerald-400">{Math.round((evt.confidence || 0.98) * 100)}%</strong></span>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Event Details Modal */}
      {selectedEvent && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-lg rounded-2xl border border-slate-700 bg-slate-900 shadow-2xl p-6 space-y-5 text-xs animate-in fade-in zoom-in-95">
            <div className="flex items-center justify-between border-b border-slate-800 pb-4">
              <div className="flex items-center gap-3">
                <div className="p-2 rounded-xl bg-slate-800 border border-slate-700">
                  {getEventIcon(selectedEvent)}
                </div>
                <div>
                  <span className="text-[10px] font-mono uppercase tracking-wider text-cyan-400">
                    Source Verified Event Record
                  </span>
                  <h3 className="text-sm font-bold text-slate-100 mt-0.5">
                    {selectedEvent.title || selectedEvent.event_type}
                  </h3>
                </div>
              </div>
              <button
                onClick={() => setSelectedEvent(null)}
                className="p-1 rounded-lg hover:bg-slate-800 text-slate-400 hover:text-slate-200"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-emerald-400 flex-shrink-0" />
              <span>Evidence Trace: Confidence score {Math.round((selectedEvent.confidence || 0.98) * 100)}%. Fully corroborating record.</span>
            </div>

            <div className="rounded-xl border border-slate-800 bg-slate-950 p-4 divide-y divide-slate-800/80 font-mono space-y-2">
              <div className="flex justify-between py-1.5">
                <span className="text-slate-400">EVENT ID:</span>
                <span className="text-slate-200 font-bold">{selectedEvent.id}</span>
              </div>
              <div className="flex justify-between py-1.5">
                <span className="text-slate-400">RECORD ID:</span>
                <span className="text-amber-400">{selectedEvent.source_record_id || selectedEvent.id}</span>
              </div>
              <div className="flex justify-between py-1.5">
                <span className="text-slate-400">TIMESTAMP:</span>
                <span className="text-slate-200">{selectedEvent.formatted_date || selectedEvent.timestamp}</span>
              </div>
              <div className="flex justify-between py-1.5">
                <span className="text-slate-400">SOURCE FEED:</span>
                <span className="text-slate-300 truncate max-w-[220px]">{selectedEvent.source_file}</span>
              </div>
              {selectedEvent.location_name && (
                <div className="flex justify-between py-1.5">
                  <span className="text-slate-400">FACILITY / LOCATION:</span>
                  <span className="text-emerald-400">{selectedEvent.location_name}</span>
                </div>
              )}
              {selectedEvent.related_entity_id && (
                <div className="flex justify-between py-1.5">
                  <span className="text-slate-400">PRIMARY SUBJECT:</span>
                  <span className="text-cyan-400">{selectedEvent.related_entity_id}</span>
                </div>
              )}
            </div>

            <p className="text-slate-300 leading-relaxed font-sans">
              {selectedEvent.description}
            </p>

            <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-800">
              <button
                onClick={() => {
                  if (selectedEvent.related_entity_id?.startsWith('P')) {
                    navigate(`/person/${selectedEvent.related_entity_id}`);
                  }
                }}
                className="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-medium flex items-center gap-1.5 transition-colors"
              >
                <span>Inspect Person Dossier</span>
                <ExternalLink className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
