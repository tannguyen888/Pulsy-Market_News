import React from "react";
import { Link } from "react-router-dom";
import { useI18n } from "@/lib/i18n";
import { LOGO_URL } from "@/lib/constants";
import { Settings } from "lucide-react";

export default function MarketHeader() {
  const { t, lang, setLang } = useI18n();

  return (
    <header className="flex items-center justify-between py-3">
      <div className="flex items-center gap-2.5 bg-foreground text-background rounded-full pl-1.5 pr-4 py-1.5 shadow-sm">
        <div className="w-8 h-8 rounded-full overflow-hidden ring-2 ring-background/20">
          <img src={LOGO_URL} alt="MarketPulse" className="w-full h-full object-cover" />
        </div>
        <div className="leading-none">
          <h1 className="text-sm font-bold tracking-tight">{t("app.name")}</h1>
          <p className="text-[9px] text-background/55 mt-0.5 tracking-wide">{t("app.tagline")}</p>
        </div>
      </div>

      <div className="flex items-center gap-2">
        <div className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-full bg-foreground text-background">
          <span className="relative flex w-1.5 h-1.5">
            <span className="absolute inline-flex w-full h-full rounded-full bg-background opacity-70 animate-ping" />
            <span className="relative inline-flex w-1.5 h-1.5 rounded-full bg-background" />
          </span>
          <span className="text-[10px] font-bold">{t("common.live")}</span>
        </div>

        <div className="flex items-center bg-card border border-border rounded-full p-0.5">
          {["vi", "en"].map((l) => (
            <button
              key={l}
              onClick={() => setLang(l)}
              className={`px-1.5 py-1 rounded-full text-[9px] font-bold tracking-wide transition-all ${
                lang === l ? "bg-foreground text-background" : "text-muted-foreground hover:text-foreground"
              }`}
            >
              {l.toUpperCase()}
            </button>
          ))}
        </div>

        <Link to="/settings" className="p-1.5 rounded-full bg-card border border-border hover:border-foreground/30 transition-colors">
          <Settings className="w-4 h-4 text-foreground" />
        </Link>
      </div>
    </header>
  );
}