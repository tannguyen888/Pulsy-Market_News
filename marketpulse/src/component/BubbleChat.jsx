import React from "react";

export default function ChatBubble({ message }) {
  const isUser = message.role === "user";
  const isDaily = message.kind === "daily_idea";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"} mb-3`}>
      {!isUser && (
        <div className="w-8 h-8 rounded-full bg-foreground text-background flex items-center justify-center mr-2 flex-shrink-0 text-[10px] font-bold">
          AI
        </div>
      )}
      <div
        className={`max-w-[78%] px-4 py-2.5 text-sm whitespace-pre-line leading-relaxed ${
          isUser
            ? "bg-foreground text-background rounded-2xl rounded-br-md"
            : isDaily
            ? "bg-primary/10 border border-primary/30 text-foreground rounded-2xl rounded-bl-md"
            : "bg-muted text-foreground rounded-2xl rounded-bl-md"
        }`}
      >
        {message.content}
      </div>
    </div>
  );
}
