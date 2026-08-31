import React, { useState } from 'react';
import { Project } from '../types';
import { ChevronDown, ChevronUp, ExternalLink, Filter, Search } from 'lucide-react';

interface RiskQueueTableProps {
  projects: Project[];
  onSelectProject: (projectId: string) => void;
  selectedState: string;
  setSelectedState: (val: string) => void;
  selectedWorkType: string;
  setSelectedWorkType: (val: string) => void;
  selectedTier: string;
  setSelectedTier: (val: string) => void;
}

export const RiskQueueTable: React.FC<RiskQueueTableProps> = ({
  projects,
  onSelectProject,
  selectedState,
  setSelectedState,
  selectedWorkType,
  setSelectedWorkType,
  selectedTier,
  setSelectedTier
}) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [sortAsc, setSortAsc] = useState(false);

  const states = Array.from(new Set(projects.map(p => p.state))).filter(Boolean);
  const workTypes = Array.from(new Set(projects.map(p => p.work_type))).filter(Boolean);

  const filteredProjects = projects.filter(p => {
    const matchesSearch = 
      p.id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      p.district.toLowerCase().includes(searchTerm.toLowerCase()) ||
      p.description.toLowerCase().includes(searchTerm.toLowerCase()) ||
      p.mp_name.toLowerCase().includes(searchTerm.toLowerCase());

    const matchesState = !selectedState || p.state === selectedState;
    const matchesWork = !selectedWorkType || p.work_type === selectedWorkType;
    const matchesTier = !selectedTier || p.latest_risk_tier === selectedTier;

    return matchesSearch && matchesState && matchesWork && matchesTier;
  }).sort((a, b) => {
    const sA = a.latest_risk_score || 0;
    const sB = b.latest_risk_score || 0;
    return sortAsc ? sA - sB : sB - sA;
  });

  const getTierBadge = (tier?: string) => {
    switch (tier) {
      case 'high':
        return <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-red-950 text-red-300 border border-red-800">HIGH</span>;
      case 'medium':
        return <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-950 text-amber-300 border border-amber-800">MEDIUM</span>;
      default:
        return <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-950 text-emerald-300 border border-emerald-800">LOW</span>;
    }
  };

  return (
    <div className="bg-gray-800 border border-gray-700 rounded-xl shadow-lg overflow-hidden">
      {/* Filters Header */}
      <div className="p-4 border-b border-gray-700 bg-gray-850 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center space-x-2 flex-1 min-w-[240px]">
          <div className="relative w-full">
            <Search className="w-4 h-4 absolute left-3 top-2.5 text-gray-400" />
            <input
              type="text"
              placeholder="Search by ID, District, MP, or Keywords..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full bg-gray-900 border border-gray-700 text-xs text-white pl-9 pr-4 py-2 rounded-lg focus:outline-none focus:border-blue-500"
            />
          </div>
        </div>

        {/* Filter Dropdowns */}
        <div className="flex items-center space-x-3 text-xs">
          <div className="flex items-center space-x-1 text-gray-400 font-medium">
            <Filter className="w-3.5 h-3.5" />
            <span>Filters:</span>
          </div>

          <select
            value={selectedState}
            onChange={(e) => setSelectedState(e.target.value)}
            className="bg-gray-900 border border-gray-700 text-gray-200 py-1.5 px-3 rounded-lg focus:outline-none focus:border-blue-500"
          >
            <option value="">All States</option>
            {states.map(s => <option key={s} value={s}>{s}</option>)}
          </select>

          <select
            value={selectedWorkType}
            onChange={(e) => setSelectedWorkType(e.target.value)}
            className="bg-gray-900 border border-gray-700 text-gray-200 py-1.5 px-3 rounded-lg focus:outline-none focus:border-blue-500"
          >
            <option value="">All Work Types</option>
            {workTypes.map(w => <option key={w} value={w}>{w}</option>)}
          </select>

          <select
            value={selectedTier}
            onChange={(e) => setSelectedTier(e.target.value)}
            className="bg-gray-900 border border-gray-700 text-gray-200 py-1.5 px-3 rounded-lg focus:outline-none focus:border-blue-500 font-semibold"
          >
            <option value="">All Risk Tiers</option>
            <option value="high" className="text-red-400 font-bold">High Risk Only</option>
            <option value="medium" className="text-amber-400">Medium Risk</option>
            <option value="low" className="text-emerald-400">Low Risk</option>
          </select>
        </div>
      </div>

      {/* Table */}
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs text-gray-300">
          <thead className="bg-gray-900/90 uppercase tracking-wider text-gray-400 text-[11px] border-b border-gray-700 font-semibold">
            <tr>
              <th className="py-3 px-4">Project ID</th>
              <th className="py-3 px-4">Work Type</th>
              <th className="py-3 px-4">Location</th>
              <th className="py-3 px-4 text-right">Sanctioned Cost</th>
              <th className="py-3 px-4 text-center cursor-pointer select-none" onClick={() => setSortAsc(!sortAsc)}>
                <div className="flex items-center justify-center space-x-1">
                  <span>Risk Score</span>
                  {sortAsc ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5 text-blue-400" />}
                </div>
              </th>
              <th className="py-3 px-4 text-center">Risk Tier</th>
              <th className="py-3 px-4 text-center">Status</th>
              <th className="py-3 px-4 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-700/60">
            {filteredProjects.length === 0 ? (
              <tr>
                <td colSpan={8} className="py-8 text-center text-gray-400 text-xs">
                  No projects matching active filters.
                </td>
              </tr>
            ) : (
              filteredProjects.map((p) => (
                <tr key={p.id} className="hover:bg-gray-750 transition-colors">
                  <td className="py-3 px-4 font-mono font-bold text-white">
                    {p.id}
                  </td>
                  <td className="py-3 px-4 font-medium text-gray-200">
                    {p.work_type}
                  </td>
                  <td className="py-3 px-4">
                    <span className="text-gray-200 block font-medium">{p.district}</span>
                    <span className="text-gray-400 text-[11px]">{p.state}</span>
                  </td>
                  <td className="py-3 px-4 text-right font-mono font-semibold text-white">
                    ₹{p.sanctioned_cost}L
                  </td>
                  <td className="py-3 px-4 text-center">
                    <div className="inline-flex items-center space-x-2">
                      <div className="w-16 bg-gray-900 h-2 rounded-full overflow-hidden border border-gray-700">
                        <div
                          className={`h-full ${
                            (p.latest_risk_score || 0) >= 0.65 ? 'bg-red-500' :
                            (p.latest_risk_score || 0) >= 0.35 ? 'bg-amber-500' : 'bg-emerald-500'
                          }`}
                          style={{ width: `${Math.round((p.latest_risk_score || 0) * 100)}%` }}
                        />
                      </div>
                      <span className="font-mono font-bold text-white text-xs">
                        {Math.round((p.latest_risk_score || 0) * 100)}
                      </span>
                    </div>
                  </td>
                  <td className="py-3 px-4 text-center">
                    {getTierBadge(p.latest_risk_tier)}
                  </td>
                  <td className="py-3 px-4 text-center">
                    <span className="capitalize text-gray-300 font-medium px-2 py-0.5 bg-gray-900 rounded border border-gray-700">
                      {p.status.replace('_', ' ')}
                    </span>
                  </td>
                  <td className="py-3 px-4 text-right">
                    <button
                      onClick={() => onSelectProject(p.id)}
                      className="inline-flex items-center space-x-1 px-3 py-1.5 bg-blue-600 hover:bg-blue-500 text-white rounded-md text-xs font-semibold shadow-xs transition-colors"
                    >
                      <span>Review Evidence</span>
                      <ExternalLink className="w-3.5 h-3.5" />
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};
