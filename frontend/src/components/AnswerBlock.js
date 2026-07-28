import React, { useState } from "react";
import ReactMarkdown from "react-markdown";
import { ThumbsUp, ThumbsDown, FileText, Map as MapIcon, ChevronDown, Clock } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetDescription } from "@/components/ui/sheet";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible";
import { toast } from "sonner";
import { api, assetUrl } from "@/lib/api";

/**
 * Renders a grounded AI answer: markdown + source citation chips (drawer),
 * map assets, retrieval debug, and thumbs feedback wired to Langfuse scores.
 */
export const AnswerBlock = ({ result, showDebug = false }) => {
  const [openSource, setOpenSource] = useState(null);
  const [feedbackSent, setFeedbackSent] = useState(null);

  const sendFeedback = async (rating) => {
    try {
      await api.post("/feedback", {
        trace_id: result.trace_id,
        query_log_id: result.query_log_id,
        rating,
      });
      setFeedbackSent(rating);
      toast.success(rating === 1 ? "Thanks for the feedback!" : "Thanks — we'll use this to improve.");
    } catch {
      toast.error("Could not submit feedback");
    }
  };

  return (
    <div className="space-y-3">
      <div className="answer-prose text-sm md:text-[0.95rem]" data-testid="answer-markdown">
        <ReactMarkdown>{result.answer}</ReactMarkdown>
      </div>

      {result.assets?.length > 0 && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {result.assets.map((a, i) => (
            <a key={i} href={assetUrl(a.url)} target="_blank" rel="noreferrer" data-testid={`answer-asset-${i}`}
               className="block rounded-xl border bg-card overflow-hidden card-lift">
              <img src={assetUrl(a.url)} alt={a.title} className="w-full h-44 object-cover" loading="lazy" />
              <div className="px-3 py-2 flex items-center gap-2 text-xs text-muted-foreground">
                <MapIcon size={13} className="text-primary" />
                <span className="truncate">{a.title}{a.page_number ? ` — p.${a.page_number}` : ""}</span>
              </div>
            </a>
          ))}
        </div>
      )}

      {result.sources?.length > 0 && (
        <div className="flex flex-wrap gap-1.5 items-center">
          {result.sources.map((s) => (
            <button
              key={s.index}
              data-testid={`chat-citation-chip-${s.index}`}
              onClick={() => setOpenSource(s)}
              className="inline-flex items-center gap-1.5 rounded-full border bg-secondary px-3 py-1 text-xs hover:bg-muted transition-colors"
            >
              <FileText size={11} className="text-primary" />
              <span className="font-medium">{s.index}</span>
              <span className="max-w-[140px] truncate text-muted-foreground">{s.entity_name || s.source}</span>
            </button>
          ))}
        </div>
      )}

      <div className="flex items-center gap-2 flex-wrap">
        <span className="text-xs text-muted-foreground flex items-center gap-1">
          <Clock size={11} /> {(result.latency_ms / 1000).toFixed(1)}s
        </span>
        <Badge variant="outline" className="rounded-full text-[10px] capitalize">{result.intent?.replace("_", " ")}</Badge>
        <div className="flex-1" />
        <span className="text-xs text-muted-foreground mr-1 hidden sm:inline">Was this grounded & helpful?</span>
        <Button data-testid="feedback-thumbs-up" variant={feedbackSent === 1 ? "secondary" : "ghost"} size="icon" className="h-7 w-7" aria-label="Helpful"
                disabled={feedbackSent !== null} onClick={() => sendFeedback(1)}>
          <ThumbsUp size={14} className={feedbackSent === 1 ? "text-[hsl(var(--success))]" : ""} />
        </Button>
        <Button data-testid="feedback-thumbs-down" variant={feedbackSent === 0 ? "secondary" : "ghost"} size="icon" className="h-7 w-7" aria-label="Not helpful"
                disabled={feedbackSent !== null} onClick={() => sendFeedback(0)}>
          <ThumbsDown size={14} className={feedbackSent === 0 ? "text-destructive" : ""} />
        </Button>
      </div>

      {showDebug && (
        <Collapsible>
          <CollapsibleTrigger asChild>
            <button data-testid="retrieval-debug-toggle" className="flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground transition-colors">
              <ChevronDown size={12} /> Retrieval details — {result.retrieval?.candidates} candidates → {result.retrieval?.reranked} reranked
            </button>
          </CollapsibleTrigger>
          <CollapsibleContent>
            <div className="mt-2 rounded-xl border bg-muted p-3 text-xs space-y-1 font-mono">
              <div>trace_id: {result.trace_id || "n/a"}</div>
              {result.stage_latency && Object.entries(result.stage_latency).map(([k, v]) => (
                <div key={k}>{k}: {v}ms</div>
              ))}
              {result.sources?.map((s) => (
                <div key={s.index}>[{s.index}] rerank={s.rerank_score} dist={s.distance} — {s.entity_name}</div>
              ))}
            </div>
          </CollapsibleContent>
        </Collapsible>
      )}

      <Sheet open={!!openSource} onOpenChange={(o) => !o && setOpenSource(null)}>
        <SheetContent side="right" className="w-full sm:max-w-md bg-background">
          {openSource && (
            <>
              <SheetHeader>
                <SheetTitle className="font-display">Source {openSource.index}: {openSource.entity_name}</SheetTitle>
                <SheetDescription>
                  {openSource.category} · {openSource.source}
                  {openSource.page_number ? ` · page ${openSource.page_number}` : ""}
                </SheetDescription>
              </SheetHeader>
              <ScrollArea className="mt-4 h-[70vh] pr-3">
                <p className="text-sm whitespace-pre-wrap leading-7 text-foreground">{openSource.excerpt}</p>
                <div className="mt-4 space-y-1 text-xs text-muted-foreground font-mono">
                  {openSource.rerank_score != null && <div>rerank score: {openSource.rerank_score}</div>}
                  {openSource.distance != null && <div>vector distance: {openSource.distance}</div>}
                  <div>source type: {openSource.source_type}</div>
                </div>
              </ScrollArea>
            </>
          )}
        </SheetContent>
      </Sheet>
    </div>
  );
};
