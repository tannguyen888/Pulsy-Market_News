import React, { useState, useEffect } from "react";
import { marketApi } from "@/Api/marketApi";
import { useNavigate } from "react-router-dom";
import { useI18n } from "@/lib/i18n";
import MarketHeader from "@/components/marketpulse/MarketHeader";
import NewsCard from "@/components/marketpulse/NewsCard";
import BottomNav from "@/components/marketpulse/BottomNav";
import { Bookmark, Loader2 } from "lucide-react";

export default function Bookmarks() {
  const navigate = useNavigate();
  const { t, tt } = useI18n();
  const [articles, setArticles] = useState([]);
  const [bookmarks, setBookmarks] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      try {
        const bks = await marketApi.entities.Bookmark.list("-created_date");
        setBookmarks(bks);
        if (bks.length > 0) {
          const allArticles = await marketApi.entities.NewsArticle.list("-created_date", 100);
          const bookmarkIds = new Set(bks.map((b) => b.article_id));
          setArticles(allArticles.filter((a) => bookmarkIds.has(a.id)));
        }
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const bookmarkIds = new Set(bookmarks.map((b) => b.article_id));

  const toggleBookmark = async (articleId) => {
    const existing = bookmarks.find((b) => b.article_id === articleId);
    if (existing) {
      await marketApi.entities.Bookmark.delete(existing.id);
      setBookmarks((prev) => prev.filter((b) => b.id !== existing.id));
      setArticles((prev) => prev.filter((a) => a.id !== articleId));
    }
  };

  return (
    <div className="min-h-screen bg-background text-foreground">
      <div className="max-w-lg mx-auto px-4 pb-24">
        <MarketHeader />
        <div className="py-2">
          <h1 className="text-lg font-bold">{t("bookmarks.title")}</h1>
          <p className="text-xs text-muted-foreground mt-0.5">{tt("bookmarks.count", { count: bookmarks.length })}</p>
        </div>

        {loading ? (
          <div className="flex items-center justify-center py-20">
            <Loader2 className="w-6 h-6 text-primary animate-spin" />
          </div>
        ) : articles.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-20 text-muted-foreground">
            <Bookmark className="w-10 h-10 mb-3 text-border" />
            <p className="text-sm font-medium">{t("bookmarks.noBookmarks")}</p>
            <p className="text-xs text-muted-foreground/80 mt-1">{t("bookmarks.noBookmarksHint")}</p>
          </div>
        ) : (
          <div className="flex flex-col gap-3">
            {articles.map((article) => (
              <NewsCard
                key={article.id}
                article={article}
                isBookmarked={bookmarkIds.has(article.id)}
                onBookmark={toggleBookmark}
                onClick={() => navigate(`/article/${article.id}`)}
              />
            ))}
          </div>
        )}
      </div>
      <BottomNav />
    </div>
  );
}
