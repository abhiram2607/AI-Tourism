import React from "react";
import { Link, Navigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Compass, MessagesSquare, Route, Sparkles, ShieldCheck, MapPinned, Database, Activity } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { useAuth } from "@/context/AuthContext";

const fadeUp = { hidden: { opacity: 0, y: 12 }, show: (i) => ({ opacity: 1, y: 0, transition: { delay: i * 0.08, duration: 0.35, ease: [0.2, 0.8, 0.2, 1] } }) };

const features = [
  { icon: MessagesSquare, title: "Grounded Q&A", desc: "Every tourism fact comes from a curated Varanasi knowledge base — with visible source citations." },
  { icon: Sparkles, title: "Smart Recommendations", desc: "Interest, budget, accessibility and traveller-type aware place suggestions, with 'why recommended'." },
  { icon: Route, title: "Day-wise Itineraries", desc: "Morning / afternoon / evening plans built from real distances, timings and travel tips." },
  { icon: MapPinned, title: "Maps & Documents", desc: "Official city overview and accessibility maps extracted from tourism PDFs, served inline." },
  { icon: ShieldCheck, title: "Responsible AI", desc: "No invented prices, hours or phone numbers. Missing data is admitted, never fabricated." },
  { icon: Activity, title: "Full Observability", desc: "Every request is traced end-to-end in Langfuse — retrieval, reranking, prompts and latency." },
];

const steps = [
  { n: "1", t: "Tell us your trip", d: "Destination, days, interests, budget, accessibility needs." },
  { n: "2", t: "RAG pipeline runs", d: "BGE-M3 embeddings → ChromaDB retrieval → cross-encoder reranking → grounded LLM." },
  { n: "3", t: "Get a grounded plan", d: "Cited answers, ranked recommendations and a practical day-wise itinerary." },
];

