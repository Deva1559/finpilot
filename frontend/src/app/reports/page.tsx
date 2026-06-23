"use client";

import { useRef, useState } from "react";
import { Upload, TrendingUp, ShieldAlert, Sparkles, Lightbulb } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

interface ReportSummary {
  executive_summary: string;
  key_highlights: string[];
  risks: string[];
  opportunities: string[];
  financial_health_score: number;
}

export default function ReportsDashboard() {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [ticker, setTicker] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [summary, setSummary] = useState<ReportSummary | null>(null);

  const handleProcess = async () => {
    if (!selectedFile || !ticker) {
      setError("Enter a ticker and select a PDF file first.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const formData = new FormData();
      formData.append("ticker", ticker.toUpperCase());
      formData.append("file", selectedFile);
      const apiBase = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";
      const res = await fetch(`${apiBase}/reports/upload-report`, { method: "POST", body: formData });
      if (!res.ok) throw new Error(await res.text());
      const data = await res.json();
      setSummary(data.summary);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to process report.");
    }
    setLoading(false);
  };

  return (
    <div className="min-h-screen bg-neutral-950 text-neutral-50 p-4 md:p-8">
      <div className="max-w-7xl mx-auto space-y-8">

        <div className="flex flex-col md:flex-row gap-4 items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold tracking-tight">Report Analyzer</h1>
            <p className="text-neutral-400 text-sm">Upload 10-K or Annual Reports for deep RAG-based analysis.</p>
          </div>
        </div>

        {error && (
          <div className="bg-red-950/50 border border-red-800 text-red-300 text-sm rounded-lg p-3">{error}</div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">

          <Card className="col-span-1 bg-neutral-900/50 border-neutral-800">
            <CardHeader>
              <CardTitle className="text-xl">Upload Document</CardTitle>
              <CardDescription>Support for PDF up to 50MB</CardDescription>
            </CardHeader>
            <CardContent>
              <input
                type="text"
                value={ticker}
                onChange={(e) => setTicker(e.target.value.toUpperCase())}
                placeholder="Ticker (e.g. INFY)"
                className="w-full bg-neutral-950 border border-neutral-800 rounded-lg py-2 px-3 mb-4 text-white text-sm focus:outline-none focus:border-indigo-500"
              />
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf"
                className="hidden"
                onChange={(e) => setSelectedFile(e.target.files?.[0] ?? null)}
              />
              <div
                onClick={() => fileInputRef.current?.click()}
                className="border-2 border-dashed border-neutral-700 rounded-xl p-8 flex flex-col items-center justify-center text-center hover:border-indigo-500 transition-colors cursor-pointer group"
              >
                <div className="w-16 h-16 rounded-full bg-neutral-900 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
                  <Upload className="h-8 w-8 text-indigo-400" />
                </div>
                <h3 className="font-semibold text-white mb-1">
                  {selectedFile ? selectedFile.name : "Click or drag file"}
                </h3>
                <p className="text-xs text-neutral-500">Must be a valid PDF report.</p>
              </div>
              <Button
                onClick={handleProcess}
                disabled={loading}
                className="w-full mt-6 bg-indigo-600 hover:bg-indigo-700"
              >
                {loading ? "Processing with AI..." : "Process with AI"}
              </Button>
            </CardContent>
          </Card>

          <Card className="col-span-1 md:col-span-2 bg-neutral-900/50 border-neutral-800">
            <CardHeader>
              <CardTitle className="text-xl flex items-center gap-2">
                <Sparkles className="h-5 w-5 text-indigo-400" /> Executive Summary
              </CardTitle>
              {summary && (
                <CardDescription className="flex items-center gap-2">
                  <Lightbulb className="h-3 w-3 text-amber-400" />
                  Financial Health Score: {summary.financial_health_score}/100
                </CardDescription>
              )}
            </CardHeader>
            <CardContent>
              {!summary ? (
                <p className="text-neutral-500 text-sm">Upload a report to generate an AI summary.</p>
              ) : (
                <div className="space-y-6">
                  <p className="text-sm text-neutral-300">{summary.executive_summary}</p>

                  <div>
                    <h4 className="flex items-center text-emerald-400 font-semibold mb-2">
                      <TrendingUp className="h-4 w-4 mr-2" /> Key Highlights
                    </h4>
                    <ul className="list-disc list-inside text-sm text-neutral-300 space-y-1 ml-2">
                      {summary.key_highlights.map((h, i) => <li key={i}>{h}</li>)}
                    </ul>
                  </div>

                  <div>
                    <h4 className="flex items-center text-amber-400 font-semibold mb-2">
                      <ShieldAlert className="h-4 w-4 mr-2" /> Risk Factors
                    </h4>
                    <ul className="list-disc list-inside text-sm text-neutral-300 space-y-1 ml-2">
                      {summary.risks.map((r, i) => <li key={i}>{r}</li>)}
                    </ul>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>

        </div>

      </div>
    </div>
  );
}
