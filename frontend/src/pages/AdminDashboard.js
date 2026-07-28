import React, { useCallback, useEffect, useState } from "react";
import {
  Activity, ArrowUpRight, CheckCircle2, Database, ExternalLink, FlaskConical,
  Gauge, ListChecks, Loader2, MessageSquareText, RefreshCcw, ScrollText,
  ThumbsUp, Users, XCircle,
} from "lucide-react";
import {
  Area, AreaChart, Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip as RTooltip, XAxis, YAxis,
} from "recharts";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import {
  AlertDialog, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription,
  AlertDialogFooter, AlertDialogHeader, AlertDialogTitle, AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { toast } from "sonner";
import { api } from "@/lib/api";

const statusColor = (s) =>
  ["healthy"].includes(s) ? "text-[hsl(var(--success))]"
    : ["loading", "empty", "degraded", "not_loaded", "disabled"].includes(s) ? "text-[hsl(var(--warning))]"
    : "text-destructive";

const StatusDot = ({ s }) => (
  <span className={`inline-flex items-center gap-1.5 text-xs font-medium ${statusColor(s)}`}>
    <span className="w-2 h-2 rounded-full bg-current" /> {s}
  </span>
);

const Kpi = ({ icon: Icon, label, value, sub, testid }) => (
  <Card className="shadow-sm">
    <CardContent className="p-5">
      <div className="flex items-center justify-between">
        <p className="text-xs text-muted-foreground font-medium uppercase tracking-wide">{label}</p>
        <span className="w-8 h-8 rounded-lg bg-secondary flex items-center justify-center"><Icon size={15} className="text-primary" /></span>
      </div>
      <p data-testid={testid} className="font-display text-2xl font-semibold mt-2">{value}</p>
      {sub && <p className="text-xs text-muted-foreground mt-0.5">{sub}</p>}
    </CardContent>
  </Card>
);

export default function AdminDashboard() {
  const [dash, setDash] = useState(null);
  const [health, setHealth] = useState(null);
  const [ragStats, setRagStats] = useState(null);
  const [queries, setQueries] = useState([]);
  const [feedback, setFeedback] = useState([]);
  const [ingesting, setIngesting] = useState(false);
  const [loading, setLoading] = useState(true);

  const loadAll = useCallback(async () => {
    setLoading(true);
    try {
      const [d, h, r, q, f] = await Promise.allSettled([
        api.get("/admin/dashboard"),
        api.get("/health"),
        api.get("/rag/stats"),
        api.get("/admin/queries?limit=15"),
        api.get("/admin/feedback?limit=10"),
      ]);
      if (d.status === "fulfilled") setDash(d.value.data);
      if (h.status === "fulfilled") setHealth(h.value.data);
      if (r.status === "fulfilled") setRagStats(r.value.data);
      if (q.status === "fulfilled") setQueries(q.value.data.queries);
      if (f.status === "fulfilled") setFeedback(f.value.data.feedback);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { loadAll(); }, [loadAll]);

  const pollIngest = useCallback(async () => {
    try {
      const { data } = await api.get("/ingest/status");
      if (data.state === "running") {
        setTimeout(pollIngest, 4000);
      } else {
        setIngesting(false);
        if (data.state === "completed") {
          toast.success("Ingestion completed");
          loadAll();
        } else if (data.state === "failed") {
          toast.error(`Ingestion failed: ${data.detail}`);
        }
      }
    } catch {
      setIngesting(false);
    }
  }, [loadAll]);

  const startIngest = async () => {
    try {
      await api.post("/ingest", { reset: false });
      setIngesting(true);
      toast.info("Ingestion started — this can take several minutes (CPU embeddings)");
      setTimeout(pollIngest, 4000);
    } catch (err) {
      toast.error(err.response?.data?.detail || "Could not start ingestion");
    }
  };

  const lfBase = dash?.langfuse_project_url || dash?.langfuse_host || "https://cloud.langfuse.com";
  const lfLinks = [
    { label: "Traces", desc: "End-to-end RAG traces: query → retrieval → rerank → prompt → LLM", url: `${lfBase}/traces`, icon: Activity },
    { label: "Evaluation", desc: "Scores incl. user_feedback; add LLM-as-judge evaluators", url: `${lfBase}/scores`, icon: ListChecks },
    { label: "Prompts", desc: "Versioned tourism-qa / recommendation / itinerary / emergency prompts", url: `${lfBase}/prompts`, icon: ScrollText },
    { label: "Playground", desc: "Test prompt & model variants against real inputs", url: `${lfBase}/playground`, icon: FlaskConical },
  ];

  const intentData = dash ? Object.entries(dash.by_intent || {}).map(([k, v]) => ({ intent: k || "n/a", count: v })) : [];
  const catData = ragStats ? Object.entries(ragStats.by_category || {}).map(([k, v]) => ({ category: k, docs: v })) : [];

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="font-display text-2xl font-semibold tracking-tight">Admin · AI Engineering Dashboard</h1>
          <p className="text-sm text-muted-foreground mt-1">Business metrics here · deep AI observability in Langfuse.</p>
        </div>
        <div className="flex gap-2">
          <Button data-testid="admin-refresh-button" variant="outline" size="sm" className="rounded-full" onClick={loadAll} disabled={loading}>
            {loading ? <Loader2 size={14} className="animate-spin" /> : <RefreshCcw size={14} />}
            <span className="ml-1.5">Refresh</span>
          </Button>
          <a href={lfBase} target="_blank" rel="noreferrer">
            <Button data-testid="admin-open-langfuse-button" size="sm" className="rounded-full">
              Open Langfuse <ExternalLink size={13} className="ml-1.5" />
            </Button>
          </a>
        </div>
      </div>

      {/* KPI row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-6">
        <Kpi icon={MessageSquareText} label="Total queries" testid="admin-kpi-total-queries" value={dash?.total_queries ?? "—"} sub={`${dash?.successful_queries ?? 0} ok · ${dash?.failed_queries ?? 0} failed`} />
        <Kpi icon={CheckCircle2} label="Success rate" testid="admin-kpi-success-rate" value={dash ? `${dash.success_rate}%` : "—"} sub="successful RAG requests" />
        <Kpi icon={Gauge} label="Avg response" testid="admin-kpi-avg-latency" value={dash?.avg_latency_ms ? `${(dash.avg_latency_ms / 1000).toFixed(1)}s` : "—"} sub="end-to-end pipeline latency" />
        <Kpi icon={ThumbsUp} label="Feedback score" testid="admin-kpi-feedback" value={dash?.feedback?.score != null ? `${dash.feedback.score}%` : "—"} sub={`${dash?.feedback?.total ?? 0} ratings · ${dash?.users_total ?? 0} users`} />
      </div>

      {/* charts */}
      <div className="grid lg:grid-cols-2 gap-4 mt-4">
        <Card className="shadow-sm">
          <CardHeader className="pb-1"><CardTitle className="font-display text-sm">Query volume & latency trend</CardTitle></CardHeader>
          <CardContent className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={dash?.trend || []} margin={{ top: 5, right: 10, left: -18, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                <XAxis dataKey="date" tick={{ fontSize: 10 }} />
                <YAxis tick={{ fontSize: 10 }} />
                <RTooltip contentStyle={{ borderRadius: 10, fontSize: 12 }} />
                <Area type="monotone" dataKey="queries" stroke="hsl(var(--chart-1))" fill="hsl(186 72% 28% / 0.15)" strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
        <Card className="shadow-sm">
          <CardHeader className="pb-1"><CardTitle className="font-display text-sm">Queries by intent</CardTitle></CardHeader>
          <CardContent className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={intentData} margin={{ top: 5, right: 10, left: -18, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                <XAxis dataKey="intent" tick={{ fontSize: 10 }} />
                <YAxis tick={{ fontSize: 10 }} allowDecimals={false} />
                <RTooltip contentStyle={{ borderRadius: 10, fontSize: 12 }} />
                <Bar dataKey="count" fill="hsl(var(--chart-2))" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* langfuse deep links */}
      <h2 className="font-display text-lg font-semibold mt-8">Langfuse — AI Observability</h2>
      <p className="text-xs text-muted-foreground mt-0.5">Observability · Evaluation · Prompt Management · Playground · Experiments · Annotation · Cost & Latency</p>
      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mt-3">
        {lfLinks.map((l) => (
          <a key={l.label} href={l.url} target="_blank" rel="noreferrer" data-testid={`admin-langfuse-${l.label.toLowerCase()}-link`}>
            <Card className="card-lift shadow-sm h-full">
              <CardContent className="p-4">
                <div className="flex items-center justify-between">
                  <span className="w-8 h-8 rounded-lg bg-secondary flex items-center justify-center"><l.icon size={15} className="text-primary" /></span>
                  <ArrowUpRight size={14} className="text-muted-foreground" />
                </div>
                <p className="font-medium text-sm mt-2.5">{l.label}</p>
                <p className="text-xs text-muted-foreground mt-1 leading-5">{l.desc}</p>
              </CardContent>
            </Card>
          </a>
        ))}
      </div>

      {/* health + rag stats + ingestion */}
      <div className="grid lg:grid-cols-3 gap-4 mt-8">
        <Card className="shadow-sm">
          <CardHeader className="pb-2"><CardTitle className="font-display text-sm">Component health</CardTitle></CardHeader>
          <CardContent className="space-y-2.5" data-testid="admin-health-panel">
            {health ? (
              [["API", health.api], ["ChromaDB", health.chromadb], ["Embeddings (BGE-M3)", health.embedding_model], ["Reranker", health.reranker], [`LLM (${health.llm_provider})`, health.llm], ["Langfuse", health.langfuse], ["MongoDB", health.mongodb]].map(([k, v]) => (
                <div key={k} className="flex items-center justify-between text-sm">
                  <span className="text-muted-foreground">{k}</span>
                  <StatusDot s={v} />
                </div>
              ))
            ) : (
              <p className="text-sm text-muted-foreground">Loading…</p>
            )}
          </CardContent>
        </Card>

        <Card className="shadow-sm">
          <CardHeader className="pb-1"><CardTitle className="font-display text-sm">ChromaDB — docs by category</CardTitle></CardHeader>
          <CardContent className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart layout="vertical" data={catData} margin={{ top: 0, right: 10, left: 30, bottom: 0 }}>
                <XAxis type="number" tick={{ fontSize: 10 }} />
                <YAxis type="category" dataKey="category" tick={{ fontSize: 9 }} width={85} />
                <RTooltip contentStyle={{ borderRadius: 10, fontSize: 12 }} />
                <Bar dataKey="docs" fill="hsl(var(--chart-1))" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card className="shadow-sm">
          <CardHeader className="pb-2"><CardTitle className="font-display text-sm">Knowledge base ops</CardTitle></CardHeader>
          <CardContent className="space-y-3">
            <div className="flex items-center justify-between text-sm">
              <span className="text-muted-foreground flex items-center gap-1.5"><Database size={13} /> Total documents</span>
              <span data-testid="admin-chroma-total-docs" className="font-mono font-medium">{ragStats?.total_documents ?? "—"}</span>
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="text-muted-foreground">Embedding model</span>
              <span className="font-mono text-xs">{ragStats?.embedding_model?.split("/")[1] ?? "—"}</span>
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="text-muted-foreground">Reranker</span>
              <span className="font-mono text-xs">{ragStats?.reranker_model?.split("/")[1] ?? "—"}</span>
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="text-muted-foreground">Retrieval K → Rerank K</span>
              <span className="font-mono text-xs">{ragStats ? `${ragStats.retrieval_top_k} → ${ragStats.rerank_top_k}` : "—"}</span>
            </div>
            {ragStats?.last_ingest?.finished_at && (
              <p className="text-xs text-muted-foreground">Last ingest: {new Date(ragStats.last_ingest.finished_at).toLocaleString()} ({ragStats.last_ingest.took_seconds}s)</p>
            )}
            <AlertDialog>
              <AlertDialogTrigger asChild>
                <Button data-testid="admin-run-ingestion-button" className="w-full rounded-full" variant="outline" disabled={ingesting}>
                  {ingesting ? <><Loader2 size={14} className="animate-spin mr-1.5" /> Ingesting…</> : "Run ingestion"}
                </Button>
              </AlertDialogTrigger>
              <AlertDialogContent className="bg-background">
                <AlertDialogHeader>
                  <AlertDialogTitle>Run knowledge-base ingestion?</AlertDialogTitle>
                  <AlertDialogDescription>
                    Re-indexes all CSV datasets and PDFs into ChromaDB with BGE-M3 embeddings. Idempotent (no duplicates). Takes several minutes on CPU.
                  </AlertDialogDescription>
                </AlertDialogHeader>
                <AlertDialogFooter>
                  <AlertDialogCancel data-testid="admin-ingestion-cancel">Cancel</AlertDialogCancel>
                  <AlertDialogAction data-testid="admin-ingestion-confirm" onClick={startIngest}>Start ingestion</AlertDialogAction>
                </AlertDialogFooter>
              </AlertDialogContent>
            </AlertDialog>
          </CardContent>
        </Card>
      </div>

      {/* recent queries */}
      <Card className="shadow-sm mt-8">
        <CardHeader className="pb-2"><CardTitle className="font-display text-sm">Recent queries (trace links open in Langfuse)</CardTitle></CardHeader>
        <CardContent>
          <div className="overflow-x-auto scrollbar-thin">
            <Table data-testid="admin-recent-queries-table">
              <TableHeader>
                <TableRow>
                  <TableHead>Time</TableHead>
                  <TableHead>User</TableHead>
                  <TableHead className="min-w-[220px]">Query</TableHead>
                  <TableHead>Mode</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Latency</TableHead>
                  <TableHead>Trace</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {queries.length === 0 && (
                  <TableRow><TableCell colSpan={7} className="text-center text-muted-foreground text-sm py-6">No queries yet</TableCell></TableRow>
                )}
                {queries.map((q) => (
                  <TableRow key={q.id} className="hover:bg-muted">
                    <TableCell className="text-xs whitespace-nowrap">{new Date(q.created_at).toLocaleTimeString()}</TableCell>
                    <TableCell className="text-xs">{q.user_email}</TableCell>
                    <TableCell className="text-xs max-w-[260px] truncate">{q.query}</TableCell>
                    <TableCell><Badge variant="outline" className="rounded-full text-[10px]">{q.mode}</Badge></TableCell>
                    <TableCell>
                      {q.success ? <CheckCircle2 size={14} className="text-[hsl(var(--success))]" /> : <XCircle size={14} className="text-destructive" />}
                    </TableCell>
                    <TableCell className="font-mono text-xs">{q.latency_ms ? `${(q.latency_ms / 1000).toFixed(1)}s` : "—"}</TableCell>
                    <TableCell>
                      {q.trace_url ? (
                        <a data-testid="admin-recent-queries-trace-link" className="font-mono text-xs text-primary underline underline-offset-4" href={q.trace_url} target="_blank" rel="noreferrer">
                          {q.trace_id?.slice(0, 8)}…
                        </a>
                      ) : (
                        <span className="text-xs text-muted-foreground">—</span>
                      )}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        </CardContent>
      </Card>

      {/* feedback */}
      <Card className="shadow-sm mt-4 mb-10">
        <CardHeader className="pb-2"><CardTitle className="font-display text-sm">Recent user feedback</CardTitle></CardHeader>
        <CardContent>
          {feedback.length === 0 ? (
            <p className="text-sm text-muted-foreground py-2">No feedback yet.</p>
          ) : (
            <div className="space-y-2" data-testid="admin-feedback-list">
              {feedback.map((f) => (
                <div key={f.id} className="flex items-center gap-3 text-sm border rounded-xl px-3 py-2 bg-card">
                  {f.rating === 1 ? <ThumbsUp size={14} className="text-[hsl(var(--success))] shrink-0" /> : <ThumbsUp size={14} className="rotate-180 text-destructive shrink-0" />}
                  <span className="text-xs text-muted-foreground">{f.user_email}</span>
                  <span className="text-xs flex-1 truncate">{f.comment || (f.rating === 1 ? "Helpful" : "Not helpful")}</span>
                  <span className="text-[10px] text-muted-foreground font-mono whitespace-nowrap">{new Date(f.created_at).toLocaleString()}</span>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
