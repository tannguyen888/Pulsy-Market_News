import React from "react";
import { Link, useLocation } from "react-router-dom";
import { Sparkles, LineChart, MessageCircle, Bookmark, LayoutDashboard } from "lucide-react";
import { useI18n } from "@/lib/i18n";

export default function BottomNav() {
  const location = useLocation();
  const { t } = useI18n();

  const tabs = [
    { path: "/dashboard", icon: LayoutDashboard, label: t("nav.dashboard") },
    { path: "/", icon: Sparkles, label: t("nav.discover") },
    { path: "/market", icon: LineChart, label: t("nav.market") },
    { path: "/chat", icon: MessageCircle, label: t("nav.chat") },
    { path: "/bookmarks", icon: Bookmark, label: t("nav.bookmarks") },
  ];

  return (
    <nav className="fixed bottom-0 left-0 right-0 z-50 bg-background/85 backdrop-blur-xl border-t border-border">
      <div className="max-w-lg mx-auto grid grid-cols-5">
        {tabs.map(({ path, icon: Icon, label }) => {
          const isActive = location.pathname === path;
          return (
            <Link
              key={path}
              to={path}
              className="relative flex flex-col items-center gap-1 py-2.5"
            >
              {isActive && (
                <span className="absolute top-0 h-0.5 w-8 rounded-full bg-primary" />
              )}
              <span
                className={`p-1.5 rounded-lg transition-colors ${
                  isActive ? "bg-primary/10 text-primary" : "text-muted-foreground"
                }`}
              >
                <Icon className="w-4 h-4" strokeWidth={isActive ? 2.4 : 1.6} />
              </span>
              <span
                className={`text-[10px] transition-colors ${
                  isActive ? "text-primary font-semibold" : "text-muted-foreground"
                }`}
              >
                {label}
              </span>
            </Link>
          );
        })}
      </div>
    </nav>
  );
}
