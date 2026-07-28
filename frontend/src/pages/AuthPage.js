import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Compass, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Card, CardContent } from "@/components/ui/card";
import { toast } from "sonner";
import { useAuth } from "@/context/AuthContext";

export default function AuthPage() {
  const { login, register } = useAuth();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [loginForm, setLoginForm] = useState({ email: "", password: "" });
  const [regForm, setRegForm] = useState({ name: "", email: "", password: "" });

  const go = (user) => navigate(user.role === "admin" ? "/admin" : "/chat");

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const user = await login(loginForm.email, loginForm.password);
      toast.success(`Welcome back, ${user.name || user.email}!`);
      go(user);
    } catch (err) {
      toast.error(err.response?.data?.detail || "Login failed");
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const user = await register(regForm.name, regForm.email, regForm.password);
      toast.success("Account created — happy travels!");
      go(user);
    } catch (err) {
      toast.error(err.response?.data?.detail || "Registration failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-[calc(100vh-4rem)] grid lg:grid-cols-2">
      <div className="hidden lg:flex flex-col justify-between bg-secondary border-r p-10">
        <div className="flex items-center gap-2">
          <span className="w-9 h-9 rounded-xl bg-primary text-primary-foreground flex items-center justify-center"><Compass size={20} /></span>
          <span className="font-display font-semibold text-lg">Kashi Compass</span>
        </div>
        <div>
          <h1 className="font-display text-3xl font-semibold tracking-tight leading-tight">Grounded travel intelligence for Varanasi.</h1>
          <p className="text-muted-foreground mt-4 leading-7 max-w-md">
            Sign in to ask questions, get personalised recommendations and generate day-wise itineraries — every answer cited from a curated tourism knowledge base.
          </p>
        </div>
        <p className="text-xs text-muted-foreground">Tourist accounts see the travel assistant · Admin accounts also get the AI engineering dashboard with Langfuse observability.</p>
      </div>

      <div className="flex items-center justify-center p-6">
        <Card className="w-full max-w-md shadow-md">
          <CardContent className="p-6 sm:p-8">
            <h2 className="font-display text-xl font-semibold mb-1">Welcome</h2>
            <p className="text-sm text-muted-foreground mb-6">Sign in or create a free traveller account.</p>
            <Tabs defaultValue="login">
              <TabsList className="grid grid-cols-2 w-full rounded-full">
                <TabsTrigger data-testid="auth-login-tab" value="login" className="rounded-full">Sign in</TabsTrigger>
                <TabsTrigger data-testid="auth-register-tab" value="register" className="rounded-full">Create account</TabsTrigger>
              </TabsList>

              <TabsContent value="login">
                <form onSubmit={handleLogin} className="space-y-4 mt-5">
                  <div className="space-y-1.5">
                    <Label htmlFor="login-email">Email</Label>
                    <Input data-testid="auth-login-email-input" id="login-email" type="email" required placeholder="you@example.com"
                      value={loginForm.email} onChange={(e) => setLoginForm({ ...loginForm, email: e.target.value })} />
                  </div>
                  <div className="space-y-1.5">
                    <Label htmlFor="login-password">Password</Label>
                    <Input data-testid="auth-login-password-input" id="login-password" type="password" required placeholder="••••••••"
                      value={loginForm.password} onChange={(e) => setLoginForm({ ...loginForm, password: e.target.value })} />
                  </div>
                  <Button data-testid="auth-login-submit-button" type="submit" className="w-full rounded-full" disabled={loading}>
                    {loading ? <Loader2 className="animate-spin" size={16} /> : "Sign in"}
                  </Button>
                </form>
                <p className="text-[11px] text-muted-foreground mt-4 text-center">Admin demo: admin@tourism.ai / Admin@123</p>
              </TabsContent>

              <TabsContent value="register">
                <form onSubmit={handleRegister} className="space-y-4 mt-5">
                  <div className="space-y-1.5">
                    <Label htmlFor="reg-name">Full name</Label>
                    <Input data-testid="auth-register-name-input" id="reg-name" required minLength={2} placeholder="Aarav Sharma"
                      value={regForm.name} onChange={(e) => setRegForm({ ...regForm, name: e.target.value })} />
                  </div>
                  <div className="space-y-1.5">
                    <Label htmlFor="reg-email">Email</Label>
                    <Input data-testid="auth-register-email-input" id="reg-email" type="email" required placeholder="you@example.com"
                      value={regForm.email} onChange={(e) => setRegForm({ ...regForm, email: e.target.value })} />
                  </div>
                  <div className="space-y-1.5">
                    <Label htmlFor="reg-password">Password</Label>
                    <Input data-testid="auth-register-password-input" id="reg-password" type="password" required minLength={6} placeholder="min 6 characters"
                      value={regForm.password} onChange={(e) => setRegForm({ ...regForm, password: e.target.value })} />
                  </div>
                  <Button data-testid="auth-register-submit-button" type="submit" className="w-full rounded-full" disabled={loading}>
                    {loading ? <Loader2 className="animate-spin" size={16} /> : "Create account"}
                  </Button>
                </form>
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
