import React, { useState } from "react";
import { motion } from "framer-motion";
import { CalendarDays, Copy, Loader2, Route } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Checkbox } from "@/components/ui/checkbox";
import { Switch } from "@/components/ui/switch";
import { Skeleton } from "@/components/ui/skeleton";
import { toast } from "sonner";
import { api } from "@/lib/api";
import { AnswerBlock } from "@/components/AnswerBlock";

const INTERESTS = ["Spiritual", "History", "Photography", "Food", "Nature", "Shopping", "Culture & Festivals"];
const BUDGETS = ["Budget", "Mid-range", "Luxury"];
const TRAVELLERS = ["Solo", "Couple", "Family with kids", "Senior citizens", "Group of friends"];

export default function ItineraryPage() {
  const [days, setDays] = useState("2");
  const [interests, setInterests] = useState(["Spiritual", "Food"]);
  const [budget, setBudget] = useState("Mid-range");
  const [travellerType, setTravellerType] = useState("Couple");
  const [wheelchair, setWheelchair] = useState(false);
  const [startingPoint, setStartingPoint] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const toggleInterest = (it) =>
    setInterests((prev) => (prev.includes(it) ? prev.filter((x) => x !== it) : [...prev, it]));

  const submit = async () => {
    setLoading(true);
    setResult(null);
    try {
      const { data } = await api.post("/itinerary", {
        destination: "Varanasi",
        days: parseInt(days, 10),
        interests,
        budget,
        traveller_type: travellerType,
        accessibility: wheelchair ? ["wheelchair accessible"] : [],
        starting_point: startingPoint || null,
      });
      setResult(data);
    } catch (err) {
      toast.error(err.response?.data?.detail || "Could not generate itinerary");
    } finally {
      setLoading(false);
    }
  };

  const copyItinerary = () => {
    if (result?.answer) {
      navigator.clipboard.writeText(result.answer);
      toast.success("Itinerary copied to clipboard");
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <h1 className="font-display text-2xl font-semibold tracking-tight">Day-wise Itinerary Planner</h1>
      <p className="text-sm text-muted-foreground mt-1">Morning / afternoon / evening plans grounded in real distances, timings and tips.</p>

      <div className="grid lg:grid-cols-12 gap-6 mt-7">
        <div className="lg:col-span-4">
          <Card className="shadow-sm sticky top-24">
            <CardHeader className="pb-3"><CardTitle className="font-display text-base">Trip details</CardTitle></CardHeader>
            <CardContent className="space-y-5">
              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1.5">
                  <Label>Days</Label>
                  <Select value={days} onValueChange={setDays}>
                    <SelectTrigger data-testid="itinerary-days-select"><SelectValue /></SelectTrigger>
                    <SelectContent>{[1, 2, 3, 4, 5].map((d) => <SelectItem key={d} value={String(d)}>{d} {d === 1 ? "day" : "days"}</SelectItem>)}</SelectContent>
                  </Select>
                </div>
                <div className="space-y-1.5">
                  <Label>Budget</Label>
                  <Select value={budget} onValueChange={setBudget}>
                    <SelectTrigger data-testid="itinerary-budget-select"><SelectValue /></SelectTrigger>
                    <SelectContent>{BUDGETS.map((b) => <SelectItem key={b} value={b}>{b}</SelectItem>)}</SelectContent>
                  </Select>
                </div>
              </div>

              <div className="space-y-2">
                <Label>Interests</Label>
                <div className="grid grid-cols-2 gap-2">
                  {INTERESTS.map((it) => (
                    <label key={it} className="flex items-center gap-2 text-sm cursor-pointer rounded-lg border bg-card px-2.5 py-2 hover:bg-muted transition-colors">
                      <Checkbox data-testid={`itinerary-interest-${it.toLowerCase().replace(/[^a-z]+/g, "-")}`} checked={interests.includes(it)} onCheckedChange={() => toggleInterest(it)} />
                      <span className="text-xs">{it}</span>
                    </label>
                  ))}
                </div>
              </div>

              <div className="space-y-1.5">
                <Label>Traveller type</Label>
                <Select value={travellerType} onValueChange={setTravellerType}>
                  <SelectTrigger data-testid="itinerary-traveller-select"><SelectValue /></SelectTrigger>
                  <SelectContent>{TRAVELLERS.map((t) => <SelectItem key={t} value={t}>{t}</SelectItem>)}</SelectContent>
                </Select>
              </div>

              <div className="space-y-1.5">
                <Label>Starting point (optional)</Label>
                <Input data-testid="itinerary-starting-point-input" placeholder="e.g. hotel near Assi Ghat" value={startingPoint} onChange={(e) => setStartingPoint(e.target.value)} />
              </div>

              <div className="flex items-center justify-between">
                <span className="text-sm">Wheelchair accessible plan</span>
                <Switch data-testid="itinerary-wheelchair-switch" checked={wheelchair} onCheckedChange={setWheelchair} />
              </div>

              <Button data-testid="itinerary-generate-button" className="w-full rounded-full" disabled={loading} onClick={submit}>
                {loading ? <Loader2 className="animate-spin" size={16} /> : <><Route size={15} className="mr-2" /> Generate itinerary</>}
              </Button>
            </CardContent>
          </Card>
        </div>

        <div className="lg:col-span-8">
          {loading && (
            <Card className="shadow-sm"><CardContent className="p-6 space-y-4">
              <div className="flex items-center gap-3 text-sm text-muted-foreground">
                <Loader2 className="animate-spin text-primary" size={16} /> Building your grounded day-wise plan (retrieval → rerank → LLM)… typically 20–40s
              </div>
              <Skeleton className="h-4 w-2/3" /><Skeleton className="h-24 w-full" /><Skeleton className="h-24 w-full" />
            </CardContent></Card>
          )}
          {!loading && !result && (
            <Card className="shadow-sm border-dashed"><CardContent className="p-10 text-center">
              <CalendarDays size={28} className="text-primary mx-auto mb-3" />
              <h3 className="font-display font-semibold">Your itinerary will appear here</h3>
              <p className="text-sm text-muted-foreground mt-1.5">Set your trip details and generate a practical, source-grounded plan.</p>
            </CardContent></Card>
          )}
          {result && (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
              <Card className="shadow-sm">
                <CardHeader className="flex flex-row items-center justify-between pb-2">
                  <CardTitle className="font-display text-base">Your {days}-day Varanasi plan</CardTitle>
                  <Button data-testid="itinerary-copy-button" variant="outline" size="sm" className="rounded-full" onClick={copyItinerary}>
                    <Copy size={13} className="mr-1.5" /> Copy
                  </Button>
                </CardHeader>
                <CardContent>
                  <AnswerBlock result={result} showDebug={false} />
                </CardContent>
              </Card>
            </motion.div>
          )}
        </div>
      </div>
    </div>
  );
}
