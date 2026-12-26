import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  X,
  ExternalLink,
  ShieldAlert,
  Activity,
  Phone,
  Car,
  MapPin,
  Building2,
  CreditCard,
  FolderGit2,
  Calendar,
  FileText,
  Users,
  Flame,
  FileCheck,
  Share2,
  Radio,
  Clock,
  Sparkles,
  ArrowRight
} from 'lucide-react';
import { entityApi } from '../services/api';
import { ENTITY_COLORS } from '../utils/colors';

interface DetailDrawerProps {
  entityId: string | null;
  onClose: () => void;
}

export const DetailDrawer: React.FC<DetailDrawerProps> = ({ entityId, onClose }) => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    if (!entityId) {
      setData(null);
      return;
    }

    setLoading(true);
    entityApi.getEntity(entityId)
      .then(res => setData(res))
      .catch(() => {
        setData({
          id: entityId,
          type: entityId.startsWith('CASE') ? 'Case' : (entityId.startsWith('P') ? 'Person' : 'Entity'),
          name: entityId,
          details: { id: entityId, notice: 'Synthetic database record' }
        });
      })
      .finally(() => setLoading(false));
  }, [entityId]);

  if (!entityId) return null;

  const type = data?.type || 'Entity';
  const details = data?.details || {};

  const renderIcon = () => {
    switch (type) {
      case 'Person': return <Activity className="w-5 h-5 text-blue-400" />;
      case 'Phone': return <Phone className="w-5 h-5 text-amber-400" />;
      case 'Vehicle': return <Car className="w-5 h-5 text-purple-400" />;
      case 'Location': return <MapPin className="w-5 h-5 text-emerald-400" />;
      case 'Organization': return <Building2 className="w-5 h-5 text-indigo-400" />;
      case 'Account': return <CreditCard className="w-5 h-5 text-cyan-400" />;
      case 'Case': return <FolderGit2 className="w-5 h-5 text-rose-400" />;
      case 'Event': return <Clock className="w-5 h-5 text-pink-400" />;
      default: return <FileText className="w-5 h-5 text-slate-400" />;
    }
  };

  return (
    <div className="fixed inset-y-0 right-0 z-50 w-full sm:w-[440px] bg-[#090d16]/95 backdrop-blur-2xl border-l border-slate-800 shadow-2xl flex flex-col transform transition-transform duration-300 ease-in-out">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-slate-800 bg-slate-950/60">
        <div className="flex items-center gap-3 min-w-0">
          <div className="p-2.5 rounded-xl bg-slate-900 border border-slate-700/80 flex-shrink-0 shadow-md">
            {renderIcon()}
          </div>
          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <span className="text-[10px] font-mono uppercase tracking-wider text-cyan-400 px-2 py-0.5 rounded bg-cyan-950/80 border border-cyan-800/60">
                {type} Dossier
              </span>
              <span className="text-xs font-mono text-slate-400">{entityId}</span>
            </div>
            <h3 className="text-sm font-bold text-slate-100 mt-1 truncate">
              {data?.name || entityId}
            </h3>
          </div>
        </div>
        <button
          onClick={onClose}
          className="p-1.5 rounded-lg hover:bg-slate-800 text-slate-400 hover:text-slate-200 transition-colors flex-shrink-0 ml-2"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      {/* Body Content */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4 text-xs">
        {loading ? (
          <div className="flex flex-col items-center justify-center py-20 text-slate-400 space-y-3">
            <div className="w-7 h-7 border-2 border-cyan-500 border-t-transparent rounded-full animate-spin"></div>
            <span className="font-mono text-xs">Accessing intelligence dossier for {entityId}...</span>
          </div>
        ) : (
          <>
            {/* Standard Notice Banner */}
            <div className="p-3 rounded-lg bg-amber-500/10 border border-amber-500/25 text-amber-300 flex items-start gap-2.5 shadow-sm">
              <ShieldAlert className="w-4 h-4 text-amber-400 mt-0.5 flex-shrink-0" />
              <div>
                <div className="font-semibold text-amber-200 text-xs">Requires Investigator Review</div>
                <div className="text-[10px] text-amber-300/80 mt-0.5 leading-relaxed">
                  Observed analytical indicator based on synthetic network data. Does not infer criminal conduct.
                </div>
              </div>
            </div>

            {/* 1. PERSON VIEW */}
            {type === 'Person' && (
              <div className="space-y-4">
                {/* Network Importance Gauge */}
                <div className="p-3.5 rounded-xl border border-cyan-500/20 bg-slate-950/60 space-y-2">
                  <div className="flex items-center justify-between font-mono text-xs">
                    <span className="text-slate-400">NETWORK IMPORTANCE</span>
                    <span className="text-cyan-400 font-bold text-sm">{details.network_importance ?? '0.00'}</span>
                  </div>
                  <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-gradient-to-r from-cyan-500 to-blue-500 rounded-full"
                      style={{ width: `${Math.min((details.network_importance || 0.1) * 100, 100)}%` }}
                    />
                  </div>
                  <div className="flex justify-between text-[10px] font-mono text-slate-500">
                    <span>Degree: {details.degree_centrality ?? '0.00'}</span>
                    <span>Betweenness: {details.betweenness_centrality ?? '0.00'}</span>
                    <span>PageRank: {details.pagerank ?? '0.00'}</span>
                  </div>
                </div>

                {/* Person 9-Metric Stat Grid */}
                <div>
                  <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400 mb-2">
                    Operational Connections & Records
                  </div>
                  <div className="grid grid-cols-3 gap-2 text-center">
                    <div className="p-2 rounded-lg bg-slate-950/60 border border-slate-800">
                      <div className="text-sm font-bold text-blue-400 font-mono">{details.connections ?? 0}</div>
                      <div className="text-[10px] text-slate-400">Connections</div>
                    </div>
                    <div className="p-2 rounded-lg bg-slate-950/60 border border-slate-800">
                      <div className="text-sm font-bold text-rose-400 font-mono">{details.cases ?? 0}</div>
                      <div className="text-[10px] text-slate-400">Cases</div>
                    </div>
                    <div className="p-2 rounded-lg bg-slate-950/60 border border-slate-800">
                      <div className="text-sm font-bold text-emerald-400 font-mono">{details.locations ?? 0}</div>
                      <div className="text-[10px] text-slate-400">Locations</div>
                    </div>
                    <div className="p-2 rounded-lg bg-slate-950/60 border border-slate-800">
                      <div className="text-sm font-bold text-purple-400 font-mono">{details.vehicles ?? 0}</div>
                      <div className="text-[10px] text-slate-400">Vehicles</div>
                    </div>
                    <div className="p-2 rounded-lg bg-slate-950/60 border border-slate-800">
                      <div className="text-sm font-bold text-indigo-400 font-mono">{details.organizations ?? 0}</div>
                      <div className="text-[10px] text-slate-400">Organizations</div>
                    </div>
                    <div className="p-2 rounded-lg bg-slate-950/60 border border-slate-800">
                      <div className="text-sm font-bold text-amber-400 font-mono">{details.communications ?? 0}</div>
                      <div className="text-[10px] text-slate-400">Calls</div>
                    </div>
                    <div className="p-2 rounded-lg bg-slate-950/60 border border-slate-800">
                      <div className="text-sm font-bold text-cyan-400 font-mono">{details.transactions ?? 0}</div>
                      <div className="text-[10px] text-slate-400">Transfers</div>
                    </div>
                    <div className="p-2 rounded-lg bg-slate-950/60 border border-slate-800">
                      <div className="text-sm font-bold text-red-400 font-mono">{details.alerts ?? 0}</div>
                      <div className="text-[10px] text-slate-400">Alerts</div>
                    </div>
                    <div className="p-2 rounded-lg bg-slate-950/60 border border-slate-800">
                      <div className="text-sm font-bold text-teal-400 font-mono">{details.evidence ?? 0}</div>
                      <div className="text-[10px] text-slate-400">Evidence</div>
                    </div>
                  </div>
                </div>

                {/* Profile Attributes */}
                <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-3 divide-y divide-slate-800/60 font-sans">
                  <div className="py-1.5 flex justify-between">
                    <span className="text-slate-400">Full Name:</span>
                    <span className="text-slate-200 font-medium">{details.name || data?.name}</span>
                  </div>
                  <div className="py-1.5 flex justify-between">
                    <span className="text-slate-400">Entity ID:</span>
                    <span className="text-cyan-400 font-mono">{details.id || entityId}</span>
                  </div>
                  <div className="py-1.5 flex justify-between">
                    <span className="text-slate-400">Alias / Moniker:</span>
                    <span className="text-slate-200">{details.alias || 'None recorded'}</span>
                  </div>
                  <div className="py-1.5 flex justify-between">
                    <span className="text-slate-400">Occupation / Role:</span>
                    <span className="text-slate-200">{details.occupation || 'Unknown'}</span>
                  </div>
                  <div className="py-1.5 flex justify-between">
                    <span className="text-slate-400">Community Cluster:</span>
                    <span className="text-indigo-300 font-mono">{details.community || 'Unassigned'}</span>
                  </div>
                  <div className="py-1.5 flex justify-between">
                    <span className="text-slate-400">National ID:</span>
                    <span className="text-slate-200 font-mono">{details.national_id || 'N/A'}</span>
                  </div>
                  <div className="py-1.5 flex justify-between">
                    <span className="text-slate-400">Registered Address:</span>
                    <span className="text-slate-200 text-right truncate max-w-[200px]">{details.address || 'N/A'}</span>
                  </div>
                </div>
              </div>
            )}

            {/* 2. VEHICLE VIEW */}
            {type === 'Vehicle' && (
              <div className="space-y-4">
                <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-3.5 divide-y divide-slate-800/60 font-sans">
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">License Plate:</span>
                    <span className="text-purple-400 font-mono font-bold text-sm">{details.license_plate}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Make & Model:</span>
                    <span className="text-slate-200 font-semibold">{details.make} {details.model}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Vehicle Color:</span>
                    <span className="text-slate-200">{details.color}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Model Year:</span>
                    <span className="text-slate-200 font-mono">{details.year}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">VIN (Chassis):</span>
                    <span className="text-slate-300 font-mono text-[11px]">{details.vin}</span>
                  </div>
                </div>

                {/* Registered Owner Card */}
                <div className="p-3.5 rounded-xl border border-slate-800 bg-slate-950/60 space-y-1.5">
                  <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400">
                    Registered Title Holder
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <div className="w-7 h-7 rounded-lg bg-blue-500/20 text-blue-400 flex items-center justify-center font-bold text-xs">
                        P
                      </div>
                      <div>
                        <div className="text-slate-100 font-semibold text-xs">{details.registered_owner}</div>
                        <div className="text-slate-500 font-mono text-[10px]">{details.owner_id}</div>
                      </div>
                    </div>
                    {details.owner_id && (
                      <button
                        onClick={() => navigate(`/person/${details.owner_id}`)}
                        className="px-2.5 py-1 rounded bg-blue-600/20 hover:bg-blue-600/30 text-blue-300 font-mono text-[10px] border border-blue-500/30"
                      >
                        Inspect Owner →
                      </button>
                    )}
                  </div>
                </div>

                {/* Surveillance Sightings */}
                <div className="p-3.5 rounded-xl border border-slate-800 bg-slate-950/60 space-y-2">
                  <div className="flex items-center justify-between text-[10px] font-mono text-slate-400 uppercase tracking-wider">
                    <span>ANPR & Surveillance Hits</span>
                    <span className="text-purple-400 font-bold">{details.surveillance_sightings_count ?? 0} Sightings</span>
                  </div>
                  <div className="text-slate-300 text-xs">
                    Recent Location Captures: <span className="text-slate-400 font-mono">{details.recent_locations || 'None'}</span>
                  </div>
                </div>
              </div>
            )}

            {/* 3. LOCATION VIEW */}
            {type === 'Location' && (
              <div className="space-y-4">
                <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-3.5 divide-y divide-slate-800/60">
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Facility Name:</span>
                    <span className="text-emerald-400 font-bold">{details.name || data?.name}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Facility Classification:</span>
                    <span className="text-slate-200 font-medium">{details.location_type}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">City / Sector:</span>
                    <span className="text-slate-200 font-semibold">{details.city}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Street Address:</span>
                    <span className="text-slate-300 text-right truncate max-w-[200px]">{details.address}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">GPS Coordinates:</span>
                    <span className="text-cyan-400 font-mono text-[11px]">{details.coordinates}</span>
                  </div>
                </div>

                <div className="p-3.5 rounded-xl border border-slate-800 bg-slate-950/60 space-y-2">
                  <div className="flex items-center justify-between text-[10px] font-mono text-slate-400 uppercase tracking-wider">
                    <span>Surveillance Activity Log</span>
                    <span className="text-emerald-400 font-bold">{details.recorded_events_count ?? 0} Events</span>
                  </div>
                  <div className="text-slate-300 text-xs">
                    Observed Intercepts: <span className="text-slate-400 font-mono">{details.observed_visitors_sample || 'None'}</span>
                  </div>
                </div>
              </div>
            )}

            {/* 4. PHONE VIEW */}
            {type === 'Phone' && (
              <div className="space-y-4">
                <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-3.5 divide-y divide-slate-800/60">
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">MSISDN Number:</span>
                    <span className="text-amber-400 font-mono font-bold text-sm">{details.phone_number}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Network Carrier:</span>
                    <span className="text-slate-200 font-semibold">{details.carrier}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Device IMEI:</span>
                    <span className="text-slate-300 font-mono text-[11px]">{details.imei}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">SIM IMSI:</span>
                    <span className="text-slate-300 font-mono text-[11px]">{details.imsi}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Total CDR Records:</span>
                    <span className="text-cyan-400 font-mono font-bold">{details.call_records_count ?? 0} Calls</span>
                  </div>
                </div>

                <div className="p-3.5 rounded-xl border border-slate-800 bg-slate-950/60 space-y-1.5">
                  <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400">
                    Registered Subscriber
                  </div>
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="text-slate-100 font-semibold text-xs">{details.subscriber}</div>
                      <div className="text-slate-500 font-mono text-[10px]">{details.subscriber_id}</div>
                    </div>
                    {details.subscriber_id && (
                      <button
                        onClick={() => navigate(`/person/${details.subscriber_id}`)}
                        className="px-2.5 py-1 rounded bg-amber-600/20 hover:bg-amber-600/30 text-amber-300 font-mono text-[10px] border border-amber-500/30"
                      >
                        Inspect Dossier →
                      </button>
                    )}
                  </div>
                </div>
              </div>
            )}

            {/* 5. ORGANIZATION VIEW */}
            {type === 'Organization' && (
              <div className="space-y-4">
                <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-3.5 divide-y divide-slate-800/60">
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Corporate Name:</span>
                    <span className="text-indigo-400 font-bold">{details.name || data?.name}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Industry / Entity Type:</span>
                    <span className="text-slate-200 font-medium">{details.org_type}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Registration Number:</span>
                    <span className="text-slate-300 font-mono">{details.registration_number}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Registered Address:</span>
                    <span className="text-slate-300 text-right truncate max-w-[200px]">{details.registered_address}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Linked Bank Accounts:</span>
                    <span className="text-cyan-400 font-mono font-bold">{details.linked_accounts_count ?? 0} Accounts</span>
                  </div>
                </div>

                <div className="p-3.5 rounded-xl border border-slate-800 bg-slate-950/60 space-y-1.5">
                  <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400">
                    Primary Contact / Director
                  </div>
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="text-slate-100 font-semibold text-xs">{details.primary_contact}</div>
                      <div className="text-slate-500 font-mono text-[10px]">{details.contact_id}</div>
                    </div>
                    {details.contact_id && (
                      <button
                        onClick={() => navigate(`/person/${details.contact_id}`)}
                        className="px-2.5 py-1 rounded bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-300 font-mono text-[10px] border border-indigo-500/30"
                      >
                        Inspect Dossier →
                      </button>
                    )}
                  </div>
                </div>
              </div>
            )}

            {/* 6. CASE VIEW */}
            {type === 'Case' && (
              <div className="space-y-4">
                <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-3.5 divide-y divide-slate-800/60">
                  <div className="py-2 flex justify-between items-center">
                    <span className="text-slate-400">Case Docket ID:</span>
                    <span className="text-rose-400 font-mono font-bold">{details.id || entityId}</span>
                  </div>
                  <div className="py-2 flex justify-between items-center">
                    <span className="text-slate-400">Status:</span>
                    <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-rose-500/20 text-rose-300 border border-rose-500/30">
                      {details.status}
                    </span>
                  </div>
                  <div className="py-2 flex justify-between items-center">
                    <span className="text-slate-400">Priority Level:</span>
                    <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30">
                      {details.priority}
                    </span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Lead Investigator:</span>
                    <span className="text-slate-200 font-medium">{details.investigator}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Date Opened:</span>
                    <span className="text-slate-300 font-mono">{details.created_date}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Associated Entities:</span>
                    <span className="text-cyan-400 font-mono font-bold">{details.linked_entities_count ?? 0}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Active Intelligence Alerts:</span>
                    <span className="text-red-400 font-mono font-bold">{details.active_alerts_count ?? 0}</span>
                  </div>
                </div>

                {/* Case Synopsis */}
                <div className="p-3.5 rounded-xl border border-slate-800 bg-slate-950/60 space-y-1.5">
                  <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400">
                    Investigative Synopsis
                  </div>
                  <p className="text-slate-300 text-xs leading-relaxed">
                    {details.description || 'Active case docket currently undergoing multi-jurisdictional intelligence review.'}
                  </p>
                </div>
              </div>
            )}

            {/* 7. ACCOUNT VIEW */}
            {type === 'Account' && (
              <div className="space-y-4">
                <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-3.5 divide-y divide-slate-800/60">
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Account Number:</span>
                    <span className="text-cyan-400 font-mono font-bold">{details.account_number}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Financial Institution:</span>
                    <span className="text-slate-200 font-semibold">{details.bank_name}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">IBAN / Wire Code:</span>
                    <span className="text-slate-300 font-mono text-[11px]">{details.iban || 'N/A'}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Currency Ledger:</span>
                    <span className="text-slate-200 font-mono">{details.currency}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Current Balance:</span>
                    <span className="text-emerald-400 font-mono font-bold text-sm">{details.balance}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Beneficial Owner:</span>
                    <span className="text-slate-200 font-medium">{details.owner}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Transactions Logged:</span>
                    <span className="text-cyan-400 font-mono font-bold">{details.transactions_count ?? 0}</span>
                  </div>
                </div>
              </div>
            )}

            {/* 8. EVENT VIEW */}
            {type === 'Event' && (
              <div className="space-y-4">
                <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-3.5 divide-y divide-slate-800/60">
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Incident Event ID:</span>
                    <span className="text-pink-400 font-mono font-bold">{details.id || entityId}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Event Title:</span>
                    <span className="text-slate-100 font-semibold">{details.title}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Timestamp:</span>
                    <span className="text-cyan-400 font-mono">{details.timestamp}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Case Association:</span>
                    <span className="text-rose-400 font-mono">{details.case_id || 'N/A'}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Facility Location:</span>
                    <span className="text-emerald-400 font-mono">{details.location_id || 'N/A'}</span>
                  </div>
                  <div className="py-2 flex justify-between">
                    <span className="text-slate-400">Primary Subject:</span>
                    <span className="text-blue-400 font-mono">{details.primary_person_id || 'N/A'}</span>
                  </div>
                </div>

                <div className="p-3.5 rounded-xl border border-slate-800 bg-slate-950/60 space-y-1.5">
                  <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400">
                    Incident Narrative
                  </div>
                  <p className="text-slate-300 text-xs leading-relaxed">
                    {details.description || 'Field intelligence corroboration logged.'}
                  </p>
                </div>
              </div>
            )}

            {/* Direct Observed Neighbors Subgraph (Available for all entities) */}
            {data?.subgraph?.nodes && data.subgraph.nodes.length > 1 && (
              <div className="p-3.5 rounded-xl border border-slate-800 bg-slate-950/40 space-y-2">
                <div className="flex items-center justify-between text-[10px] font-mono uppercase tracking-wider text-slate-400">
                  <span>Direct 1-Hop Neighbors</span>
                  <span className="text-cyan-400">{data.subgraph.nodes.length - 1} Entities</span>
                </div>
                <div className="flex flex-wrap gap-1.5 max-h-36 overflow-y-auto">
                  {data.subgraph.nodes
                    .filter((n: any) => n.id !== entityId)
                    .map((n: any) => (
                      <span
                        key={n.id}
                        onClick={() => {
                          if (n.id.startsWith('P')) navigate(`/person/${n.id}`);
                          else if (n.id.startsWith('CASE')) navigate(`/cases/${n.id}`);
                        }}
                        className="px-2 py-1 rounded bg-slate-900 hover:bg-slate-800 text-slate-300 font-mono text-[10px] cursor-pointer transition-colors border border-slate-700/80 flex items-center gap-1 hover:border-cyan-500/50"
                      >
                        <span className="w-1.5 h-1.5 rounded-full bg-cyan-400"></span>
                        {n.id} ({n.name ? (n.name.length > 12 ? n.name.slice(0, 10) + '…' : n.name) : n.type})
                      </span>
                    ))}
                </div>
              </div>
            )}
          </>
        )}
      </div>

      {/* Action Footer */}
      <div className="p-4 border-t border-slate-800 bg-slate-950/80">
        {type === 'Person' ? (
          <button
            onClick={() => {
              navigate(`/person/${entityId}`);
              onClose();
            }}
            className="w-full py-2.5 px-4 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-600 hover:from-blue-500 hover:to-cyan-500 text-white font-medium text-xs flex items-center justify-center gap-2 shadow-lg shadow-blue-600/20 transition-all"
          >
            <span>Open Full Person Dossier</span>
            <ExternalLink className="w-4 h-4" />
          </button>
        ) : type === 'Case' ? (
          <button
            onClick={() => {
              navigate(`/cases/${entityId}`);
              onClose();
            }}
            className="w-full py-2.5 px-4 rounded-xl bg-gradient-to-r from-rose-600 to-pink-600 hover:from-rose-500 hover:to-pink-500 text-white font-medium text-xs flex items-center justify-center gap-2 shadow-lg shadow-rose-600/20 transition-all"
          >
            <span>Open Case Docket</span>
            <ExternalLink className="w-4 h-4" />
          </button>
        ) : (
          <button
            onClick={() => {
              navigate(`/timeline?entity=${entityId}`);
              onClose();
            }}
            className="w-full py-2.5 px-4 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 font-medium text-xs flex items-center justify-center gap-2 transition-all border border-slate-700"
          >
            <span>Explore in Timeline Explorer</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        )}
      </div>
    </div>
  );
};

