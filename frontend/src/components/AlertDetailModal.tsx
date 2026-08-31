import React, { useState } from 'react';
import { ProjectDetail } from '../types';
import { EvidencePanel } from './EvidencePanel';
import { X, CheckCircle, AlertOctagon, XCircle, Send } from 'lucide-react';
import { submitReviewAction } from '../api/client';

interface AlertDetailModalProps {
  project: ProjectDetail | null;
  onClose: () => void;
  onReviewSubmitted: () => void;
}

export const AlertDetailModal: React.FC<AlertDetailModalProps> = ({
  project,
  onClose,
  onReviewSubmitted
}) => {
  if (!project) return null;

  const [notes, setNotes] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  const handleAction = async (action: 'verified' | 'escalated' | 'dismissed') => {
    setIsSubmitting(true);
    setSuccessMsg(null);
    try {
      await submitReviewAction(project.id, {
        official_id: 'OFFICIAL-DEMO-01',
        action,
        notes: notes.trim() || undefined
      });
      setSuccessMsg(`Action '${action.toUpperCase()}' recorded successfully.`);
      setTimeout(() => {
        onReviewSubmitted();
        onClose();
      }, 1200);
    } catch (e: any) {
      alert(`Error submitting review action: ${e.message}`);
    } finally {
      setIsSubmitting(false);
    }
  };

  const getTierColor = (tier?: string) => {
    switch (tier) {
      case 'high':
        return 'bg-red-500/20 text-red-300 border-red-500/50';
      case 'medium':
        return 'bg-amber-500/20 text-amber-300 border-amber-500/50';
      default:
        return 'bg-emerald-500/20 text-emerald-300 border-emerald-500/50';
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-xs p-4 overflow-y-auto">
      <div className="bg-gray-900 border border-gray-700 rounded-2xl max-w-4xl w-full max-h-[90vh] flex flex-col shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="px-6 py-4 border-b border-gray-800 flex items-center justify-between bg-gray-850">
          <div>
            <div className="flex items-center space-x-3">
              <span className="text-xs font-mono bg-gray-800 text-gray-300 px-2 py-0.5 rounded border border-gray-700">
                {project.id}
              </span>
              <span className={`px-2.5 py-0.5 rounded-full text-xs font-bold uppercase border ${getTierColor(project.latest_risk_tier)}`}>
                Risk Tier: {project.latest_risk_tier || 'low'}
              </span>
              <span className="text-xs text-gray-400">Score: {Math.round((project.latest_risk_score || 0) * 100)}/100</span>
            </div>
            <h3 className="text-lg font-bold text-white mt-1">
              {project.work_type} — {project.district}, {project.state}
            </h3>
          </div>

          <button
            onClick={onClose}
            className="p-1 text-gray-400 hover:text-white rounded-lg hover:bg-gray-800 transition-colors"
          >
            <X className="w-6 h-6" />
          </button>
        </div>

        {/* Content Body */}
        <div className="p-6 overflow-y-auto space-y-6 flex-1 text-sm">
          {/* Metadata Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 bg-gray-800/60 p-4 rounded-xl border border-gray-800 text-xs">
            <div>
              <span className="text-gray-400 block">Sanctioned Cost</span>
              <span className="font-bold text-white text-base">₹{project.sanctioned_cost} Lakhs</span>
            </div>
            <div>
              <span className="text-gray-400 block">MP Name</span>
              <span className="font-semibold text-gray-200">{project.mp_name}</span>
            </div>
            <div>
              <span className="text-gray-400 block">Sanction Date</span>
              <span className="font-semibold text-gray-200">{project.sanction_date}</span>
            </div>
            <div>
              <span className="text-gray-400 block">Implementing Agency</span>
              <span className="font-semibold text-gray-200">{project.implementing_agency}</span>
            </div>
          </div>

          <div>
            <span className="text-xs font-semibold text-gray-400 uppercase tracking-wider block mb-1">Work Description</span>
            <p className="text-gray-300 bg-gray-950/80 p-3 rounded-lg border border-gray-800 text-xs leading-relaxed">
              {project.description}
            </p>
          </div>

          {/* Evidence Panel */}
          <EvidencePanel signals={project.signals} peerGroupStats={project.peer_group_stats} />

          {/* Official Action Form */}
          <div className="border-t border-gray-800 pt-5 space-y-3">
            <h4 className="text-xs font-semibold text-gray-200 uppercase tracking-wider">
              Official Decision-Support Action Form
            </h4>

            {successMsg && (
              <div className="p-3 bg-emerald-950 border border-emerald-700 text-emerald-300 rounded-lg text-xs font-semibold">
                {successMsg}
              </div>
            )}

            <textarea
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Enter official investigation notes or rationale for verification/dismissal..."
              rows={2}
              className="w-full bg-gray-950 border border-gray-700 rounded-lg p-3 text-xs text-white placeholder-gray-500 focus:outline-none focus:border-blue-500"
            />

            <div className="flex items-center justify-end space-x-3">
              <button
                disabled={isSubmitting}
                onClick={() => handleAction('dismissed')}
                className="flex items-center space-x-1.5 px-4 py-2 bg-gray-800 hover:bg-gray-700 text-gray-300 rounded-lg text-xs font-medium border border-gray-700 transition-colors"
              >
                <XCircle className="w-4 h-4 text-gray-400" />
                <span>Dismiss Alert</span>
              </button>

              <button
                disabled={isSubmitting}
                onClick={() => handleAction('verified')}
                className="flex items-center space-x-1.5 px-4 py-2 bg-emerald-700 hover:bg-emerald-600 text-white rounded-lg text-xs font-medium transition-colors"
              >
                <CheckCircle className="w-4 h-4 text-white" />
                <span>Verify Clean</span>
              </button>

              <button
                disabled={isSubmitting}
                onClick={() => handleAction('escalated')}
                className="flex items-center space-x-1.5 px-4 py-2 bg-red-700 hover:bg-red-600 text-white rounded-lg text-xs font-medium transition-colors shadow-md"
              >
                <AlertOctagon className="w-4 h-4 text-white" />
                <span>Escalate for Inspection</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