export default function Landing() {
  const { user } = useAuth();
  if (user) return <Navigate to={user.role === "admin" ? "/admin" : "/chat"} replace />;

  return (
    <div>
      {/* hero */}
      <section className="hero-gradient noise-overlay border-b">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-16 lg:py-24 grid lg:grid-cols-2 gap-10 items-center">
          <div>
            <motion.div initial="hidden" animate="show" custom={0} variants={fadeUp}>
              <Badge className="rounded-full bg-secondary text-secondary-foreground border mb-5 px-3 py-1">
                <Database size={12} className="mr-1.5 text-primary" /> RAG-first · 725+ curated tourism records
              </Badge>
            </motion.div>
            <motion.h1 initial="hidden" animate="show" custom={1} variants={fadeUp}
              className="text-4xl sm:text-5xl lg:text-6xl font-semibold tracking-tight leading-[1.05]">
              Plan Varanasi like a local, <span className="text-primary">grounded in real data.</span>
            </motion.h1>
            <motion.p initial="hidden" animate="show" custom={2} variants={fadeUp} className="mt-5 text-base md:text-lg text-muted-foreground leading-7 max-w-xl">
              Kashi Compass is an AI tourism assistant that answers questions, recommends places and builds day-wise itineraries — every fact retrieved from a curated knowledge base, never invented.
            </motion.p>
            <motion.div initial="hidden" animate="show" custom={3} variants={fadeUp} className="mt-8 flex flex-wrap gap-3">
              <Link to="/auth">
                <Button data-testid="landing-hero-primary-cta" size="lg" className="rounded-full px-7 text-base">
                  <Compass size={18} className="mr-2" /> Start planning
                </Button>
              </Link>
              <a href="#how-it-works">
                <Button data-testid="landing-hero-secondary-cta" size="lg" variant="outline" className="rounded-full px-7 text-base bg-card">
                  See how it works
                </Button>
              </a>
            </motion.div>
          </div>
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.25, duration: 0.45 }} className="hidden lg:block">
            <div className="space-y-4">
              <Card className="card-lift shadow-md">
                <CardContent className="p-5">
                  <p className="text-xs text-muted-foreground mb-1.5 font-mono">ASK AI</p>
                  <p className="text-sm font-medium">"Tell me about Kashi Vishwanath Temple"</p>
                  <p className="text-sm text-muted-foreground mt-2 leading-6">One of the twelve sacred Jyotirlingas dedicated to Lord Shiva, open 03:00–23:00, free entry…</p>
                  <div className="flex gap-1.5 mt-3">
                    <span className="rounded-full border bg-secondary px-2.5 py-0.5 text-[10px]">Source 1 · attractions.csv</span>
                    <span className="rounded-full border bg-secondary px-2.5 py-0.5 text-[10px]">Source 2 · faqs.csv</span>
                  </div>
                </CardContent>
              </Card>
              <Card className="card-lift shadow-md ml-10">
                <CardContent className="p-5">
                  <p className="text-xs text-muted-foreground mb-1.5 font-mono">ITINERARY · DAY 1</p>
                  <p className="text-sm leading-6"><strong className="text-primary">Morning:</strong> Assi Ghat sunrise + Subah-e-Banaras</p>
                  <p className="text-sm leading-6"><strong className="text-primary">Afternoon:</strong> Sarnath Stupa & Museum</p>
                  <p className="text-sm leading-6"><strong className="text-primary">Evening:</strong> Ganga Aarti at Dashashwamedh Ghat</p>
                </CardContent>
              </Card>
            </div>
          </motion.div>
        </div>
      </section>

      {/* features */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-14 lg:py-20">
        <h2 className="font-display text-2xl md:text-3xl font-semibold tracking-tight text-center">Everything a traveller needs, nothing invented</h2>
        <p className="text-muted-foreground text-center mt-3 max-w-2xl mx-auto">A production RAG architecture — BGE-M3, ChromaDB, cross-encoder reranking and Langfuse observability — wrapped in a friendly travel companion.</p>
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5 mt-10">
          {features.map((f, i) => (
            <motion.div key={f.title} initial="hidden" whileInView="show" viewport={{ once: true }} custom={i} variants={fadeUp}>
              <Card className="card-lift h-full">
                <CardContent className="p-6">
                  <span className="w-10 h-10 rounded-xl bg-secondary flex items-center justify-center mb-4">
                    <f.icon size={19} className="text-primary" />
                  </span>
                  <h3 className="font-display font-semibold">{f.title}</h3>
                  <p className="text-sm text-muted-foreground mt-1.5 leading-6">{f.desc}</p>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>
      </section>

      {/* how it works */}
      <section id="how-it-works" className="bg-secondary border-y">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-14 lg:py-20">
          <h2 className="font-display text-2xl md:text-3xl font-semibold tracking-tight text-center">How it works</h2>
          <div className="grid md:grid-cols-3 gap-6 mt-10">
            {steps.map((s, i) => (
              <motion.div key={s.n} initial="hidden" whileInView="show" viewport={{ once: true }} custom={i} variants={fadeUp} className="bg-card rounded-xl border p-6 shadow-sm">
                <span className="w-8 h-8 rounded-full bg-accent text-accent-foreground font-display font-bold flex items-center justify-center text-sm">{s.n}</span>
                <h3 className="font-display font-semibold mt-4">{s.t}</h3>
                <p className="text-sm text-muted-foreground mt-1.5 leading-6">{s.d}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-16 text-center">
        <h2 className="font-display text-2xl md:text-3xl font-semibold tracking-tight">Ready for a grounded Varanasi trip?</h2>
        <p className="text-muted-foreground mt-3">Create a free account and start asking. Admins get the full AI observability dashboard.</p>
        <Link to="/auth">
          <Button data-testid="landing-bottom-cta" size="lg" className="rounded-full px-8 mt-6">Create account</Button>
        </Link>
      </section>

      <footer className="border-t py-8 text-center text-xs text-muted-foreground">
        Kashi Compass — AI Tourism Recommendation & Itinerary Planner · Data: curated Varanasi tourism datasets (indicative, not official real-time information)
      </footer>
    </div>
  );
}
