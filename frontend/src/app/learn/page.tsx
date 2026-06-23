"use client";

import { useState } from "react";
import { BookOpen, Search, ArrowRight, Lightbulb } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { apiPost } from "@/lib/api";

export default function LearnDashboard() {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [explanation, setExplanation] = useState<string | null>(null);
  const [activeConcept, setActiveConcept] = useState<string>("PE Ratio");

  const concepts = [
    { title: "PE Ratio", desc: "Price-to-Earnings Ratio. Shows how much you pay for $1 of the company's profit." },
    { title: "ROE", desc: "Return on Equity. Measures how efficiently a company uses investors' money to generate profit." },
    { title: "EBITDA", desc: "Earnings Before Interest, Taxes, Depreciation, and Amortization. A proxy for cash flow." },
    { title: "Market Cap", desc: "Total value of all a company's shares of stock." },
  ];

  const explain = async (concept: string) => {
    if (!concept.trim()) return;
    setActiveConcept(concept);
    setLoading(true);
    setError(null);
    try {
      const data = await apiPost<{ explanation: string }>("/learn/explain", { concept });
      setExplanation(data.explanation);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to fetch explanation.");
    }
    setLoading(false);
  };

  return (
    <div className="min-h-screen bg-neutral-950 text-neutral-50 p-4 md:p-8">
      <div className="max-w-7xl mx-auto space-y-8">

        <div className="text-center max-w-2xl mx-auto py-12">
          <div className="w-16 h-16 bg-neutral-900 rounded-2xl flex items-center justify-center mx-auto mb-6 border border-neutral-800">
            <BookOpen className="h-8 w-8 text-indigo-400" />
          </div>
          <h1 className="text-4xl font-bold tracking-tight mb-4">Financial Education Hub</h1>
          <p className="text-neutral-400">Ask any complex financial term, and our AI will explain it like you&apos;re 15.</p>

          <div className="relative mt-8">
            <Search className="absolute left-4 h-5 w-5 text-neutral-500 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && explain(query)}
              placeholder="e.g. Explain Dividend Yield..."
              className="w-full bg-neutral-900 border border-neutral-800 rounded-full py-4 pl-12 pr-32 text-white placeholder-neutral-500 focus:outline-none focus:border-indigo-500 transition-colors"
            />
            <Button
              onClick={() => explain(query)}
              disabled={loading}
              className="absolute right-2 top-2 h-10 px-6 bg-indigo-600 hover:bg-indigo-700 rounded-full"
            >
              {loading ? "..." : "Explain"}
            </Button>
          </div>
        </div>

        {error && (
          <div className="bg-red-950/50 border border-red-800 text-red-300 text-sm rounded-lg p-3 max-w-2xl mx-auto">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {concepts.map((concept, idx) => (
            <Card
              key={idx}
              onClick={() => explain(concept.title)}
              className="bg-neutral-900/50 border-neutral-800 hover:border-indigo-500/50 transition-colors cursor-pointer group"
            >
              <CardHeader>
                <CardTitle className="text-lg text-white group-hover:text-indigo-400 transition-colors">{concept.title}</CardTitle>
                <CardDescription className="text-xs text-neutral-400 mt-2 line-clamp-2">{concept.desc}</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="text-xs font-medium text-indigo-500 flex items-center">
                  Learn more <ArrowRight className="ml-1 h-3 w-3 group-hover:translate-x-1 transition-transform" />
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        <Card className="bg-neutral-900 border-indigo-500/30 mt-12 relative overflow-hidden">
          <div className="absolute top-0 right-0 w-64 h-64 bg-indigo-500/10 blur-3xl rounded-full" />
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Lightbulb className="h-5 w-5 text-amber-400" /> AI Explanation{explanation ? "" : " (Example)"}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <h3 className="text-xl font-bold mb-4">What is {activeConcept}?</h3>
            <div className="prose prose-invert max-w-none text-neutral-300 whitespace-pre-wrap">
              {explanation ?? (
                <>
                  <p>Imagine you want to buy a lemonade stand. The stand makes <strong>$100 a year in profit</strong>.</p>
                  <p>The owner says, &quot;I will sell you this stand for <strong>$1,000</strong>.&quot;</p>
                  <p>To figure out if this is a good deal, you divide the Price ($1,000) by the Earnings ($100).</p>
                  <div className="bg-neutral-950 p-4 rounded-lg my-4 font-mono text-center border border-neutral-800">
                    P/E = 1000 / 100 = 10
                  </div>
                  <p>A P/E of 10 means it will take you 10 years of current profits to make your money back. Click any card above, or type your own concept, to get a live AI explanation.</p>
                </>
              )}
            </div>
          </CardContent>
        </Card>

      </div>
    </div>
  );
}
