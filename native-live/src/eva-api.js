/* EVA 通信层：只负责和后端说话（登录态、错误映射、分片上传、下载），不含界面逻辑。 */
(function (root, factory) {
  const api = factory();
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.EVAApi = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  class ApiError extends Error {
    constructor(status, message) {
      super(message);
      this.name = "ApiError";
      this.status = status;
    }
  }

  const MESSAGES = {
    0: "无法连接后端服务，请确认服务已启动",
    401: "登录已失效，请重新登录",
    403: "没有权限执行此操作",
    404: "资源不存在或没有权限访问",
    409: "内容已被其他操作修改，请刷新后重试",
    413: "文件超过后端的大小限制",
    415: "后端不支持这种文件类型",
    422: "请求内容不符合接口要求",
    429: "操作过于频繁，请稍后再试",
    503: "存储或依赖服务暂时不可用",
    504: "处理超时，请稍后重试"
  };

  function detailText(payload) {
    if (!payload || typeof payload !== "object") return "";
    const detail = payload.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail) && detail[0] && detail[0].msg) return String(detail[0].msg);
    return "";
  }

  class Api {
    constructor(options) {
      const o = options || {};
      this.fetchImpl = o.fetch || (typeof fetch === "function" ? fetch.bind(globalThis) : null);
      this.onUnauthorized = o.onUnauthorized || null;
      this.token = null;
    }

    setToken(token) {
      this.token = token;
    }

    async login(username, password) {
      const data = await this.request("POST", "/auth/login", { body: { username, password }, anonymous: true });
      this.token = data.access_token;
      return data;
    }

    async logout() {
      try {
        await this.request("POST", "/auth/logout");
      } finally {
        this.token = null;
      }
    }

    async request(method, path, options) {
      const o = options || {};
      if (!this.fetchImpl) throw new ApiError(0, MESSAGES[0]);
      const headers = {};
      if (!o.anonymous && this.token) headers.Authorization = "Bearer " + this.token;
      let body;
      if (o.binary) {
        headers["Content-Type"] = "application/octet-stream";
        body = o.body;
      } else if (o.body !== undefined) {
        headers["Content-Type"] = "application/json";
        body = JSON.stringify(o.body);
      }
      Object.assign(headers, o.headers || {});
      const controller = new AbortController();
      const timeout = o.timeout === undefined ? 30000 : o.timeout;
      let timer = null;
      if (timeout) timer = setTimeout(() => controller.abort(), timeout);
      let res;
      try {
        res = await this.fetchImpl(path, {
          method,
          headers,
          body,
          signal: controller.signal,
          cache: "no-store",
          credentials: "same-origin",
          redirect: "error"
        });
      } catch (error) {
        if (error && error.name === "AbortError") throw new ApiError(0, "请求超时，请稍后重试");
        throw new ApiError(0, MESSAGES[0]);
      } finally {
        if (timer) clearTimeout(timer);
      }
      const isLogin = path === "/auth/login";
      if (res.status === 401 && !isLogin && this.onUnauthorized) this.onUnauthorized();
      if (!res.ok) {
        let text = "";
        try {
          text = detailText(await res.json());
        } catch (error) {
          text = "";
        }
        let message = MESSAGES[res.status] || "请求失败（HTTP " + res.status + "）";
        if (res.status === 401 && isLogin) message = "用户名或密码错误";
        else if (!MESSAGES[res.status] && text) message += "：" + text;
        throw new ApiError(res.status, message);
      }
      if (o.raw) return { blob: await res.blob(), headers: res.headers };
      if (res.status === 204) return null;
      return res.json();
    }

    get(path, options) {
      return this.request("GET", path, options);
    }

    post(path, body, options) {
      return this.request("POST", path, Object.assign({}, options, { body }));
    }

    put(path, body, options) {
      return this.request("PUT", path, Object.assign({}, options, { body }));
    }

    del(path, options) {
      return this.request("DELETE", path, options);
    }

    async sha256(buffer) {
      const subtle = globalThis.crypto && globalThis.crypto.subtle;
      if (!subtle) throw new ApiError(0, "当前浏览器不支持文件校验，无法上传");
      const digest = await subtle.digest("SHA-256", buffer);
      return Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2, "0")).join("");
    }

    /* 分片上传：后端要求每片长度等于 min(分片大小, 剩余字节)，并带该片 SHA-256。 */
    async upload(input) {
      const PART = 1024 * 1024;
      const file = input.file;
      const bytes = await file.arrayBuffer();
      if (bytes.byteLength !== file.size) throw new ApiError(0, "读取文件时内容发生变化，请重试");
      const whole = await this.sha256(bytes);
      const session = await this.post("/uploads", {
        library_id: input.libraryId,
        group_id: input.groupId,
        name: file.name,
        size: bytes.byteLength,
        sha256: whole,
        part_size: PART
      });
      const base = "/uploads/" + encodeURIComponent(session.id);
      const total = Math.ceil(bytes.byteLength / PART);
      for (let n = 0; n < total; n++) {
        const part = bytes.slice(n * PART, Math.min(bytes.byteLength, (n + 1) * PART));
        const checksum = await this.sha256(part);
        await this.put(base + "/parts/" + n, part, {
          binary: true,
          headers: { "X-Content-SHA256": checksum },
          timeout: 120000
        });
        if (input.onProgress) input.onProgress((n + 1) / total);
      }
      const done = await this.post(base + "/complete");
      return done.document_id;
    }
  }

  return { Api, ApiError };
});
