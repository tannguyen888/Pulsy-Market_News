import React, { useState, useEffect, useRef } from "react";
import {marketApi} from "@/Api/marketApi";
import { useI18n } from "@/lib/i18n";
import MarketHeader from "@/components/marketpulse/MarketHeader";
import BottomNav from "@/components/marketpulse/BottomNav";
import ChatBubble from "@/components/marketpulse/ChatBubble";
import { generateDailyIdea, seedGreeting, generateChatReply } from "@/lib/aiBot";
import { Send, Loader2 } from "lucide-react";

export default function Chat() {
  const { t } = useI18n();
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [input, setInput] = useState("");
  const scrollRef = useRef(null);

  useEffect(() => {
    const load = async () => {
      const today = new Date().toISOString().slice(0, 10);
      try {
        const msgs = await marketApi.entities.ChatMessage.list("created_date", 200);
        if (msgs.length === 0) {
          await seedGreeting();
          const fresh = await marketApi.entities.ChatMessage.list("created_date", 200);
          setMessages(fresh);
          generateDailyIdea();
        } else {
          setMessages(msgs);
          const hasToday = msgs.some(
            (m) => m.kind === "daily_idea" && new Date(m.created_date).toISOString().slice(0, 10) === today
          );
          if (!hasToday) generateDailyIdea();
        }
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  useEffect(() => {
    const unsub = marketApi.entities.ChatMessage.subscribe((event) => {
      if (event.type === "create") {
        setMessages((prev) => [...prev, event.data]);
      }
    });
    return unsub;
  }, []);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages]);

  const send = async () => {
    const text = input.trim();
    if (!text) return;
    setInput("");
    setSending(true);
    try {
      await marketApi.entities.ChatMessage.create({ role: "user", content: text, kind: "chat" });
      await generateChatReply(text);
    } catch (e) {
      console.error(e);
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="min-h-screen bg-background text-foreground flex flex-col">
      <div className="max-w-lg mx-auto w-full px-4 flex flex-col flex-1">
        <MarketHeader />
        <div className="flex items-center justify-between pb-3">
          <div>
            <h1 className="text-lg font-bold flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              {t("chat.title")}
            </h1>
            <p className="text-xs text-muted-foreground mt-0.5">{t("chat.subtitle")}</p>
          </div>
        </div>

        <div ref={scrollRef} className="flex-1 overflow-y-auto pb-4 min-h-[300px] rounded-3xl bg-card border border-border px-3 py-3">
          {loading ? (
            <div className="flex items-center justify-center py-20">
              <Loader2 className="w-6 h-6 text-primary animate-spin" />
            </div>
          ) : (
            messages.map((m) => <ChatBubble key={m.id} message={m} />)
          )}
        </div>

        <div className="sticky bottom-0 pb-24 pt-2 bg-gradient-to-t from-background via-background to-transparent">
          <div className="flex items-center gap-2 bg-card border border-border rounded-full pl-4 pr-1.5 py-1.5 shadow-sm">
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && send()}
              placeholder={t("chat.placeholder")}
              className="flex-1 bg-transparent text-sm outline-none placeholder:text-muted-foreground"
            />
            <button
              onClick={send}
              disabled={sending || !input.trim()}
              className="w-9 h-9 rounded-full bg-foreground text-background flex items-center justify-center disabled:opacity-40"
            >
              {sending ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
            </button>
          </div>
        </div>
      </div>
      <BottomNav />
    </div>
  );
}
