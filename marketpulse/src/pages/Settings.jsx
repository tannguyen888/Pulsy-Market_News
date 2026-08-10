import React, { useState, useEffect } from "react";
import { marketApi } from "@/Api/marketApi";
import { useI18n } from "@/lib/i18n";
import BottomNav from "@/components/marketpulse/BottomNav";
import { Switch } from "@/components/ui/switch";
import { Label } from "@/components/ui/label";
import { Input } from "@/components/ui/input";
import { Bell, TrendingUp, Gem, ArrowLeftRight, Zap, Moon, Loader2, Check } from "lucide-react";
import { useToast } from "@/components/ui/use-toast";

export default function Settings() {
  const { t } = useI18n();
  const { toast } = useToast();
  const [prefs, setPrefs] = useState(null);
  const [prefsId, setPrefsId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  const categories = [
    { key: "stocks_enabled", labelKey: "cat.stocks", icon: TrendingUp, color: "text-emerald-400" },
    { key: "crypto_enabled", labelKey: "cat.crypto", icon: () => <span className="text-sm font-bold text-orange-400">₿</span>, color: "text-orange-400" },
    { key: "gold_enabled", labelKey: "cat.gold", icon: Gem, color: "text-yellow-400" },
    { key: "forex_enabled", labelKey: "cat.forex", icon: ArrowLeftRight, color: "text-blue-400" },
  ];

  useEffect(() => {
    const load = async () => {
      try {
        const existing = await marketApi.entities.NotificationPreference.list("-created_date", 1);
        if (existing.length > 0) {
          setPrefs(existing[0]);
          setPrefsId(existing[0].id);
        } else {
          setPrefs({
            stocks_enabled: true,
            crypto_enabled: true,
            gold_enabled: true,
            forex_enabled: true,
            breaking_only: false,
            quiet_hours_start: "22:00",
            quiet_hours_end: "07:00",
          });
        }
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const updatePref = (key, value) => {
    setPrefs((prev) => ({ ...prev, [key]: value }));
  };

  const save = async () => {
    setSaving(true);
    try {
      const data = {
        stocks_enabled: prefs.stocks_enabled,
        crypto_enabled: prefs.crypto_enabled,
        gold_enabled: prefs.gold_enabled,
        forex_enabled: prefs.forex_enabled,
        breaking_only: prefs.breaking_only,
        quiet_hours_start: prefs.quiet_hours_start,
        quiet_hours_end: prefs.quiet_hours_end,
      };
      if (prefsId) {
        await marketApi.entities.NotificationPreference.update(prefsId, data);
      } else {
        const created = await marketApi.entities.NotificationPreference.create(data);
        setPrefsId(created.id);
      }
      toast({ title: t("settings.saved"), description: t("settings.savedHint") });
    } catch (e) {
      console.error(e);
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-zinc-950 flex items-center justify-center">
        <Loader2 className="w-6 h-6 text-zinc-500 animate-spin" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-zinc-950 text-white">
      <div className="max-w-lg mx-auto px-4 pb-24">
        <div className="py-4">
          <h1 className="text-lg font-bold">{t("settings.title")}</h1>
          <p className="text-xs text-zinc-500 mt-0.5">{t("settings.subtitle")}</p>
        </div>

        <div className="bg-zinc-900/60 border border-zinc-800/80 rounded-2xl p-1 mb-4">
          <div className="px-4 py-3 border-b border-zinc-800/50">
            <h2 className="text-sm font-semibold flex items-center gap-2">
              <Bell className="w-4 h-4 text-zinc-400" />
              {t("settings.categories")}
            </h2>
          </div>
          {categories.map(({ key, labelKey, icon: Icon, color }) => (
            <div key={key} className="flex items-center justify-between px-4 py-3.5">
              <div className="flex items-center gap-3">
                <span className={color}><Icon className="w-4 h-4" /></span>
                <Label className="text-sm text-zinc-200 cursor-pointer">{t(labelKey)}</Label>
              </div>
              <Switch checked={prefs[key]} onCheckedChange={(v) => updatePref(key, v)} />
            </div>
          ))}
        </div>

        <div className="bg-zinc-900/60 border border-zinc-800/80 rounded-2xl p-1 mb-4">
          <div className="flex items-center justify-between px-4 py-3.5">
            <div className="flex items-center gap-3">
              <Zap className="w-4 h-4 text-red-400" />
              <div>
                <Label className="text-sm text-zinc-200 cursor-pointer">{t("settings.breakingOnly")}</Label>
                <p className="text-[11px] text-zinc-500 mt-0.5">{t("settings.breakingOnlyHint")}</p>
              </div>
            </div>
            <Switch checked={prefs.breaking_only} onCheckedChange={(v) => updatePref("breaking_only", v)} />
          </div>
        </div>

        <div className="bg-zinc-900/60 border border-zinc-800/80 rounded-2xl p-1 mb-6">
          <div className="px-4 py-3 border-b border-zinc-800/50">
            <h2 className="text-sm font-semibold flex items-center gap-2">
              <Moon className="w-4 h-4 text-zinc-400" />
              {t("settings.quietHours")}
            </h2>
            <p className="text-[11px] text-zinc-500 mt-0.5">{t("settings.quietHoursHint")}</p>
          </div>
          <div className="flex items-center gap-4 px-4 py-4">
            <div className="flex-1">
              <Label className="text-[11px] text-zinc-500 mb-1.5 block">{t("settings.from")}</Label>
              <Input
                type="time"
                value={prefs.quiet_hours_start || "22:00"}
                onChange={(e) => updatePref("quiet_hours_start", e.target.value)}
                className="bg-zinc-800 border-zinc-700 text-white text-sm h-10"
              />
            </div>
            <div className="flex-1">
              <Label className="text-[11px] text-zinc-500 mb-1.5 block">{t("settings.to")}</Label>
              <Input
                type="time"
                value={prefs.quiet_hours_end || "07:00"}
                onChange={(e) => updatePref("quiet_hours_end", e.target.value)}
                className="bg-zinc-800 border-zinc-700 text-white text-sm h-10"
              />
            </div>
          </div>
        </div>

        <button
          onClick={save}
          disabled={saving}
          className="w-full py-3 rounded-xl bg-white text-zinc-950 font-semibold text-sm hover:bg-zinc-100 transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
        >
          {saving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Check className="w-4 h-4" />}
          {t("settings.save")}
        </button>
      </div>
      <BottomNav />
    </div>
  );
}
