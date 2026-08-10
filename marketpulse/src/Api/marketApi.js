const API_BASE_URL = (process.env.REACT_APP_API_BASE_URL || "http://localhost:8000/api").replace(/\/+$/, "");
const TOKEN_KEY = "marketpulse.auth.token";
const OTP_KEY_PREFIX = "marketpulse.otp.";

const entitySubscribers = {
  Bookmark: new Set(),
  NewsArticle: new Set(),
  NotificationPreference: new Set(),
  ChatMessage: new Set(),
  User: new Set(),
};

function getToken() {
  return localStorage.getItem(TOKEN_KEY) || "";
}

function setToken(token) {
  if (!token) return;
  localStorage.setItem(TOKEN_KEY, token);
}

function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
}

function buildUrl(path, query = {}) {
  const url = new URL(`${API_BASE_URL}${path}`);
  Object.entries(query).forEach(([key, value]) => {
    if (value === undefined || value === null || value === "") return;
    url.searchParams.set(key, String(value));
  });
  return url.toString();
}

async function request(path, { method = "GET", body, headers = {}, auth = true } = {}) {
  const finalHeaders = {
    "Content-Type": "application/json",
    ...headers,
  };

  if (auth) {
    const token = getToken();
    if (token) {
      finalHeaders.Authorization = `Bearer ${token}`;
    }
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    method,
    headers: finalHeaders,
    body: body === undefined ? undefined : JSON.stringify(body),
  });

  const contentType = response.headers.get("content-type") || "";
  const data = contentType.includes("application/json") ? await response.json() : await response.text();

  if (!response.ok) {
    const detail = typeof data === "object" && data?.detail ? data.detail : "Request failed";
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
  }

  return data;
}

function emitEntityEvent(entityName, event) {
  const listeners = entitySubscribers[entityName];
  if (!listeners) return;
  listeners.forEach((cb) => {
    try {
      cb(event);
    } catch (_) {
      // keep event flow alive even if one subscriber fails
    }
  });
}

function createEntityApi(entityName) {
  const basePath = `/entities/${entityName}`;

  return {
    async list(sortBy = "-created_date", limit = 50, skip = 0) {
      const url = buildUrl(basePath, {
        sort_by: sortBy,
        limit,
        skip,
      });
      return request(url.replace(API_BASE_URL, ""));
    },

    async filter(filters = {}, sortBy = "-created_date", limit = 50, skip = 0) {
      const url = buildUrl(basePath, {
        q: JSON.stringify(filters || {}),
        sort_by: sortBy,
        limit,
        skip,
      });
      return request(url.replace(API_BASE_URL, ""));
    },

    async get(id) {
      if (!id) throw new Error("Missing entity id");
      return request(`${basePath}/${id}`);
    },

    async create(payload) {
      const created = await request(basePath, { method: "POST", body: payload });
      emitEntityEvent(entityName, { type: "create", data: created });
      return created;
    },

    async update(id, payload) {
      if (!id) throw new Error("Missing entity id");
      const updated = await request(`${basePath}/${id}`, { method: "PUT", body: payload });
      emitEntityEvent(entityName, { type: "update", data: updated });
      return updated;
    },

    async delete(id) {
      if (!id) throw new Error("Missing entity id");
      const result = await request(`${basePath}/${id}`, { method: "DELETE" });
      emitEntityEvent(entityName, { type: "delete", data: { id } });
      return result;
    },

    subscribe(callback) {
      const listeners = entitySubscribers[entityName];
      listeners.add(callback);
      return () => listeners.delete(callback);
    },
  };
}

function extractJsonObject(text) {
  if (typeof text !== "string") return null;
  const trimmed = text.trim();
  if (!trimmed) return null;

  try {
    return JSON.parse(trimmed);
  } catch (_) {
    // continue with best-effort extraction below
  }

  const first = trimmed.indexOf("{");
  const last = trimmed.lastIndexOf("}");
  if (first >= 0 && last > first) {
    try {
      return JSON.parse(trimmed.slice(first, last + 1));
    } catch (_) {
      return null;
    }
  }

  return null;
}

function normalizeIntegrationResponse(payload, botResult) {
  const rawText = botResult?.response || "";
  const parsed = extractJsonObject(rawText);
  const properties = payload?.response_json_schema?.properties || {};
  const parsedObj = parsed && typeof parsed === "object" ? parsed : null;

  if (properties.stocks) {
    if (parsedObj?.stocks && Array.isArray(parsedObj.stocks)) {
      return parsedObj;
    }
    return { stocks: [] };
  }

  if (properties.action || properties.risk || properties.content) {
    if (parsedObj?.action || parsedObj?.risk || parsedObj?.content) {
      return parsedObj;
    }
    return {
      action: "CHỜ",
      risk: "Trung bình",
      content: rawText || "Không có dữ liệu trả về từ chatbot.",
    };
  }

  if (properties.symbol || properties.content || properties.risk) {
    if (parsedObj?.symbol || parsedObj?.content || parsedObj?.risk) {
      return parsedObj;
    }
    return {
      symbol: "N/A",
      risk: "Trung bình",
      content: rawText || "Không có dữ liệu trả về từ chatbot.",
    };
  }

  if (parsedObj) {
    return parsedObj;
  }

  return rawText;
}

