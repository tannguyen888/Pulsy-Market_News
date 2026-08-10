import React, { createContext, useContext, useState, useEffect } from "react";
import moment from "moment";
import "moment/locale/vi";

const translations = {
  vi: {
    app: { name: "MarketPulse", tagline: "Tin tức tài chính AI" },
    nav: { news: "Tin tức", discover: "Khám phá", market: "Thị trường", chat: "Tin nhắn", bookmarks: "Đã lưu", settings: "Cài đặt", dashboard: "Danh mục" },
    cat: { all: "Tất cả", stocks: "Chứng khoán", crypto: "Crypto", gold: "Vàng", forex: "Forex" },
    priority: { breaking: "BREAKING", high: "Quan trọng", normal: "" },
    sentiment: { bullish: "Tăng", bearish: "Giảm", neutral: "Trung lập" },
    common: { live: "LIVE", "24h": "24h" },
    home: { noNews: "Chưa có tin tức", noNewsHint: "Tin tức mới sẽ xuất hiện tại đây" },
    bookmarks: {
      title: "Đã lưu",
      count: "{count} bài viết",
      noBookmarks: "Chưa có bài viết đã lưu",
      noBookmarksHint: "Nhấn biểu tượng bookmark để lưu tin",
    },
    article: { aiSummary: "Tóm tắt AI", tags: "Từ khóa", notFound: "Không tìm thấy bài viết", back: "Quay lại" },
    settings: {
      title: "Cài đặt thông báo",
      subtitle: "Tùy chỉnh thông báo theo sở thích",
      categories: "Danh mục thông báo",
      breakingOnly: "Chỉ tin breaking",
      breakingOnlyHint: "Chỉ nhận thông báo cho tin quan trọng nhất",
      quietHours: "Giờ yên tĩnh",
      quietHoursHint: "Không nhận thông báo trong khoảng thời gian này",
      from: "Từ",
      to: "Đến",
      save: "Lưu cài đặt",
      saved: "Đã lưu cài đặt",
      savedHint: "Thông báo sẽ được cập nhật theo tùy chọn mới.",
    },
    discover: {
      title: "Khám phá",
      hint: "Quẹt phải để lưu • Quẹt trái để bỏ qua",
      empty: "Đã xem hết tin!",
      emptyHint: "Chọn danh mục khác hoặc quẹt lại",
      skip: "Bỏ qua",
      save: "Lưu",
      saved: "Đã lưu tin",
      recSent: "Pulse AI đang phân tích...",
      price: "Giá",
      change: "24h",
      aiInsight: "Phân tích tự động",
    },
    pulse: {
      title: "Market Pulse",
      score: "Chỉ số cảm xúc",
      dailyChange: "Biến động hôm nay",
      bullish: "Tích cực",
      bearish: "Tiêu cực",
      neutral: "Trung tính",
    },
    quick: {
      discover: "Khám phá",
      market: "Thị trường",
      chat: "Hỏi AI",
      bookmarks: "Đã lưu",
    },
    signal: {
      title: "Tín hiệu giao dịch",
      subtitle: "Dựa trên động lượng giá",
      buy: "MUA",
      sell: "BÁN",
      hold: "NẮM GIỮ",
      confidence: "Độ tin cậy",
    },
    dashboard: {
      title: "Danh mục",
      subtitle: "Theo dõi tài sản từ tin đã lưu",
      totalTracked: "Đang theo dõi",
      totalValue: "Giá trị danh mục",
      weeklyChange: "Biến động tuần",
      holdings: "Khoản nắm giữ",
      weeklyComparison: "Hiệu suất tuần",
      last7days: "7 ngày qua",
      noHoldings: "Chưa có tài sản nào",
      noHoldingsHint: "Lưu bài viết để theo dõi tài sản tại đây",
      performance: "Hiệu suất",
      positions: "tin tức",
    },
    market: {
      title: "Thị trường",
      subtitle: "Giá realtime qua AI",
      loading: "Đang tải dữ liệu thị trường...",
      error: "Không tải được dữ liệu. Thử lại nhé.",
      refresh: "Làm mới",
      groups: { stock: "Cổ phiếu", crypto: "Crypto", index: "Chỉ số", commodity: "Hàng hóa" },
    },
    chat: {
      title: "Tin nhắn",
      subtitle: "Pulse AI",
      placeholder: "Hỏi Pulse AI về tài chính...",
      analyzing: "Pulse AI đang phân tích tin bạn vừa lưu...",
      send: "Gửi",
    },
  },
  en: {
    app: { name: "MarketPulse", tagline: "AI Financial News" },
    nav: { news: "News", discover: "Discover", market: "Market", chat: "Chat", bookmarks: "Saved", settings: "Settings", dashboard: "Portfolio" },
    cat: { all: "All", stocks: "Stocks", crypto: "Crypto", gold: "Gold", forex: "Forex" },
    priority: { breaking: "BREAKING", high: "Important", normal: "" },
    sentiment: { bullish: "Bullish", bearish: "Bearish", neutral: "Neutral" },
    common: { live: "LIVE", "24h": "24h" },
    home: { noNews: "No news yet", noNewsHint: "New articles will appear here" },
    bookmarks: {
      title: "Saved",
      count: "{count} articles",
      noBookmarks: "No saved articles",
      noBookmarksHint: "Tap the bookmark icon to save news",
    },
    article: { aiSummary: "AI Summary", tags: "Tags", notFound: "Article not found", back: "Back" },
    settings: {
      title: "Notification Settings",
      subtitle: "Customize alerts to your preference",
      categories: "Notification Categories",
      breakingOnly: "Breaking only",
      breakingOnlyHint: "Only receive alerts for the most important news",
      quietHours: "Quiet Hours",
      quietHoursHint: "No notifications during this period",
      from: "From",
      to: "To",
      save: "Save Settings",
      saved: "Settings saved",
      savedHint: "Notifications will follow your new preferences.",
    },
    discover: {
      title: "Discover",
      hint: "Swipe right to save • Swipe left to skip",
      empty: "You're all caught up!",
      emptyHint: "Pick another category or swipe again",
      skip: "Skip",
      save: "Save",
      saved: "Article saved",
      recSent: "Pulse AI is analyzing...",
      price: "Price",
      change: "24h",
      aiInsight: "Auto insight",
    },
    pulse: {
      title: "Market Pulse",
      score: "Sentiment Index",
      dailyChange: "Today's change",
      bullish: "Bullish",
      bearish: "Bearish",
      neutral: "Neutral",
    },
    quick: {
      discover: "Discover",
      market: "Market",
      chat: "Ask AI",
      bookmarks: "Saved",
    },
    signal: {
      title: "Trading Signals",
      subtitle: "Based on price momentum",
      buy: "BUY",
      sell: "SELL",
      hold: "HOLD",
      confidence: "Confidence",
    },
    dashboard: {
      title: "Portfolio",
      subtitle: "Track assets from saved news",
      totalTracked: "Tracked",
      totalValue: "Portfolio value",
      weeklyChange: "Weekly change",
      holdings: "Holdings",
      weeklyComparison: "Weekly performance",
      last7days: "Last 7 days",
      noHoldings: "No assets yet",
      noHoldingsHint: "Save articles to track assets here",
      performance: "Performance",
      positions: "signals",
    },
    market: {
      title: "Market",
      subtitle: "Realtime prices via AI",
      loading: "Loading market data...",
      error: "Couldn't load data. Try again.",
      refresh: "Refresh",
      groups: { stock: "Stocks", crypto: "Crypto", index: "Indices", commodity: "Commodities" },
    },
    chat: {
      title: "Chat",
      subtitle: "Pulse AI",
      placeholder: "Ask Pulse AI about finance...",
      analyzing: "Pulse AI is analyzing the article you just saved...",
      send: "Send",
    },
  },
};

const I18nContext = createContext(null);

export function I18nProvider({ children }) {
  const [lang, setLang] = useState(() => {
    try {
      return localStorage.getItem("mp_lang") || "vi";
    } catch {
      return "vi";
    }
  });

  useEffect(() => {
    try {
      localStorage.setItem("mp_lang", lang);
    } catch {}
    moment.locale(lang === "vi" ? "vi" : "en");
  }, [lang]);

  const t = (key) => {
    const parts = key.split(".");
    let val = translations[lang];
    for (const p of parts) val = val?.[p];
    return val ?? key;
  };

  const tt = (key, vars) => {
    let s = t(key);
    if (vars) for (const k in vars) s = s.replace(`{${k}}`, vars[k]);
    return s;
  };

  return (
    <I18nContext.Provider value={{ lang, setLang, t, tt }}>
      {children}
    </I18nContext.Provider>
  );
}

export function useI18n() {
  const ctx = useContext(I18nContext);
  if (!ctx) return { lang: "vi", setLang: () => {}, t: (k) => k, tt: (k) => k };
  return ctx;
}
