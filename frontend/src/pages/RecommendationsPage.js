import React, { useState } from "react";
import { motion } from "framer-motion";
import { Loader2, Sparkles } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Checkbox } from "@/components/ui/checkbox";
import { Switch } from "@/components/ui/switch";
import { Skeleton } from "@/components/ui/skeleton";
import { toast } from "sonner";
import { api } from "@/lib/api";
import { AnswerBlock } from "@/components/AnswerBlock";

const INTERESTS = ["Spiritual", "History", "Photography", "Food", "Nature", "Shopping", "Adventure", "Culture & Festivals"];
const BUDGETS = ["Budget", "Mid-range", "Luxury"];
const TRAVELLERS = ["Solo", "Couple", "Family with kids", "Senior citizens", "Group of friends"];

export default function RecommendationsPage() {
  const [interests, setInterests] = useState(["Spiritual"]);
  const [budget, setBudget] = useState("Mid-range");
  const [travellerType, setTravellerType] = useState("Family with kids");
  const [wheelchair, setWheelchair] = useState(false);
  const [seniorFriendly, setSeniorFriendly] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const toggleInterest = (it) =>
    setInterests((prev) => (prev.includes(it) ? prev.filter((x) => x !== it) : [...prev, it]));

  const submit = async () => {
    setLoading(true);
    setResult(null);
    try {
      const accessibility = [
        ...(wheelchair ? ["wheelchair accessible"] : []),
        ...(seniorFriendly ? ["senior citizen friendly"] : []),
      ];
      const { data } = await api.post("/recommendations", {
        destination: "Varanasi",
        interests,
        budget,
        traveller_type: travellerType,
        accessibility,
      });
      setResult(data);
    } catch (err) {
      toast.error(err.response?.data?.detail || "Could not generate recommendations");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <h1 className="font-display text-2xl font-semibold tracking-tight">Personalised Recommendations</h1>
      <p className="text-sm text-muted-foreground mt-1">Evidence-backed suggestions with “why recommended” explanations.</p>

      <div className="grid lg:grid-cols-12 gap-6 mt-7">
        <div className="lg:col-span-4">
          <Card className="shadow-sm sticky top-24">
            <CardHeader className="pb-3"><CardTitle className="font-display text-base">Your preferences</CardTitle></CardHeader>
            <CardContent className="space-y-5">
              <div className="space-y-1.5">
                <Label>Destination</Label>
                <Select value="varanasi" disabled>
                  <SelectTrigger data-testid="recommendations-destination-select"><SelectValue /></SelectTrigger>
                  <SelectContent><SelectItem value="varanasi">Varanasi (Kashi)</SelectItem></SelectContent>
                </Select>
                <p className="text-[11px] text-muted-foreground">Knowledge base currently covers Varanasi.</p>
              </div>

              <div className="space-y-2">
                <Label>Interests</Label>
                <div className="grid grid-cols-2 gap-2">
                  {INTERESTS.map((it) => (
                    <label key={it} className="flex items-center gap-2 text-sm cursor-pointer rounded-lg border bg-card px-2.5 py-2 hover:bg-muted transition-colors">
                      <Checkbox data-testid={`recommendations-interest-${it.toLowerCase().replace(/[^a-z]+/g, "-")}`} checked={interests.includes(it)} onCheckedChange={() => toggleInterest(it)} />
                      <span className="text-xs">{it}</span>
                    </label>
                  ))}
                </div>
              </div>

              <div className="space-y-1.5">
                <Label>Budget</Label>
                <Select value={budget} onValueChange={setBudget}>
                  <SelectTrigger data-testid="recommendations-budget-select"><SelectValue /></SelectTrigger>
                  <SelectContent>{BUDGETS.map((b) => <SelectItem key={b} value={b}>{b}</SelectItem>)}</SelectContent>
                </Select>
              </div>

              <div className="space-y-1.5">
                <Label>Traveller type</Label>
                <Select value={travellerType} onValueChange={setTravellerType}>
                  <SelectTrigger data-testid="recommendations-traveller-select"><SelectValue /></SelectTrigger>
                  <SelectContent>{TRAVELLERS.map((t) => <SelectItem key={t} value={t}>{t}</SelectItem>)}</SelectContent>
                </Select>
              </div>

              <div className="space-y-3">
                <Label>Accessibility</Label>
                <div className="flex items-center justify-between">
                  <span className="text-sm">Wheelchair accessible</span>
                  <Switch data-testid="recommendations-wheelchair-switch" checked={wheelchair} onCheckedChange={setWheelchair} />
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">Senior-citizen friendly</span>
                  <Switch data-testid="recommendations-senior-switch" checked={seniorFriendly} onCheckedChange={setSeniorFriendly} />
                </div>
              </div>

              <Button data-testid="recommendations-submit-button" className="w-full rounded-full" disabled={loading || interests.length === 0} onClick={submit}>
                {loading ? <Loader2 className="animate-spin" size={16} /> : <><Sparkles size={15} className="mr-2" /> Get recommendations</>}
              </Button>
            </CardContent>
          </Card>
        </div>

        <div className="lg:col-span-8">
          {loading && (
            <Card className="shadow-sm"><CardContent className="p-6 space-y-4">
              <div className="flex items-center gap-3 text-sm text-muted-foreground">
                <Loader2 className="animate-spin text-primary" size={16} /> Retrieving candidates → reranking → building grounded recommendations…
              </div>
              <Skeleton className="h-4 w-3/4" /><Skeleton className="h-4 w-2/3" /><Skeleton className="h-4 w-4/5" /><Skeleton className="h-24 w-full" />
            </CardContent></Card>
          )}
          {!loading && !result && (
            <Card className="shadow-sm border-dashed"><CardContent className="p-10 text-center">
              <Sparkles size={28} className="text-primary mx-auto mb-3" />
              <h3 className="font-display font-semibold">Your recommendations will appear here</h3>
              <p className="text-sm text-muted-foreground mt-1.5">Pick interests, budget and accessibility needs — the RAG engine does the rest.</p>
            </CardContent></Card>
          )}
          {result && (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
              <Card className="shadow-sm"><CardContent className="p-6">
                <AnswerBlock result={result} showDebug={false} />
              </CardContent></Card>
            </motion.div>
          )}
        </div>
      </div>
    </div>
  );
}
