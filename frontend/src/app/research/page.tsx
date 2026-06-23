"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Search, Activity, TrendingUp, MessageSquare } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { apiPost, apiGet } from "@/lib/api";

interface ScoreResult {
  ticker: string;
  health_score: number;
  grade: string;
  fundamentals: Record<string, unknown>;
}

interface ChatMessage {
  role: "user" | "ai";
  text: string;
}

const mockChartData = [
  { name: 'Jan', price: 150 },
  { name: 'Feb', price: 155 },
  { name: 'Mar', price: 148 },
  { name: 'Apr', price: 165 },
  { name: 'May', price: 170 },
  { name: 'Jun', price: 168 },
  { name: 'Jul', price: 180 },
];

export default function ResearchDashboard() {
  const [ticker, setTicker] = useState("");
  const [loading, setLoading] = useState(false);
  const [analysisResult, setAnalysisResult] = useState<string>("");
  const [score, setScore] = useState<ScoreResult | null>(null);

  const [chatInput, setChatInput] = useState("");
  const [chatLoading, setChatLoading] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([]);

  const handleAnalyze = async () => {
    if (!ticker) return;
    setLoading(true);
    setAnalysisResult("Analyzing stock with CrewAI... This may take up to 2 minutes.");
    try {
      const data = await apiPost<{ report: string }>("/stock/analyze-stock", {
        ticker: ticker.toUpperCase(),
      });
      setAnalysisResult(data.report || "No report generated.");

      const scoreData = await apiGet<ScoreResult>(`/stock-score/${ticker.toUpperCase()}`);
      setScore(scoreData);
    } catch (err) {
      setAnalysisResult(
        `Error analyzing stock: ${err instanceof Error ? err.message : "Please check backend connection."}`
      );
    }
    setLoading(false);
  };

  const handleAskCopilot = async () => {
    if (!chatInput.trim()) return;
    const userMessage = chatInput;
    setMessages((prev) => [...prev, { role: "user", text: userMessage }]);
    setChatInput("");
    setChatLoading(true);
    try {
      const data = await apiPost<{ response: string }>("/chat/", {
        message: userMessage,
        ticker: ticker || undefined,
      });
      setMessages((prev) => [...prev, { role: "ai", text: data.response }]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: "ai", text: `Error: ${err instanceof Error ? err.message : "Could not reach copilot."}` },
      ]);
    }
    setChatLoading(false);
  };

  return (
    <div className="min-h-screen bg-neutral-950 text-neutral-50 p-4 md:p-8">
      <div className="max-w-7xl mx-auto space-y-8">
        
        {/* Header & Search */}
        <div className="flex flex-col md:flex-row gap-4 items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold tracking-tight">Research Terminal</h1>
            <p className="text-neutral-400 text-sm">Deep-dive into fundamentals, news, and AI insights.</p>
          </div>
          <div className="relative w-full md:w-96 flex items-center">
            <Search className="absolute left-3 h-4 w-4 text-neutral-500" />
            <input
              type="text"
              value={ticker}
              onChange={(e) => setTicker(e.target.value.toUpperCase())}
              onKeyDown={(e) => e.key === "Enter" && handleAnalyze()}
              placeholder="Enter Ticker (e.g. AAPL)"
              className="w-full bg-neutral-900 border border-neutral-800 rounded-lg py-2.5 pl-10 pr-24 text-white text-sm focus:outline-none focus:border-indigo-500 transition-colors uppercase"
            />
            <Button size="sm" onClick={handleAnalyze} disabled={loading} className="absolute right-1 h-8 bg-indigo-600 hover:bg-indigo-700">
              {loading ? "Thinking..." : "Analyze"}
            </Button>
          </div>
        </div>

        {analysisResult && (
          <Card className="bg-neutral-900/50 border-neutral-800">
            <CardHeader>
              <CardTitle className="text-lg flex items-center gap-2">
                <Activity className="h-5 w-5 text-indigo-400" /> Multi-Agent Investment Thesis
              </CardTitle>
              <CardDescription>Combined output from the Financial, News, Risk, Technical Analyst and Investment Advisor agents.</CardDescription>
            </CardHeader>
            <CardContent>
              <pre className="whitespace-pre-wrap text-sm text-neutral-300 font-sans">{analysisResult}</pre>
            </CardContent>
          </Card>
        )}

        {/* Dashboard Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          
          {/* Main Chart Area */}
          <Card className="col-span-1 md:col-span-2 bg-neutral-900/50 border-neutral-800">
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <div>
                <CardTitle className="text-xl">AAPL - Apple Inc.</CardTitle>
                <CardDescription>NASDAQ • Technology</CardDescription>
              </div>
              <div className="text-right">
                <div className="text-2xl font-bold">$180.25</div>
                <div className="text-emerald-500 text-sm font-medium flex items-center">
                  <TrendingUp className="h-3 w-3 mr-1" /> +2.45 (1.3%)
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="h-[300px] w-full mt-4">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={mockChartData} margin={{ top: 10, right: 0, left: -20, bottom: 0 }}>
                    <defs>
                      <linearGradient id="colorPrice" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#6366f1" stopOpacity={0.3}/>
                        <stop offset="95%" stopColor="#6366f1" stopOpacity={0}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#262626" vertical={false} />
                    <XAxis dataKey="name" stroke="#525252" fontSize={12} tickLine={false} axisLine={false} />
                    <YAxis stroke="#525252" fontSize={12} tickLine={false} axisLine={false} domain={['dataMin - 10', 'auto']} />
                    <Tooltip 
                      contentStyle={{ backgroundColor: '#171717', border: '1px solid #262626', borderRadius: '8px' }}
                      itemStyle={{ color: '#e5e5e5' }}
                    />
                    <Area type="monotone" dataKey="price" stroke="#6366f1" strokeWidth={2} fillOpacity={1} fill="url(#colorPrice)" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>

          {/* AI Health Score */}
          <Card className="bg-neutral-900/50 border-neutral-800 flex flex-col justify-between">
            <CardHeader>
              <CardTitle className="text-lg flex items-center gap-2">
                <Activity className="h-5 w-5 text-indigo-400" /> AI Health Score
              </CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col items-center justify-center pb-8">
              <div className="relative flex items-center justify-center w-40 h-40">
                <svg className="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                  <circle cx="50" cy="50" r="45" fill="none" stroke="#262626" strokeWidth="8" />
                  <motion.circle
                    cx="50" cy="50" r="45" fill="none" stroke="#10b981" strokeWidth="8"
                    strokeDasharray="283"
                    initial={{ strokeDashoffset: 283 }}
                    animate={{ strokeDashoffset: 283 - (283 * (score?.health_score ?? 0)) / 100 }}
                    transition={{ duration: 1.5, ease: "easeOut" }}
                  />
                </svg>
                <div className="absolute flex flex-col items-center">
                  <span className="text-4xl font-bold text-white">{score?.health_score ?? "--"}</span>
                  <span className="text-xs font-semibold px-2 py-1 bg-emerald-500/20 text-emerald-400 rounded-md mt-1">
                    {score ? `Grade ${score.grade}` : "Run analysis"}
                  </span>
                </div>
              </div>
              <p className="text-center text-sm text-neutral-400 mt-6">
                {score
                  ? `Deterministic score from live fundamentals (revenue growth, profitability, debt, valuation, ROE, sentiment).`
                  : "Analyze a ticker above to compute its AI Health Score."}
              </p>
            </CardContent>
          </Card>

        </div>

        {/* Tabbed Analysis */}
        <Tabs defaultValue="fundamentals" className="w-full">
          <TabsList className="bg-neutral-900 border border-neutral-800 p-1 w-full justify-start overflow-x-auto">
            <TabsTrigger value="fundamentals" className="data-[state=active]:bg-neutral-800">Fundamentals</TabsTrigger>
            <TabsTrigger value="news" className="data-[state=active]:bg-neutral-800">News & Sentiment</TabsTrigger>
            <TabsTrigger value="risk" className="data-[state=active]:bg-neutral-800">Risk Assessment</TabsTrigger>
            <TabsTrigger value="ai-chat" className="data-[state=active]:bg-indigo-600 data-[state=active]:text-white">Ask AI Copilot</TabsTrigger>
          </TabsList>
          
          <TabsContent value="fundamentals" className="mt-4">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              {[
                { label: "Market Cap", val: "$2.8T" },
                { label: "P/E Ratio", val: "28.5" },
                { label: "ROE", val: "156%" },
                { label: "Div Yield", val: "0.55%" },
              ].map((m, i) => (
                <Card key={i} className="bg-neutral-900/50 border-neutral-800">
                  <CardHeader className="py-4">
                    <CardDescription>{m.label}</CardDescription>
                    <CardTitle>{m.val}</CardTitle>
                  </CardHeader>
                </Card>
              ))}
            </div>
          </TabsContent>
          
          <TabsContent value="ai-chat" className="mt-4">
            <Card className="bg-neutral-900/50 border-neutral-800">
              <CardHeader>
                <CardTitle className="text-lg flex items-center gap-2">
                  <MessageSquare className="h-5 w-5 text-indigo-400" /> Copilot Analysis
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="bg-neutral-950 border border-neutral-800 rounded-lg p-4 h-64 overflow-y-auto font-mono text-sm text-neutral-300 space-y-3">
                  {messages.length === 0 && (
                    <p className="text-neutral-500">
                      Ask anything, e.g. &quot;Should I invest in {ticker || "Infosys"}?&quot; or &quot;Compare TCS and Infosys&quot;.
                    </p>
                  )}
                  {messages.map((m, i) => (
                    <p key={i} className={m.role === "user" ? "text-white" : "text-emerald-400"}>
                      <span className="text-neutral-500">{m.role === "user" ? "> " : "# AI Copilot "}</span>
                      {m.text}
                    </p>
                  ))}
                  {chatLoading && <p className="text-neutral-500">Thinking...</p>}
                </div>
                <div className="flex gap-2 mt-3">
                  <input
                    type="text"
                    value={chatInput}
                    onChange={(e) => setChatInput(e.target.value)}
                    onKeyDown={(e) => e.key === "Enter" && handleAskCopilot()}
                    placeholder="Ask the AI Copilot..."
                    className="flex-1 bg-neutral-950 border border-neutral-800 rounded-lg py-2 px-3 text-white text-sm focus:outline-none focus:border-indigo-500"
                  />
                  <Button onClick={handleAskCopilot} disabled={chatLoading} className="bg-indigo-600 hover:bg-indigo-700">
                    Send
                  </Button>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
        
      </div>
    </div>
  );
}
