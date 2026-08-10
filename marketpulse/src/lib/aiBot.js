import { marketApi } from "@/Api/marketApi";

function buildFallbackRecommendation(article) {
  const action = article?.category === "crypto" ? "CHỜ" : "GIỮ";
  const risk = article?.category === "crypto" ? "Cao" : "Trung bình";
  const content = `Dựa trên tín hiệu hiện tại, ${article?.title || "tin tức này"} nên được theo dõi chặt chẽ. Nếu bạn đang cân nhắc giao dịch, ưu tiên kiểm soát rủi ro và đợi xác nhận thêm.`;
  return `💡 Gợi ý: ${action} • Rủi ro: ${risk}\n${content}`;
}

export async function generateRecommendation(article) {
  try {
    const res = await marketApi.integrations.Core.InvokeLLM({
      prompt: `Bạn là "Pulse AI", trợ lý tư vấn tài chính. Dựa trên tin tức sau, hãy nhận xét ngắn (2-3 câu) xem có nên mua tài sản/cổ phiếu liên quan không, kèm lý do và mức rủi ro. Trả lời bằng tiếng Việt, thân thiện.\nTiêu đề: "${article.title}"\nTóm tắt: "${article.summary}"\nDanh mục: ${article.category}`,
      response_json_schema: {
        type: "object",
        properties: {
          content: { type: "string", description: "Nhận xét 2-3 câu tiếng Việt" },
          action: { type: "string", enum: ["MUA", "BÁN", "GIỮ", "CHỜ"] },
          risk: { type: "string", enum: ["Thấp", "Trung bình", "Cao"] },
        },
      },
    });
    const action = res?.action || "CHỜ";
    const risk = res?.risk || "Trung bình";
    const content = res?.content || res?.response || "Hiện chưa có đủ dữ liệu để đưa khuyến nghị cụ thể.";
    const text = `💡 Gợi ý: ${action} • Rủi ro: ${risk}\n${content}`;
    await marketApi.entities.ChatMessage.create({
      role: "assistant",
      content: text,
      kind: "recommendation",
      article_id: article.id,
    });
  } catch (e) {
    const fallbackText = buildFallbackRecommendation(article);
    await marketApi.entities.ChatMessage.create({
      role: "assistant",
      content: fallbackText,
      kind: "recommendation",
      article_id: article.id,
    });
    console.error(e);
  }
}

function buildFallbackDailyIdea() {
  return "💡 Ý tưởng hôm nay: ưu tiên theo dõi VNINDEX và các mã có tín hiệu tích cực từ thị trường. Nếu bạn đang tìm tín hiệu mua, hãy chờ xác nhận thêm từ dữ liệu gần nhất và quản lý rủi ro cẩn thận.";
}

export async function generateDailyIdea() {
  try {
    const res = await marketApi.integrations.Core.InvokeLLM({
      prompt:
        "Bạn là Pulse AI. Đề xuất 1 cổ phiếu đáng mua hôm nay dựa trên tin tức thị trường hiện tại. Nêu tên/mã cổ phiếu, lý do ngắn (2 câu) và mức rủi ro. Trả lời tiếng Việt.",
      add_context_from_internet: true,
      model: "gemini_3_flash",
      response_json_schema: {
        type: "object",
        properties: {
          symbol: { type: "string" },
          content: { type: "string" },
          risk: { type: "string" },
        },
      },
    });
    const symbol = res?.symbol || "N/A";
    const content = res?.content || res?.response || "Chưa có dữ liệu AI khả dụng ở thời điểm hiện tại.";
    const risk = res?.risk || "Trung bình";
    const text = ` Đề xuất hôm nay: ${symbol}\n${content}\n Mức rủi ro: ${risk}`;
    await marketApi.entities.ChatMessage.create({
      role: "assistant",
      content: text,
      kind: "daily_idea",
    });
  } catch (e) {
    await marketApi.entities.ChatMessage.create({
      role: "assistant",
      content: buildFallbackDailyIdea(),
      kind: "daily_idea",
    });
    console.error(e);
  }
}

export async function seedGreeting() {
  const greeting =
    "Chào bạn! Mình là Pulse AI 🤖 — trợ lý tài chính của MarketPulse. Khi bạn lưu (quẹt phải) một tin tức, mình sẽ tự phân tích và nhắn gợi ý có nên mua hay không. Mỗi ngày mình cũng gửi ý mua cổ phiếu. Hỏi mình bất cứ điều gì nhé!";
  await marketApi.entities.ChatMessage.create({
    role: "assistant",
    content: greeting,
    kind: "chat",
  });
}

function buildFallbackChatReply(userText) {
  const lower = String(userText || "").toLowerCase();
  if (lower.includes("mua") || lower.includes("buy")) {
    return "Mình khuyến nghị bạn ưu tiên theo dõi tín hiệu và đợi xác nhận thêm trước khi mua. Hãy kiểm soát rủi ro và chỉ vào khi có dữ liệu rõ ràng.";
  }
  if (lower.includes("bán") || lower.includes("sell")) {
    return "Nếu đang cân nhắc bán, hãy xem xét mức rủi ro và điều kiện thị trường hiện tại trước khi quyết định. Mình có thể hỗ trợ phân tích ngắn gọn hơn nếu bạn gửi mã tài sản.";
  }
  return "Pulse AI đang ở chế độ dự phòng. Mình vẫn có thể trả lời ngắn gọn dựa trên dữ liệu thị trường hiện có và gợi ý bạn tiếp tục theo dõi biến động gần đây.";
}

export async function generateChatReply(userText) {
  try {
    const res = await marketApi.integrations.Core.InvokeLLM({
      prompt: `Bạn là Pulse AI, trợ lý tư vấn tài chính thân thiện. Trả lời ngắn gọn, dễ hiểu bằng tiếng Việt. Câu hỏi: "${userText}"`,
      model: "gemini_3_flash",
    });
    const replyText = typeof res === "string" ? res : res?.content || res?.response || JSON.stringify(res);
    await marketApi.entities.ChatMessage.create({
      role: "assistant",
      content: replyText,
      kind: "chat",
    });
  } catch (e) {
    await marketApi.entities.ChatMessage.create({
      role: "assistant",
      content: buildFallbackChatReply(userText),
      kind: "chat",
    });
    console.error(e);
  }
}
