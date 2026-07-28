import React from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { Compass, LogOut, ShieldCheck } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { useAuth } from "@/context/AuthContext";

const links = [
  { to: "/chat", label: "Ask AI" },
  { to: "/recommendations", label: "Recommendations" },
  { to: "/itinerary", label: "Itinerary" },
];

export const NavBar = () => {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();

  return (
    <header className="sticky top-0 z-40 bg-background border-b shadow-sm">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <Link to="/" data-testid="nav-logo-link" className="flex items-center gap-2">
          <span className="w-9 h-9 rounded-xl bg-primary text-primary-foreground flex items-center justify-center">
            <Compass size={20} />
          </span>
          <span className="font-display font-semibold text-lg tracking-tight">Kashi Compass</span>
        </Link>

        {user && (
          <nav className="hidden md:flex items-center gap-1">
            {links.map((l) => (
              <Link key={l.to} to={l.to} data-testid={`nav-${l.label.toLowerCase().replace(/\s/g, "-")}-link`}>
                <Button variant={location.pathname === l.to ? "secondary" : "ghost"} className="rounded-full text-sm">
                  {l.label}
                </Button>
              </Link>
            ))}
            {user.role === "admin" && (
              <Link to="/admin" data-testid="nav-admin-link">
                <Button variant={location.pathname.startsWith("/admin") ? "secondary" : "ghost"} className="rounded-full text-sm gap-1.5">
                  <ShieldCheck size={15} /> Admin
                </Button>
              </Link>
            )}
          </nav>
        )}

        <div className="flex items-center gap-3">
          {user ? (
            <>
              <div className="hidden sm:flex items-center gap-2">
                <span className="text-sm text-muted-foreground">{user.name}</span>
                <Badge variant="outline" className="rounded-full capitalize">{user.role}</Badge>
              </div>
              <Button data-testid="nav-logout-button" variant="ghost" size="icon" aria-label="Log out" onClick={() => { logout(); navigate("/"); }}>
                <LogOut size={17} />
              </Button>
            </>
          ) : (
            <Link to="/auth" data-testid="nav-login-link">
              <Button className="rounded-full px-5">Sign in</Button>
            </Link>
          )}
        </div>
      </div>
      {user && (
        <div className="md:hidden border-t px-3 py-1.5 flex gap-1 overflow-x-auto scrollbar-thin bg-background">
          {links.concat(user.role === "admin" ? [{ to: "/admin", label: "Admin" }] : []).map((l) => (
            <Link key={l.to} to={l.to}>
              <Button variant={location.pathname === l.to ? "secondary" : "ghost"} size="sm" className="rounded-full whitespace-nowrap">
                {l.label}
              </Button>
            </Link>
          ))}
        </div>
      )}
    </header>
  );
};
