export const LOGO_URL = "https://media.base44.com/images/public/6a46fd8de72daa6c618a8147/bd81f714d_generated_image.png";

export const CATEGORIES = [
  { key: "all", labelKey: "cat.all", icon: "LayoutGrid", color: "text-emerald-600", bg: "bg-emerald-500/15", border: "border-emerald-500/30", badge: "bg-emerald-500/20 text-emerald-700" },
  { key: "stocks", labelKey: "cat.stocks", icon: "TrendingUp", color: "text-red-600", bg: "bg-red-500/15", border: "border-red-500/30", badge: "bg-red-500/20 text-red-700" },
  { key: "crypto", labelKey: "cat.crypto", icon: "Bitcoin", color: "text-amber-600", bg: "bg-amber-500/15", border: "border-amber-500/30", badge: "bg-amber-500/20 text-amber-700" },
  { key: "gold", labelKey: "cat.gold", icon: "Gem", color: "text-yellow-700", bg: "bg-yellow-500/15", border: "border-yellow-500/30", badge: "bg-yellow-500/20 text-yellow-800" },
  { key: "forex", labelKey: "cat.forex", icon: "ArrowLeftRight", color: "text-orange-700", bg: "bg-orange-500/15", border: "border-orange-500/30", badge: "bg-orange-500/20 text-orange-700" },
];

export const PRIORITY_STYLES = {
  breaking: { class: "bg-red-500/20 text-red-700 border-red-500/30" },
  high: { class: "bg-amber-500/20 text-amber-800 border-amber-500/30" },
  normal: { class: "" },
};

export const SENTIMENT_STYLES = {
  bullish: { icon: "TrendingUp", class: "text-emerald-600" },
  bearish: { icon: "TrendingDown", class: "text-red-600" },
  neutral: { icon: "Minus", class: "text-stone-500" },
};

export function getCategoryConfig(key) {
  return CATEGORIES.find((c) => c.key === key) || CATEGORIES[0];
}