import React, { useState, useEffect } from 'react';
import { Upload, Activity, AlertCircle, CheckCircle, Clock } from 'lucide-react';
import { fetchRecords, uploadFile, triggerNavanWebhook } from './api';

// --- Types ---
interface EmissionRecord {
  id: number;
  status: 'PENDING' | 'FLAGGED' | 'APPROVED' | 'LOCKED';
  scope_category: string;
  activity_date: string;
  facility_or_location: string | null;
  normalized_quantity: number | null;
  normalized_unit: string | null;
}

function App() {
  const [records, setRecords] = useState<EmissionRecord[]>([]);
  const [loading, setLoading] = useState(false);

  // Load data on mount
  const loadData = async () => {
    try {
      const data = await fetchRecords();
      setRecords(data);
    } catch (error) {
      console.error("Failed to fetch records", error);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  // --- Handlers ---
  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>, endpoint: string) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setLoading(true);
    try {
      await uploadFile(endpoint, file);
      await loadData(); // Refresh the grid
    } catch (error) {
      alert("Upload failed. Check console.");
      console.error(error);
    } finally {
      setLoading(false);
      // Reset the input so the same file can be selected again if needed
      event.target.value = '';
    }
  };

  const handleSimulateWebhook = async () => {
    setLoading(true);
    const mockPayload = {
      tenant_id: "tenant-4992",
      trips: [
        {
          trip_id: "TRP-88392",
          type: "FLIGHT",
          booking_date: "2026-01-10",
          details: { origin_iata: "SFO", destination_iata: "LHR", cabin_class: "BUSINESS" }
        },
        {
          trip_id: "TRP-88395",
          type: "GROUND",
          booking_date: "2026-02-05",
          details: { provider: "UBER", distance_km: 15.5 }
        }
      ]
    };

    try {
      await triggerNavanWebhook(mockPayload);
      await loadData();
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  // --- UI Helpers ---
  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'FLAGGED':
        return <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-amber-100 text-amber-800"><AlertCircle size={14} /> Review Required</span>;
      case 'APPROVED':
        return <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800"><CheckCircle size={14} /> Approved</span>;
      case 'PENDING':
        return <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800"><Clock size={14} /> Pending</span>;
      default:
        return <span className="px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-800">{status}</span>;
    }
  };

  return (
    <div className="min-h-screen p-8 max-w-7xl mx-auto">
      
      {/* Header */}
      <header className="mb-8 flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <Activity className="text-emerald-600" />
            Breathe ESG Analyst Portal
          </h1>
          <p className="text-gray-500 text-sm mt-1">Ingest, review, and lock emissions data for audit.</p>
        </div>
      </header>

      {/* Ingestion Controls */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
        
        {/* SAP Upload */}
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <h3 className="font-semibold text-gray-800 mb-2">1. SAP Fuel Data</h3>
          <p className="text-xs text-gray-500 mb-4">Upload ALV Grid Export (CSV)</p>
          <label className="cursor-pointer bg-emerald-50 text-emerald-700 px-4 py-2 rounded-md text-sm font-medium border border-emerald-200 hover:bg-emerald-100 transition-colors inline-flex items-center gap-2">
            <Upload size={16} /> Select CSV
            <input type="file" className="hidden" accept=".csv" onChange={(e) => handleFileUpload(e, '/upload/sap/')} disabled={loading} />
          </label>
        </div>

        {/* Utility Upload */}
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <h3 className="font-semibold text-gray-800 mb-2">2. Utility Electricity</h3>
          <p className="text-xs text-gray-500 mb-4">Upload Provider Portal Export (CSV)</p>
          <label className="cursor-pointer bg-emerald-50 text-emerald-700 px-4 py-2 rounded-md text-sm font-medium border border-emerald-200 hover:bg-emerald-100 transition-colors inline-flex items-center gap-2">
            <Upload size={16} /> Select CSV
            <input type="file" className="hidden" accept=".csv" onChange={(e) => handleFileUpload(e, '/upload/utility/')} disabled={loading} />
          </label>
        </div>

        {/* API Webhook Simulation */}
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <h3 className="font-semibold text-gray-800 mb-2">3. Corporate Travel</h3>
          <p className="text-xs text-gray-500 mb-4">Simulate Navan API Webhook (JSON)</p>
          <button 
            onClick={handleSimulateWebhook}
            disabled={loading}
            className="bg-indigo-50 text-indigo-700 px-4 py-2 rounded-md text-sm font-medium border border-indigo-200 hover:bg-indigo-100 transition-colors"
          >
            Trigger API Sync
          </button>
        </div>
      </div>

      {/* Data Grid */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-200 bg-gray-50">
          <h2 className="font-semibold text-gray-800">Normalization & Review Queue</h2>
        </div>
        
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left text-gray-600">
            <thead className="text-xs text-gray-700 uppercase bg-gray-50 border-b">
              <tr>
                <th className="px-6 py-3">Status</th>
                <th className="px-6 py-3">Date</th>
                <th className="px-6 py-3">Scope</th>
                <th className="px-6 py-3">Facility / Context</th>
                <th className="px-6 py-3 text-right">Volume</th>
                <th className="px-6 py-3">Action</th>
              </tr>
            </thead>
            <tbody>
              {records.length === 0 ? (
                <tr>
                  <td colSpan={6} className="px-6 py-8 text-center text-gray-400">
                    No records in the review queue. Upload data to begin.
                  </td>
                </tr>
              ) : (
                records.map((row) => (
                  <tr key={row.id} className="border-b hover:bg-gray-50 transition-colors">
                    <td className="px-6 py-4">{getStatusBadge(row.status)}</td>
                    <td className="px-6 py-4 whitespace-nowrap">{row.activity_date}</td>
                    <td className="px-6 py-4">
                      <span className="bg-gray-100 text-gray-600 px-2 py-1 rounded text-xs">{row.scope_category}</span>
                    </td>
                    <td className="px-6 py-4 font-medium text-gray-900">{row.facility_or_location || '-'}</td>
                    <td className="px-6 py-4 text-right">
                      {row.normalized_quantity ? (
                        <span><span className="font-semibold text-gray-800">{row.normalized_quantity}</span> <span className="text-gray-500 text-xs">{row.normalized_unit}</span></span>
                      ) : (
                        <span className="text-gray-400 italic">Missing</span>
                      )}
                    </td>
                    <td className="px-6 py-4">
                      {row.status === 'FLAGGED' ? (
                        <button className="text-amber-600 hover:text-amber-800 font-medium text-xs underline">Review Issue</button>
                      ) : (
                         <button className="text-emerald-600 hover:text-emerald-800 font-medium text-xs">Approve</button>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

    </div>
  );
}

export default App;