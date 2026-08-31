import React, { useEffect, useState } from 'react';
import { Project, ProjectDetail } from '../types';
import { fetchProjects, fetchProjectDetail, runScoringPipeline } from '../api/client';
import { Navbar } from '../components/Navbar';
import { RiskQueueTable } from '../components/RiskQueueTable';
import { MapView } from '../components/MapView';
import { AlertDetailModal } from '../components/AlertDetailModal';
import { ShieldAlert, CheckCircle2, Clock, Map, Table } from 'lucide-react';

export const Dashboard: React.FC = () => {
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [selectedProjectId, setSelectedProjectId] = useState<string | null>(null);
  const [selectedProjectDetail, setSelectedProjectDetail] = useState<ProjectDetail | null>(null);

  const [isRefreshing, setIsRefreshing] = useState(false);
  const [activeTab, setActiveTab] = useState<'queue' | 'map'>('queue');

  // Filters
  const [selectedState, setSelectedState] = useState('');
  const [selectedWorkType, setSelectedWorkType] = useState('');
  const [selectedTier, setSelectedTier] = useState('');

  const loadData = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchProjects();
      setProjects(data);
    } catch (err: any) {
      console.error(err);
      setError('Could not connect to CIVIX backend API. Please ensure backend FastAPI server is running on port 8000.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleSelectProject = async (id: string) => {
    setSelectedProjectId(id);
    try {
      const detail = await fetchProjectDetail(id);
      setSelectedProjectDetail(detail);
    } catch (e: any) {
      alert(`Error fetching project details: ${e.message}`);
    }
  };

  const handleRefreshPipeline = async () => {
    setIsRefreshing(true);
    try {
      await runScoringPipeline();
      await loadData();
    } catch (e: any) {
      alert(`Pipeline error: ${e.message}`);
    } finally {
      setIsRefreshing(false);
    }
  };

  const highRiskCount = projects.filter(p => p.latest_risk_tier === 'high').length;
  const mediumRiskCount = projects.filter(p => p.latest_risk_tier === 'medium').length;
  const lowRiskCount = projects.filter(p => p.latest_risk_tier === 'low' || !p.latest_risk_tier).length;

  return (
    <div className="min-h-screen bg-gray-900 text-gray-100 flex flex-col">
      <Navbar
        onRefreshPipeline={handleRefreshPipeline}
        isRefreshing={isRefreshing}
        totalProjects={projects.length}
        highRiskCount={highRiskCount}
      />

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
        {/* Header Banner */}
        <div className="bg-gradient-to-r from-blue-950 via-gray-850 to-gray-900 border border-blue-800/60 p-6 rounded-2xl shadow-xl flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div>
            <h2 className="text-xl font-bold text-white tracking-tight flex items-center gap-2">
              MPLADS Anomaly & Risk Queue
            </h2>
            <p className="text-xs text-gray-300 max-w-2xl mt-1 leading-relaxed">
              CIVIX synthesizes financial expenditure, physical progress milestones, and peer-group baselines to prioritize projects requiring official verification.
            </p>
          </div>

          <div className="flex items-center space-x-2 bg-gray-900 p-1 rounded-xl border border-gray-800">
            <button
              onClick={() => setActiveTab('queue')}
              className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                activeTab === 'queue' ? 'bg-blue-600 text-white shadow-md' : 'text-gray-400 hover:text-white'
              }`}
            >
              <Table className="w-4 h-4" />
              <span>Risk Queue</span>
            </button>
            <button
              onClick={() => setActiveTab('map')}
              className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                activeTab === 'map' ? 'bg-blue-600 text-white shadow-md' : 'text-gray-400 hover:text-white'
              }`}
            >
              <Map className="w-4 h-4" />
              <span>GIS Map View</span>
            </button>
          </div>
        </div>

        {/* Summary Metric Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div className="bg-gray-800 border border-gray-700/80 p-5 rounded-xl flex items-center space-x-4 shadow-sm">
            <div className="p-3 bg-red-950/80 rounded-xl border border-red-800/80 text-red-400">
              <ShieldAlert className="w-6 h-6" />
            </div>
            <div>
              <span className="text-xs text-gray-400 font-medium uppercase tracking-wider">High Risk Queue</span>
              <div className="text-2xl font-bold text-white mt-0.5">{highRiskCount} <span className="text-xs font-normal text-red-400">projects</span></div>
            </div>
          </div>

          <div className="bg-gray-800 border border-gray-700/80 p-5 rounded-xl flex items-center space-x-4 shadow-sm">
            <div className="p-3 bg-amber-950/80 rounded-xl border border-amber-800/80 text-amber-400">
              <Clock className="w-6 h-6" />
            </div>
            <div>
              <span className="text-xs text-gray-400 font-medium uppercase tracking-wider">Medium Risk Monitor</span>
              <div className="text-2xl font-bold text-white mt-0.5">{mediumRiskCount} <span className="text-xs font-normal text-amber-400">projects</span></div>
            </div>
          </div>

          <div className="bg-gray-800 border border-gray-700/80 p-5 rounded-xl flex items-center space-x-4 shadow-sm">
            <div className="p-3 bg-emerald-950/80 rounded-xl border border-emerald-800/80 text-emerald-400">
              <CheckCircle2 className="w-6 h-6" />
            </div>
            <div>
              <span className="text-xs text-gray-400 font-medium uppercase tracking-wider">Low Risk Baseline</span>
              <div className="text-2xl font-bold text-white mt-0.5">{lowRiskCount} <span className="text-xs font-normal text-emerald-400">projects</span></div>
            </div>
          </div>
        </div>

        {/* Content View: Queue Table or GIS Map */}
        {loading ? (
          <div className="py-20 text-center text-gray-400 text-sm animate-pulse">
            Loading CIVIX Risk Queue & Project Evidence...
          </div>
        ) : activeTab === 'queue' ? (
          <RiskQueueTable
            projects={projects}
            onSelectProject={handleSelectProject}
            selectedState={selectedState}
            setSelectedState={setSelectedState}
            selectedWorkType={selectedWorkType}
            setSelectedWorkType={setSelectedWorkType}
            selectedTier={selectedTier}
            setSelectedTier={setSelectedTier}
          />
        ) : (
          <MapView projects={projects} onSelectProject={handleSelectProject} />
        )}
      </main>

      {/* Modal */}
      {selectedProjectId && (
        <AlertDetailModal
          project={selectedProjectDetail}
          onClose={() => {
            setSelectedProjectId(null);
            setSelectedProjectDetail(null);
          }}
          onReviewSubmitted={loadData}
        />
      )}
    </div>
  );
};
