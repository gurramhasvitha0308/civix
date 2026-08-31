import React from 'react';
import { AnomalySignal } from '../types';
import { AlertCircle, Clock, Copy, DollarSign, Activity, AlertTriangle } from 'lucide-react';

interface EvidencePanelProps {
  signals: AnomalySignal[];
  peerGroupStats?: {
    sample_size: number;
    peer_group_level: string;
    low_confidence: boolean;
    avg_cost: number;
    min_cost: number;
    max_cost: number;
  };
}

export const EvidencePanel: React.FC<EvidencePanelProps> = ({ signals, peerGroupStats }) => {
  const getIcon = (type: string) => {
    switch (type) {
      case 'cost':
        return <DollarSign className="w-5 h-5 text-amber-400" />;
      case 'delay':
        return <Clock className="w-5 h-5 text-red-400" />;
      case 'duplicate':
        return <Copy className="w-5 h-5 text-blue-400" />;
      case 'utilization':
        return <Activity className="w-5 h-5 text-purple-400" />;
      default:
        return <AlertCircle className="w-5 h-5 text-gray-400" />;
    }
  };

  const getSignalBadgeColor = (score: number) => {
    if (score >= 0.65) return 'bg-red-900/60 text-red-300 border-red-700';
    if (score >= 0.35) return 'bg-amber-900/60 text-amber-300 border-amber-700';
    return 'bg-emerald-900/60 text-emerald-300 border-emerald-700';
  };

  return (
    <div className="space-y-4">
      {peerGroupStats && (
        <div className="bg-gray-800/80 p-3.5 rounded-lg border border-gray-700 text-xs">
          <div className="flex items-center justify-between mb-1">
            <span className="font-semibold text-gray-300">Peer Group Baseline:</span>
            <span className="text-blue-400 font-medium">{peerGroupStats.peer_group_level}</span>
          </div>
          <div className="grid grid-cols-3 gap-2 text-gray-400 mt-2 pt-2 border-t border-gray-700">
            <div>
              <span className="block text-gray-500">Sample Size</span>
              <span className="font-semibold text-white">{peerGroupStats.sample_size} projects</span>
            </div>
            <div>
              <span className="block text-gray-500">Peer Avg Cost</span>
              <span className="font-semibold text-white">₹{peerGroupStats.avg_cost} Lakhs</span>
            </div>
            <div>
              <span className="block text-gray-500">Confidence</span>
              <span className={`font-semibold ${peerGroupStats.low_confidence ? 'text-amber-400 font-bold' : 'text-emerald-400'}`}>
                {peerGroupStats.low_confidence ? 'Low Confidence (N < 5)' : 'High Statistical Validity'}
              </span>
            </div>
          </div>
        </div>
      )}

      <h4 className="text-sm font-semibold text-gray-200 tracking-wide uppercase">
        Signal Evidence Breakdown
      </h4>

      {signals.length === 0 ? (
        <p className="text-xs text-gray-400 italic">No anomaly signals evaluated yet for this project.</p>
      ) : (
        <div className="space-y-3">
          {signals.map((sig) => {
            const evidence = sig.evidence_json || {};
            const scorePct = Math.round(sig.score * 100);

            return (
              <div key={sig.id || sig.signal_type} className="bg-gray-800 p-4 rounded-xl border border-gray-700/80 shadow-sm">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center space-x-2.5">
                    <div className="p-1.5 bg-gray-900 rounded-lg">
                      {getIcon(sig.signal_type)}
                    </div>
                    <span className="font-bold text-white uppercase text-xs tracking-wider">
                      {sig.signal_type} Detector Signal
                    </span>
                  </div>

                  <div className={`px-2.5 py-0.5 rounded-full text-xs font-semibold border ${getSignalBadgeColor(sig.score)}`}>
                    Score: {scorePct}/100
                  </div>
                </div>

                <p className="text-xs text-gray-300 leading-relaxed font-medium bg-gray-900/60 p-3 rounded-lg border border-gray-700/50 mt-2">
                  {evidence.explanation || `Detector signal score is ${sig.score}`}
                </p>

                {evidence.low_confidence && (
                  <div className="mt-2 text-[11px] text-amber-400 flex items-center gap-1">
                    <AlertTriangle className="w-3.5 h-3.5" />
                    <span>Calculated with low sample confidence fallback to prevent Z-score amplification.</span>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
