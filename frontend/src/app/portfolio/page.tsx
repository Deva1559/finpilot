"use client";

import { useRef, useState } from "react";
import { Upload, Briefcase, AlertCircle, TrendingUp, PieChart as PieChartIcon } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip as RechartsTooltip } from 'recharts';
import { apiUpload } from "@/lib/api";

interface PortfolioAnalysis {
  allocation: { name: string; value: number }[];
  diversification: string;
  concentration_risk: string;
  ai_suggestion: string;
}

const COLORS = ['#6366f1', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];

export default function PortfolioDashboard() {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [analysis, setAnalysis] = useState<PortfolioAnalysis | null>(null);

  const handleFileSelected = async (file: File) => {
    setLoading(true);
    setError(null);
    try {
      const formData = new FormData();
      formData.append("file", file);
      const data = await apiUpload<{ analysis: PortfolioAnalysis }>("/portfolio/analyze", formData);
      setAnalysis(data.analysis);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to analyze portfolio.");
    }
    setLoading(false);
  };

  const allocation = analysis?.allocation ?? [];

  return (
    <div className="min-h-screen bg-neutral-950 text-neutral-50 p-4 md:p-8">
      <div className="max-w-7xl mx-auto space-y-8">

        <div className="flex flex-col md:flex-row gap-4 items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold tracking-tight">Portfolio Analyzer</h1>
            <p className="text-neutral-400 text-sm">Upload your portfolio CSV (columns: Ticker, Quantity) to get AI-driven risk insights.</p>
          </div>
          <input
            ref={fileInputRef}
            type="file"
            accept=".csv"
            className="hidden"
            onChange={(e) => e.target.files?.[0] && handleFileSelected(e.target.files[0])}
          />
          <Button
            className="bg-indigo-600 hover:bg-indigo-700"
            onClick={() => fileInputRef.current?.click()}
            disabled={loading}
          >
            <Upload className="h-4 w-4 mr-2" /> {loading ? "Analyzing..." : "Upload CSV"}
          </Button>
        </div>

        {error && (
          <div className="bg-red-950/50 border border-red-800 text-red-300 text-sm rounded-lg p-3">{error}</div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <Card className="col-span-1 md:col-span-2 bg-neutral-900/50 border-neutral-800">
            <CardHeader>
              <CardTitle className="text-xl flex items-center gap-2">
                <PieChartIcon className="h-5 w-5 text-indigo-400" /> Sector Allocation
              </CardTitle>
              <CardDescription>
                {analysis ? analysis.diversification : "Upload a CSV to see your AI-generated sector breakdown."}
              </CardDescription>
            </CardHeader>
            <CardContent className="h-[300px] flex items-center justify-center">
              {allocation.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={allocation}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={100}
                      paddingAngle={5}
                      dataKey="value"
                      stroke="none"
                    >
                      {allocation.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <RechartsTooltip
                      contentStyle={{ backgroundColor: '#171717', border: '1px solid #262626', borderRadius: '8px' }}
                      itemStyle={{ color: '#e5e5e5' }}
                    />
                  </PieChart>
                </ResponsiveContainer>
              ) : (
                <div className="text-neutral-500 text-sm flex flex-col items-center gap-2">
                  <Briefcase className="h-8 w-8" />
                  No portfolio uploaded yet.
                </div>
              )}
            </CardContent>
          </Card>

          <Card className="bg-neutral-900/50 border-neutral-800 flex flex-col justify-between">
            <CardHeader>
              <CardTitle className="text-lg flex items-center gap-2">
                <AlertCircle className="h-5 w-5 text-amber-400" /> Risk Assessment
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="p-4 rounded-lg bg-neutral-950 border border-neutral-800">
                  <h4 className="text-emerald-400 font-semibold mb-1 text-sm">Diversification</h4>
                  <p className="text-neutral-400 text-xs">{analysis?.diversification ?? "—"}</p>
                </div>
                <div className="p-4 rounded-lg bg-neutral-950 border border-neutral-800">
                  <h4 className="text-amber-400 font-semibold mb-1 text-sm">Concentration Risk</h4>
                  <p className="text-neutral-400 text-xs">{analysis?.concentration_risk ?? "—"}</p>
                </div>
                <div className="p-4 rounded-lg bg-neutral-950 border border-neutral-800">
                  <h4 className="text-indigo-400 font-semibold mb-1 text-sm flex items-center gap-1">
                    <TrendingUp className="h-3 w-3" /> AI Suggestion
                  </h4>
                  <p className="text-neutral-400 text-xs">{analysis?.ai_suggestion ?? "—"}</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

      </div>
    </div>
  );
}
