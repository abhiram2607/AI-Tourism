import React, { useEffect, useRef, useState } from "react";
import { motion } from "framer-motion";
import { Loader2, Send, Sparkles } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Switch } from "@/components/ui/switch";
import { Label } from "@/components/ui/label";
import { ScrollArea } from "@/components/ui/scroll-area";
import { toast } from "sonner";
import { api } from "@/lib/api";
import { AnswerBlock } from "@/components/AnswerBlock";
import { useAuth } from "@/context/AuthContext";

const STARTERS = [
  "Tell me about Kashi Vishwanath Temple",
  "Plan a 2-day spiritual trip in Varanasi",
  "Best time to see the Ganga Aarti?",
  "Wheelchair accessible attractions in Varanasi",
  "Emergency contacts near Dashashwamedh Ghat",
  "Show me a map of the city",
  "Where can I eat authentic Banarasi food?",
];

let sessionId = null;

export default function ChatPage() {
  const { user } = useAuth();
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [showDebug, setShowDebug] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const ask = async (text) => {
    const query = (text || input).trim();
    if (!query || loading) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", content: query }]);
    setLoading(true);
    try {
      if (!sessionId) sessionId = `web-${Date.now()}`;
      const history = messages.slice(-6).map((m) => ({ role: m.role, content: m.role === "user" ? m.content : (m.result?.answer || "") }));
      const { data } = await api.post("/query", { query, session_id: sessionId, history });
      setMessages((m) => [...m, { role: "assistant", result: data }]);
    } catch (err) {
      const detail = err.response?.data?.detail || "Something went wrong — please try again.";
      toast.error(detail);
      setMessages((m) => [...m, { role: "assistant", result: { answer: `⚠️ ${detail}`, sources: [], assets: [], retrieval: {}, intent: "error", latency_ms: 0, grounded: false } }]);
    } finally {
      setLoading(false);
    }
  };

  const onKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      ask();
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 flex flex-col h-[calc(100vh-4rem)]">
      <div className="flex items-center justify-between py-4 border-b">
        <div>
          <h1 className="font-display text-lg font-semibold">Ask AI about Varanasi</h1>
          <p className="text-xs text-muted-foreground">Grounded answers with sources · traced in Langfuse</p>
        </div>
        <div className="flex items-center gap-2">
          <Label htmlFor="debug-switch" className="text-xs text-muted-foreground">Retrieval details</Label>
          <Switch data-testid="chat-debug-switch" id="debug-switch" checked={showDebug} onCheckedChange={setShowDebug} />
        </div>
      </div>

      <ScrollArea className="flex-1 py-5">
        {messages.length === 0 && (
          <div className="text-center pt-10 pb-6">
            <span className="inline-flex w-14 h-14 rounded-2xl bg-secondary items-center justify-center mb-4">
              <Sparkles size={24} className="text-primary" />
            </span>
            <h2 className="font-display text-xl font-semibold">Namaste{user?.name ? `, ${user.name.split(" ")[0]}` : ""}!</h2>
            <p className="text-sm text-muted-foreground mt-2 max-w-md mx-auto">Ask anything about Varanasi — attractions, food, stays, festivals, rules, emergencies or maps.</p>
          </div>
        )}

        <div className="space-y-5 pb-4 max-w-3xl mx-auto">
          {messages.map((m, i) => (
            <motion.div key={i} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.25 }}>
              {m.role === "user" ? (
                <div className="flex justify-end">
                  <div className="bg-primary text-primary-foreground rounded-2xl rounded-br-md px-4 py-3 shadow-sm max-w-[85%] text-sm leading-6">{m.content}</div>
                </div>
              ) : (
                <div className="bg-card border rounded-2xl rounded-bl-md px-4 py-4 shadow-sm">
                  <AnswerBlock result={m.result} showDebug={showDebug} />
                </div>
              )}
            </motion.div>
          ))}
          {loading && (
            <div className="bg-card border rounded-2xl rounded-bl-md px-4 py-4 shadow-sm flex items-center gap-3 text-sm text-muted-foreground">
              <Loader2 className="animate-spin text-primary" size={16} />
              Retrieving from knowledge base → reranking → generating grounded answer…
            </div>
          )}
          <div ref={bottomRef} />
        </div>
      </ScrollArea>

      <div className="pb-4 pt-1">
        {messages.length === 0 && (
          <div className="flex gap-2 overflow-x-auto scrollbar-thin pb-3">
            {STARTERS.map((s, i) => (
              <Button key={s} data-testid={`chat-starter-${i}`} variant="secondary" size="sm" className="rounded-full whitespace-nowrap text-xs" onClick={() => ask(s)}>
                {s}
              </Button>
            ))}
          </div>
        )}
        <div className="flex items-end gap-2 bg-card border rounded-2xl p-2 shadow-sm">
          <Textarea
            data-testid="chat-composer-textarea"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={onKeyDown}
            placeholder="Ask about Varanasi… (Enter to send, Shift+Enter for a new line)"
            rows={1}
            className="border-0 shadow-none focus-visible:ring-0 resize-none min-h-[42px] max-h-32 bg-card"
          />
          <Button data-testid="chat-send-button" size="icon" className="rounded-xl shrink-0" aria-label="Send" disabled={loading || !input.trim()} onClick={() => ask()}>
            <Send size={16} />
          </Button>
        </div>
      </div>
    </div>
  );
}
