import React from 'react';
import { Shield, AlertTriangle, RefreshCw, CheckCircle2 } from 'lucide-react';

interface NavbarProps {
  onRefreshPipeline: () => void;
  isRefreshing: boolean;
  totalProjects: number;
  highRiskCount: number;
}

export const Navbar: React.FC<NavbarProps> = ({
  onRefreshPipeline,
  isRefreshing,
  totalProjects,
  highRiskCount
}) => {
  return (
    <header className="bg-gray-800 border-b border-gray-700 sticky top-0 z-40">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3 flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-blue-600 rounded-lg shadow-md">
            <Shield className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-white flex items-center gap-2">
              CIVIX
              <span className="text-xs uppercase tracking-wider px-2 py-0.5 rounded bg-blue-900/60 text-blue-300 font-semibold border border-blue-700">
                MPLADS Decision Support
              </span>
            </h1>
            <p className="text-xs text-gray-400">Government Project Risk Queue & Analytical Monitoring</p>
          </div>
        </div>

        <div className="flex items-center space-x-6">
          <div className="flex items-center space-x-4 bg-gray-900/80 px-4 py-1.5 rounded-lg border border-gray-700 text-sm">
            <div>
              <span className="text-gray-400 block text-xs">Monitored Works</span>
              <span className="font-semibold text-white">{totalProjects}</span>
            </div>
            <div className="h-6 w-px bg-gray-700" />
            <div>
              <span className="text-gray-400 block text-xs">Flagged High Risk</span>
              <span className="font-bold text-red-400 flex items-center gap-1">
                <AlertTriangle className="w-3.5 h-3.5 inline" /> {highRiskCount}
              </span>
            </div>
          </div>

          <button
            onClick={onRefreshPipeline}
            disabled={isRefreshing}
            className="flex items-center space-x-2 px-3 py-1.5 bg-gray-700 hover:bg-gray-600 disabled:opacity-50 text-white rounded-md text-sm font-medium transition-colors border border-gray-600"
          >
            <RefreshCw className={`w-4 h-4 ${isRefreshing ? 'animate-spin text-blue-400' : ''}`} />
            <span>{isRefreshing ? 'Scoring...' : 'Re-Run Pipeline'}</span>
          </button>

          <div className="flex items-center space-x-2 text-xs bg-emerald-950/60 border border-emerald-800/80 px-3 py-1.5 rounded-md text-emerald-300">
            <CheckCircle2 className="w-4 h-4 text-emerald-400" />
            <span>Official Decision-Support Mode</span>
          </div>
        </div>
      </div>
    </header>
  );
};
