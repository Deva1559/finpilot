"use client";

import { motion } from "framer-motion";
import { Search, TrendingUp, BookOpen, Activity, ArrowRight, Upload } from "lucide-react";
import Link from "next/link";
import { Button } from "@/components/ui/button";

export default function Home() {
  return (
    <div className="min-h-screen bg-neutral-950 text-neutral-50 selection:bg-indigo-500/30">
      <header className="sticky top-0 z-50 border-b border-neutral-800 bg-neutral-950/80 backdrop-blur-md">
        <div className="container mx-auto flex h-16 items-center justify-between px-4">
          <div className="flex items-center gap-2 font-bold text-xl tracking-tight text-white">
            <Activity className="h-6 w-6 text-indigo-500" />
            FinPilot<span className="text-indigo-500">AI</span>
          </div>
          <nav className="hidden md:flex items-center gap-6 text-sm font-medium text-neutral-400">
            <Link href="/research" className="hover:text-white transition-colors">Research</Link>
            <Link href="/portfolio" className="hover:text-white transition-colors">Portfolio</Link>
            <Link href="/reports" className="hover:text-white transition-colors">Reports</Link>
            <Link href="/learn" className="hover:text-white transition-colors">Learn</Link>
          </nav>
          <div className="flex items-center gap-4">
            <Button variant="ghost" className="text-neutral-400 hover:text-white">Log in</Button>
            <Button className="bg-indigo-600 hover:bg-indigo-700 text-white border-0">Get Started</Button>
          </div>
        </div>
      </header>

      <main className="container mx-auto px-4 py-20">
        <section className="mx-auto max-w-4xl text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight mb-6 bg-gradient-to-br from-white via-neutral-200 to-neutral-500 bg-clip-text text-transparent">
              Your Personal AI <br /> Investment Copilot
            </h1>
            <p className="text-xl text-neutral-400 mb-10 max-w-2xl mx-auto leading-relaxed">
              Analyze stocks, interpret annual reports, and get real-time market insights with enterprise-grade Multi-Agent AI and RAG pipelines.
            </p>

            <div className="relative max-w-2xl mx-auto flex items-center mb-16">
              <Search className="absolute left-4 h-5 w-5 text-neutral-500" />
              <input
                type="text"
                placeholder="Ask about Infosys, compare AAPL and MSFT, or explain PE ratio..."
                className="w-full bg-neutral-900 border border-neutral-800 rounded-full py-4 pl-12 pr-32 text-white placeholder-neutral-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/50 shadow-2xl shadow-indigo-500/10 transition-all"
              />
              <Button className="absolute right-2 rounded-full bg-indigo-600 hover:bg-indigo-700 h-10 px-6 font-medium">
                Ask AI
              </Button>
            </div>
          </motion.div>

          <div className="grid md:grid-cols-3 gap-6 text-left">
            {[
              {
                icon: <TrendingUp className="h-6 w-6 text-emerald-400" />,
                title: "Deep Stock Research",
                desc: "Get institutional-grade analysis powered by CrewAI agents crunching fundamentals and technicals."
              },
              {
                icon: <Upload className="h-6 w-6 text-indigo-400" />,
                title: "Report Analyzer",
                desc: "Upload 10-K or Annual Reports. Our RAG pipeline instantly extracts key risks and opportunities."
              },
              {
                icon: <BookOpen className="h-6 w-6 text-amber-400" />,
                title: "Financial Education",
                desc: "Don't understand EBITDA? Ask the AI to explain it simply with visual, real-world examples."
              }
            ].map((feature, idx) => (
              <motion.div
                key={idx}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: 0.2 + idx * 0.1 }}
                className="bg-neutral-900/50 border border-neutral-800 p-6 rounded-2xl hover:border-neutral-700 transition-colors group cursor-pointer"
              >
                <div className="bg-neutral-950 w-12 h-12 rounded-xl flex items-center justify-center mb-4 border border-neutral-800 group-hover:border-neutral-700 transition-colors">
                  {feature.icon}
                </div>
                <h3 className="text-lg font-semibold text-white mb-2">{feature.title}</h3>
                <p className="text-neutral-400 text-sm leading-relaxed mb-4">{feature.desc}</p>
                <div className="flex items-center text-sm font-medium text-neutral-300 group-hover:text-white transition-colors">
                  Explore <ArrowRight className="ml-1 h-4 w-4 opacity-50 group-hover:opacity-100 group-hover:translate-x-1 transition-all" />
                </div>
              </motion.div>
            ))}
          </div>
        </section>
      </main>
    </div>
  );
}