const auth = {
  setToken,
  getToken,

  async loginViaEmailPassword(email, _password) {
    const result = await request("/auth/token", {
      method: "POST",
      auth: false,
      body: { email },
    });

    if (result?.access_token) {
      setToken(result.access_token);
    }
    return result;
  },

  async register({ email, password: _password }) {
    const fullName = String(email || "").split("@")[0] || "user";
    await request("/entities/User", {
      method: "POST",
      auth: false,
      body: {
        email,
        full_name: fullName,
        role: "user",
      },
    });

    return this.resendOtp(email);
  },

  async resendOtp(email) {
    const path = `/auth/send-otp?recipient_email=${encodeURIComponent(email)}&ttl_seconds=300`;
    const result = await request(path, { method: "POST", auth: false });

    if (result?.otp && result?.expires_at) {
      localStorage.setItem(
        `${OTP_KEY_PREFIX}${email.toLowerCase()}`,
        JSON.stringify({ otp: result.otp, expires_at: result.expires_at })
      );
    }

    return result;
  },

  async verifyOtp({ email, otpCode }) {
    const key = `${OTP_KEY_PREFIX}${String(email || "").toLowerCase()}`;
    const storedRaw = localStorage.getItem(key);

    if (!storedRaw) {
      throw new Error("No OTP found. Please request a new code.");
    }

    let stored;
    try {
      stored = JSON.parse(storedRaw);
    } catch (_) {
      throw new Error("Stored OTP is invalid. Please request a new code.");
    }

    const isExpired = stored.expires_at ? new Date(stored.expires_at).getTime() < Date.now() : false;
    if (isExpired) {
      throw new Error("OTP expired. Please request a new code.");
    }

    if (String(otpCode || "").trim() !== String(stored.otp || "").trim()) {
      throw new Error("Invalid verification code");
    }

    const tokenResult = await request("/auth/token", {
      method: "POST",
      auth: false,
      body: { email },
    });

    if (tokenResult?.access_token) {
      setToken(tokenResult.access_token);
    }

    localStorage.removeItem(key);
    return tokenResult;
  },

  async me() {
    return request("/auth/me");
  },

  async resetPasswordRequest(_email) {
    return { ok: true, status: 200 };
  },

  async resetPassword({ resetToken, newPassword }) {
    if (!resetToken || !newPassword) {
      throw new Error("Missing reset token or password");
    }
    return { ok: true, status: 200 };
  },

  async loginWithProvider(provider, redirectPath = "/") {
    if (provider !== "google") {
      throw new Error("Only google provider is supported");
    }

    const idToken = window.prompt("Paste Google ID token:");
    if (!idToken) {
      throw new Error("Google ID token is required");
    }

    const result = await request("/auth/oauth/login", {
      method: "POST",
      auth: false,
      body: { id_token: idToken },
    });

    if (result?.access_token) {
      setToken(result.access_token);
    }

    if (redirectPath) {
      window.location.href = redirectPath;
    }

    return result;
  },

  logout(redirectUrl) {
    clearToken();
    if (redirectUrl) {
      window.location.href = `/login?redirect=${encodeURIComponent(redirectUrl)}`;
    }
  },

  redirectToLogin(redirectUrl) {
    const next = redirectUrl || window.location.href;
    window.location.href = `/login?redirect=${encodeURIComponent(next)}`;
  },
};

const marketApi = {
  auth,
  entities: {
    Bookmark: createEntityApi("Bookmark"),
    NewsArticle: createEntityApi("NewsArticle"),
    NotificationPreference: createEntityApi("NotificationPreference"),
    ChatMessage: createEntityApi("ChatMessage"),
    User: createEntityApi("User"),
  },
  integrations: {
    Core: {
      async InvokeLLM(payload) {
        const botResult = await request("/chatbot/message", {
          method: "POST",
          body: { message: payload?.prompt || "" },
        });

        return normalizeIntegrationResponse(payload, botResult);
      },
    },
    Market: {
      async getSnapshot() {
        return request("/market/snapshot", { auth: false });
      },
      async refreshNews(limit = 20) {
        const url = buildUrl("/market/news/refresh", { limit });
        return request(url.replace(API_BASE_URL, ""), {
          method: "POST",
          auth: false,
        });
      },
    },
  },
};

export { marketApi };
export default marketApi;
