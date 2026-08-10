import React from "react";
import { CATEGORIES } from "@/lib/constants";
import { useI18n } from "@/lib/i18n";
import { LayoutGrid, TrendingUp, Gem, ArrowLeftRight } from "lucide-react";
import { motion } from "framer-motion";

const iconMap = {
  LayoutGrid,
  TrendingUp,
  Bitcoin: () => <span className="text-sm font-bold">₿</span>,
  Gem,
  ArrowLeftRight,
};

export default function CategoryTabs({ active, onChange }) {
  const { t } = useI18n();

  return (
    <div className="flex gap-2 overflow-x-auto pb-1 scrollbar-hide">
      {CATEGORIES.map((cat) => {
        const isActive = active === cat.key;
        const Icon = iconMap[cat.icon];
        return (
          <button
            key={cat.key}
            onClick={() => onChange(cat.key)}
            className={`relative flex items-center gap-1.5 px-4 py-2 rounded-full text-sm font-medium whitespace-nowrap transition-all ${
              isActive ? "text-white" : "text-zinc-500 hover:text-zinc-300"
            }`}
          >
            {isActive && (
              <motion.div
                layoutId="activeTab"
                className="absolute inset-0 bg-white/10 border border-white/20 rounded-full"
                transition={{ type: "spring", bounce: 0.2, duration: 0.5 }}
              />
            )}
            <span className="relative z-10 flex items-center gap-1.5">
              {Icon && <Icon className="w-3.5 h-3.5" />}
              {t(cat.labelKey)}
            </span>
          </button>
        );
      })}
    </div>
  );
}
