import React, { useState } from 'react';
import api from '../services/api';
import { 
  Upload, Flame, Info, CheckCircle, HelpCircle, 
  AlertTriangle, RefreshCw, Sparkles 
} from 'lucide-react';

const DiseaseDetection: React.FC = () => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [report, setReport] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      const file = e.target.files[0];
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      setReport(null);
      setError('');
    }
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) {
      setError('Please select an image file to upload.');
      return;
    }

    setLoading(true);
    setError('');
    setReport(null);

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      // Submits as multipart form data
      const res = await api.post('/api/disease/detect', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });
      setReport(res.data);
    } catch (err: any) {
      setError(
        err.response?.data?.detail || 'Disease detection failed. Try another image.'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Title */}
      <div>
        <h1 className="text-3xl font-extrabold text-white tracking-wide">Leaf Disease Diagnostics</h1>
        <p className="text-sm text-slate-400 mt-0.5">Upload leaf image photographs to scan and isolate necrotic infection patches</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 items-start">
        {/* Upload Panel */}
        <div className="glass-panel rounded-2xl p-6 border border-white/5 space-y-4">
          <h2 className="text-lg font-bold text-white mb-2 flex items-center space-x-2">
            <Upload size={18} className="text-agri-green" />
            <span>Upload Leaf Photograph</span>
          </h2>

          <form onSubmit={handleUpload} className="space-y-5">
            {/* File Dropzone */}
            <div className="relative border-2 border-dashed border-white/10 hover:border-agri-green/30 rounded-xl p-8 text-center transition duration-300 bg-slate-900/30">
              <input
                type="file"
                accept="image/*"
                onChange={handleFileChange}
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
              />
              <div className="flex flex-col items-center space-y-3">
                <div className="w-12 h-12 rounded-full bg-white/5 border border-white/10 flex items-center justify-center text-slate-400">
                  <Upload size={22} />
                </div>
                <div>
                  <p className="text-sm font-semibold text-slate-200">
                    {selectedFile ? selectedFile.name : 'Drag & drop image file'}
                  </p>
                  <p className="text-xs text-slate-400 mt-1">Supports JPG, PNG, WEBP formats</p>
                </div>
              </div>
            </div>

            {/* Preview image */}
            {previewUrl && (
              <div className="rounded-xl overflow-hidden border border-white/10 relative max-h-72 bg-slate-950 flex justify-center">
                <img 
                  src={previewUrl} 
                  alt="Leaf upload preview" 
                  className="max-h-72 object-contain"
                />
              </div>
            )}

            <button
              type="submit"
              disabled={loading || !selectedFile}
              className="w-full py-3 px-4 rounded-xl bg-gradient-to-r from-agri-green to-teal-500 hover:from-teal-400 hover:to-agri-green text-slate-950 font-bold tracking-wide transition duration-300 flex items-center justify-center space-x-2 shadow-lg disabled:opacity-50"
            >
              {loading ? (
                <>
                  <RefreshCw className="animate-spin" size={18} />
                  <span>Analyzing Spots Patterns...</span>
                </>
              ) : (
                <>
                  <Sparkles size={18} />
                  <span>Run Disease Diagnostic</span>
                </>
              )}
            </button>
          </form>
        </div>

        {/* Results / Audit Reports */}
        <div className="glass-panel rounded-2xl p-6 border border-white/5 min-h-[400px] flex flex-col justify-between">
          {report ? (
            <div className="space-y-6">
              <div className="flex justify-between items-center pb-4 border-b border-white/5">
                <div>
                  <h3 className="text-xl font-bold text-white">{report.disease_name}</h3>
                  <p className="text-xs text-slate-400 mt-0.5">Identified confidence: {report.confidence}%</p>
                </div>
                <span className={`px-3 py-1 rounded-full text-xs font-bold ${
                  report.disease_name.includes('Healthy') 
                    ? 'bg-emerald-500/20 text-emerald-400' 
                    : 'bg-rose-500/20 text-rose-400 animate-pulse'
                }`}>
                  {report.disease_name.includes('Healthy') ? 'Leaf Safe' : 'Alert: Infected'}
                </span>
              </div>

              {/* Render Backend-Analyzed Image (which already has Bounding Boxes overlayed!) */}
              <div className="rounded-xl overflow-hidden border border-white/10 relative max-h-72 bg-slate-950 flex justify-center">
                <img 
                  src={`http://localhost:8000${report.analyzed_image_url}`} 
                  alt="Diagnostic leaf spots outline" 
                  className="max-h-72 object-contain"
                />
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="p-4 rounded-xl bg-slate-900/60 border border-white/5 space-y-1">
                  <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Infection Severity</span>
                  <div className="text-lg font-bold text-white">{report.severity}</div>
                  <p className="text-xs text-slate-400">Total spot area relative to healthy leaf area surface.</p>
                </div>

                <div className="p-4 rounded-xl bg-slate-900/60 border border-white/5 space-y-1">
                  <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Risk Level</span>
                  <div className="text-lg font-bold text-white flex items-center space-x-1.5">
                    <span className={`w-2.5 h-2.5 rounded-full ${
                      report.risk_level === 'High' ? 'bg-rose-500 animate-ping' :
                      report.risk_level === 'Medium' ? 'bg-amber-400' : 'bg-emerald-400'
                    }`} />
                    <span>{report.risk_level} Risk</span>
                  </div>
                  <p className="text-xs text-slate-400">Threat multiplier index on surrounding crops.</p>
                </div>
              </div>

              {/* Treatments Panel */}
              <div className="p-4 rounded-xl bg-slate-900/60 border border-white/5 space-y-2">
                <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Recommended Remedies</span>
                <div className="text-sm text-slate-300 whitespace-pre-line leading-relaxed">
                  {report.treatment}
                </div>
              </div>
            </div>
          ) : (
            <div className="m-auto text-center space-y-3">
              <div className="w-16 h-16 rounded-full bg-white/5 border border-white/10 flex items-center justify-center mx-auto text-slate-400">
                <Flame size={28} />
              </div>
              <div>
                <h3 className="text-white font-bold">Awaiting Diagnostic Image</h3>
                <p className="text-xs text-slate-400 mt-0.5">Please upload leaf picture files to locate spots parameters.</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default DiseaseDetection;
