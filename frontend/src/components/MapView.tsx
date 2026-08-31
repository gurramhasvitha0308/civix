import React, { useState } from 'react';
import { Project } from '../types';
import { MapPin, Navigation, Info, ExternalLink } from 'lucide-react';

interface MapViewProps {
  projects: Project[];
  onSelectProject: (projectId: string) => void;
}

export const MapView: React.FC<MapViewProps> = ({ projects, onSelectProject }) => {
  const [selectedStateFilter, setSelectedStateFilter] = useState<string>('All');

  // Filter projects with valid lat/long
  const mappedProjects = projects.filter(p => p.latitude && p.longitude);
  const states = Array.from(new Set(mappedProjects.map(p => p.state)));

  const displayProjects = selectedStateFilter === 'All'
    ? mappedProjects
    : mappedProjects.filter(p => p.state === selectedStateFilter);

  // Calculate lat/long bounds for dynamic canvas positioning
  const lats = displayProjects.map(p => p.latitude!);
  const lons = displayProjects.map(p => p.longitude!);

  const minLat = lats.length ? Math.min(...lats) : 8.0;
  const maxLat = lats.length ? Math.max(...lats) : 32.0;
  const minLon = lons.length ? Math.min(...lons) : 68.0;
  const maxLon = lons.length ? Math.max(...lons) : 88.0;

  // Project map coords to 0-100% SVG view box
  const getXY = (lat: number, lon: number) => {
    const x = ((lon - minLon) / max(0.01, maxLon - minLon)) * 85 + 7.5;
    // Invert Y for SVG coordinates
    const y = 92.5 - (((lat - minLat) / max(0.01, maxLat - minLat)) * 85);
    return { x, y };
  };

  function max(a: number, b: number) {
    return a > b ? a : b;
  }

  const getMarkerColor = (tier?: string) => {
    switch (tier) {
      case 'high':
        return '#ef4444'; // Red-500
      case 'medium':
        return '#f59e0b'; // Amber-500
      default:
        return '#10b981'; // Emerald-500
    }
  };

  return (
    <div className="bg-gray-800 border border-gray-700 rounded-xl shadow-lg p-5 space-y-4">
      <div className="flex items-center justify-between flex-wrap gap-4 border-b border-gray-700 pb-3">
        <div className="flex items-center space-x-2">
          <div className="p-2 bg-blue-900/60 rounded-lg border border-blue-700/80">
            <Navigation className="w-5 h-5 text-blue-400" />
          </div>
          <div>
            <h3 className="text-base font-bold text-white flex items-center gap-2">
              GIS Spatial Risk Map
              <span className="text-[11px] font-semibold text-gray-400 bg-gray-900 px-2 py-0.5 rounded border border-gray-700">
                {displayProjects.length} Geolocated Works
              </span>
            </h3>
            <p className="text-xs text-gray-400">Interactive spatial distribution colored by risk tier</p>
          </div>
        </div>

        {/* Legend & Filter */}
        <div className="flex items-center space-x-4 text-xs">
          <div className="flex items-center space-x-3 bg-gray-900 px-3 py-1.5 rounded-lg border border-gray-700">
            <div className="flex items-center space-x-1">
              <span className="w-3 h-3 rounded-full bg-red-500 inline-block" />
              <span className="text-gray-300">High Risk</span>
            </div>
            <div className="flex items-center space-x-1">
              <span className="w-3 h-3 rounded-full bg-amber-500 inline-block" />
              <span className="text-gray-300">Medium</span>
            </div>
            <div className="flex items-center space-x-1">
              <span className="w-3 h-3 rounded-full bg-emerald-500 inline-block" />
              <span className="text-gray-300">Low</span>
            </div>
          </div>

          <select
            value={selectedStateFilter}
            onChange={(e) => setSelectedStateFilter(e.target.value)}
            className="bg-gray-900 border border-gray-700 text-gray-200 py-1.5 px-3 rounded-lg focus:outline-none focus:border-blue-500"
          >
            <option value="All">All States (Spatial View)</option>
            {states.map(s => <option key={s} value={s}>{s}</option>)}
          </select>
        </div>
      </div>

      {/* SVG Canvas Spatial Map */}
      <div className="relative w-full h-96 bg-gray-950 rounded-xl border border-gray-800 overflow-hidden">
        <svg className="w-full h-full" viewBox="0 0 100 100" preserveAspectRatio="none">
          {/* Subtle Grid Lines */}
          <line x1="0" y1="25" x2="100" y2="25" stroke="#1f2937" strokeWidth="0.3" strokeDasharray="1,1" />
          <line x1="0" y1="50" x2="100" y2="50" stroke="#1f2937" strokeWidth="0.3" strokeDasharray="1,1" />
          <line x1="0" y1="75" x2="100" y2="75" stroke="#1f2937" strokeWidth="0.3" strokeDasharray="1,1" />
          <line x1="25" y1="0" x2="25" y2="100" stroke="#1f2937" strokeWidth="0.3" strokeDasharray="1,1" />
          <line x1="50" y1="0" x2="50" y2="100" stroke="#1f2937" strokeWidth="0.3" strokeDasharray="1,1" />
          <line x1="75" y1="0" x2="75" y2="100" stroke="#1f2937" strokeWidth="0.3" strokeDasharray="1,1" />

          {/* Project Markers */}
          {displayProjects.map((p) => {
            const { x, y } = getXY(p.latitude!, p.longitude!);
            const color = getMarkerColor(p.latest_risk_tier);
            const isHigh = p.latest_risk_tier === 'high';

            return (
              <g key={p.id} className="cursor-pointer group" onClick={() => onSelectProject(p.id)}>
                {isHigh && (
                  <circle cx={x} cy={y} r="3" fill={color} opacity="0.35">
                    <animate attributeName="r" values="2;5;2" dur="2s" repeatCount="indefinite" />
                    <animate attributeName="opacity" values="0.6;0.1;0.6" dur="2s" repeatCount="indefinite" />
                  </circle>
                )}
                <circle
                  cx={x}
                  cy={y}
                  r="1.8"
                  fill={color}
                  stroke="#111827"
                  strokeWidth="0.5"
                  className="transition-transform transform group-hover:scale-150"
                />
              </g>
            );
          })}
        </svg>

        {/* Floating Quick Summary overlay */}
        <div className="absolute bottom-3 left-3 bg-gray-900/90 backdrop-blur-xs border border-gray-800 p-2.5 rounded-lg text-[11px] text-gray-300 space-y-1">
          <div className="flex items-center space-x-1 font-semibold text-white">
            <Info className="w-3.5 h-3.5 text-blue-400" />
            <span>Map Coordinates Extents</span>
          </div>
          <p className="text-gray-400">
            Lat: {minLat.toFixed(2)}° to {maxLat.toFixed(2)}° | Lon: {minLon.toFixed(2)}° to {maxLon.toFixed(2)}°
          </p>
        </div>
      </div>
    </div>
  );
};
