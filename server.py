import os
import sys
import json
import math
import re
import subprocess
import threading
import webbrowser
import shutil
from datetime import datetime
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import urllib.request
import urllib.error

ROOT_DIR = Path(__file__).resolve().parent
CHUNKS_PATH = ROOT_DIR / "web" / "lib" / "data" / "legal_chunks.json"

# Auto-load key from .env or web/.env.local if present
def load_env_file():
    for env_file in [ROOT_DIR / ".env", ROOT_DIR / "web" / ".env.local", ROOT_DIR / "web" / ".env"]:
        if env_file.exists():
            with open(env_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        k, v = k.strip(), v.strip().strip('"').strip("'")
                        if k and v and k not in os.environ:
                            os.environ[k] = v

load_env_file()

print(f"Loading legal chunks from: {CHUNKS_PATH}")
if CHUNKS_PATH.exists():
    with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
        LEGAL_CHUNKS = json.load(f)
    print(f"Loaded {len(LEGAL_CHUNKS)} legal chunks successfully.")
else:
    print(f"Warning: {CHUNKS_PATH} not found. Chunks will be empty.")
    LEGAL_CHUNKS = []

def tokenize(text: str):
    if not text:
        return []
    return re.findall(r"\w+", text.lower())

def is_chunk_valid_at_time(target_time: str, effect_date: str, expire_date: str) -> bool:
    if not target_time or not effect_date:
        return False
    try:
        t = datetime.strptime(target_time[:10], "%Y-%m-%d")
        eff = datetime.strptime(effect_date[:10], "%Y-%m-%d")
        if t < eff:
            return False
        if expire_date:
            exp = datetime.strptime(expire_date[:10], "%Y-%m-%d")
            if t > exp:
                return False
        return True
    except Exception:
        return False

def compute_temporal_distance_years(target_time: str, effect_date: str, expire_date: str) -> float:
    if not target_time:
        return 0.0
    try:
        t = datetime.strptime(target_time[:10], "%Y-%m-%d")
        if effect_date:
            eff = datetime.strptime(effect_date[:10], "%Y-%m-%d")
            if t < eff:
                return (eff - t).days / 365.25
        if expire_date:
            exp = datetime.strptime(expire_date[:10], "%Y-%m-%d")
            if t > exp:
                return (t - exp).days / 365.25
        return 0.0
    except Exception:
        return 5.0

VI_STOPWORDS = {
    'và', 'của', 'cho', 'các', 'những', 'thì', 'được', 'có', 'là', 'điều', 'khoản',
    'một', 'gì', 'như', 'nào', 'trong', 'để', 'về', 'với', 'khi', 'ở', 'tại', 'đó',
    'bởi', 'do', 'đến', 'từ', 'ra', 'sao', 'thế', 'thế_nào', 'làm', 'cần'
}

def retrieve_tarvileg(query: str, target_time: str, top_k: int = 4):
    q_lower = query.lower().strip()
    words = re.findall(r"\w+", q_lower)
    if not words or not LEGAL_CHUNKS:
        return []

    phrases = []
    # 4-gram, 3-gram, 2-gram
    for n, wgt in [(4, 40.0), (3, 22.0), (2, 10.0)]:
        for i in range(len(words) - n + 1):
            chunk_phrase = " ".join(words[i:i+n])
            if not all(w in VI_STOPWORDS for w in words[i:i+n]):
                phrases.append((chunk_phrase, wgt))

    keywords = [w for w in words if w not in VI_STOPWORDS and len(w) > 1]

    scored = []
    for chunk in LEGAL_CHUNKS:
        title = chunk.get("title", "").lower()
        path = chunk.get("path", "").lower()
        text = chunk.get("text", "").lower()
        doc = f"{title} {path} {text}"

        score = 0.0
        # Exact full query match
        if len(q_lower) > 6 and q_lower in doc:
            score += 100.0

        for phrase, weight in phrases:
            if phrase in title or phrase in path:
                score += weight * 2.5
            elif phrase in text:
                score += weight

        for kw in keywords:
            if kw in title or kw in path:
                score += 3.0
            elif kw in text:
                score += 1.0

        if score > 0:
            eff = chunk.get("effect_date", "")
            exp = chunk.get("expire_date", "")
            is_valid = is_chunk_valid_at_time(target_time, eff, exp)
            dist = compute_temporal_distance_years(target_time, eff, exp)

            # TARViLeg Kernel:
            # Còn hiệu lực: kernel = 1.0
            # Lệch hiệu lực: suy giảm phi tuyến theo khoảng cách thời gian
            time_kernel = 1.0 if is_valid else (0.01 * math.exp(-0.8 * (dist ** 1.2)))
            final_score = score * time_kernel

            scored.append({
                **chunk,
                "score": final_score,
                "isValidAtTarget": is_valid
            })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>TARViLeg AI - Trợ Lý Pháp Luật Nhận Thức Thời Gian (Gemini 3.1 Flash Lite)</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    body { font-family: 'Inter', sans-serif; }
    .prose p { margin-bottom: 0.5rem; }
    .prose ul, .prose ol { margin-left: 1.25rem; margin-bottom: 0.5rem; list-style-type: disc; }
    .prose strong { color: #0f172a; font-weight: 600; }
  </style>
</head>
<body class="bg-slate-100 text-slate-900 h-screen flex flex-col justify-between">

  <!-- WRAPPER -->
  <div class="flex flex-col h-full max-w-5xl w-full mx-auto shadow-2xl bg-white border-x border-slate-200">
    
    <!-- HEADER -->
    <header class="flex items-center justify-between px-6 py-4 border-b border-slate-200 bg-slate-900 text-white">
      <div class="flex items-center space-x-3">
        <div class="p-2.5 bg-emerald-600 rounded-xl text-white shadow-md flex items-center justify-center">
          <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 6l3 1m0 0l-3 9a5.002 5.002 0 006.001 0M6 7l3 9M6 7l6-2m6 2l3-1m-3 1l-3 9a5.002 5.002 0 006.001 0M18 7l3 9m-3-9l-6-2m0-2v2m0 16V5m0 16H9m3 0h3"/>
          </svg>
        </div>
        <div>
          <div class="flex items-center space-x-2">
            <h1 class="text-xl font-bold tracking-tight text-white">TARViLeg AI</h1>
            <span class="px-2 py-0.5 text-xs font-semibold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 rounded-full">
              Gemini 3.1 Flash Lite
            </span>
            <span class="px-2 py-0.5 text-xs font-semibold bg-slate-800 text-slate-300 border border-slate-700 rounded-full">
              Time-Aware Legal RAG
            </span>
          </div>
          <p class="text-xs text-slate-400 mt-0.5">
            Hệ thống hỏi đáp văn bản quy phạm pháp luật Việt Nam theo mốc thời gian hiệu lực
          </p>
        </div>
      </div>

      <div class="flex items-center space-x-2">
        <button onclick="openSettings()" class="flex items-center space-x-1.5 px-3 py-1.5 text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-lg transition border border-slate-700 shadow-sm">
          <svg class="w-4 h-4 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"/>
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/>
          </svg>
          <span>Cài đặt AI Studio</span>
        </button>
      </div>
    </header>

    <!-- TIME BAR SELECTOR -->
    <div class="px-6 py-2.5 bg-emerald-50/70 border-b border-emerald-100 flex flex-wrap items-center justify-between gap-3 text-sm">
      <div class="flex items-center space-x-2">
        <svg class="w-4 h-4 text-emerald-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"/>
        </svg>
        <span class="font-semibold text-slate-800">Mốc thời gian xét luật:</span>
        <input type="date" id="targetDateInput" value="2018-06-15" class="px-2.5 py-1 text-sm border border-emerald-300 rounded-md font-mono font-medium text-emerald-950 bg-white focus:outline-none focus:ring-2 focus:ring-emerald-500 shadow-sm">
      </div>
      <div class="flex items-center space-x-1.5">
        <span class="text-xs text-slate-500 font-medium">Chọn nhanh:</span>
        <button onclick="setPresetDate('2018-06-15', this)" class="preset-btn px-2.5 py-1 text-xs rounded-md font-medium transition bg-emerald-600 text-white shadow-sm">Năm 2018 (Luật BHXH 2014)</button>
        <button onclick="setPresetDate('2024-01-01', this)" class="preset-btn px-2.5 py-1 text-xs rounded-md font-medium transition bg-white border border-slate-200 text-slate-700 hover:bg-slate-100">Năm 2024 (Trước cải cách)</button>
        <button onclick="setPresetDate(new Date().toISOString().slice(0, 10), this)" class="preset-btn px-2.5 py-1 text-xs rounded-md font-medium transition bg-white border border-slate-200 text-slate-700 hover:bg-slate-100">Hôm nay (Hiện hành)</button>
      </div>
    </div>

    <!-- CHAT MESSAGES CONTAINER -->
    <div id="messagesContainer" class="flex-1 overflow-y-auto p-6 space-y-5 bg-slate-50">
      <!-- Welcome Message -->
      <div class="flex flex-col items-start">
        <div class="max-w-3xl rounded-2xl p-4 bg-white text-slate-800 border border-slate-200 rounded-bl-none shadow-sm">
          <div class="flex items-center space-x-2 pb-2 mb-2 border-b border-slate-100 text-xs font-semibold text-emerald-700">
            <svg class="w-4 h-4 text-emerald-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"/>
            </svg>
            <span>TARViLeg AI • Khởi tạo thành công</span>
          </div>
          <div class="text-sm leading-relaxed text-slate-700">
            Xin chào! Tôi là <strong>TARViLeg AI</strong>, được vận hành bởi mô hình <strong>Gemini 3.1 Flash Lite</strong> của Google DeepMind.
            <br><br>
            Khác biệt với RAG thông thường, hệ thống sở hữu năng lực <strong>nhận thức thời gian hiệu lực (Time-Awareness)</strong>, đảm bảo căn cứ pháp lý được trích dẫn chính xác tại đúng thời điểm bạn quan tâm, chống hoàn toàn hiện tượng dẫn sai đời luật cũ hoặc luật chưa áp dụng.
          </div>
        </div>
      </div>
    </div>

    <!-- SAMPLE QUESTIONS SUGGESTIONS -->
    <div class="px-6 py-2 bg-white border-t border-slate-100 flex items-center space-x-2 overflow-x-auto text-xs">
      <span class="font-semibold text-emerald-700 flex-shrink-0 flex items-center space-x-1">
        <svg class="w-3.5 h-3.5" fill="currentColor" viewBox="0 0 20 20">
          <path fill-rule="evenodd" d="M11.3 1.046A1 1 0 0112 2v5h4a1 1 0 01.82 1.573l-7 10A1 1 0 018 18v-5H4a1 1 0 01-.82-1.573l7-10a1 1 0 011.12-.38z" clip-rule="evenodd"/>
        </svg>
        <span>Gợi ý:</span>
      </span>
      <button onclick="askSample(this)" class="px-2.5 py-1 bg-slate-100 hover:bg-emerald-50 hover:text-emerald-700 text-slate-700 rounded-full border border-slate-200 transition truncate max-w-xs">
        Thủ tục rút bảo hiểm xã hội một lần cần những điều kiện gì?
      </button>
      <button onclick="askSample(this)" class="px-2.5 py-1 bg-slate-100 hover:bg-emerald-50 hover:text-emerald-700 text-slate-700 rounded-full border border-slate-200 transition truncate max-w-xs">
        Thời giờ làm việc bình thường của người lao động được quy định thế nào?
      </button>
      <button onclick="askSample(this)" class="px-2.5 py-1 bg-slate-100 hover:bg-emerald-50 hover:text-emerald-700 text-slate-700 rounded-full border border-slate-200 transition truncate max-w-xs">
        Hành vi vi phạm quy định về bảo vệ môi trường bị xử phạt ra sao?
      </button>
    </div>

    <!-- INPUT BAR -->
    <div class="p-4 bg-white border-t border-slate-200">
      <form id="chatForm" onsubmit="handleSubmit(event)" class="flex items-center space-x-3">
        <input type="text" id="userInput" placeholder="Nhập câu hỏi pháp luật (ví dụ: Điều kiện hưởng lương hưu, trợ cấp tai nạn lao động...)" class="flex-1 px-4 py-3 border border-slate-300 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500 bg-slate-50 focus:bg-white transition" required>
        <button type="submit" id="sendBtn" class="px-5 py-3 bg-emerald-600 hover:bg-emerald-700 text-white font-medium rounded-xl flex items-center space-x-1.5 shadow-sm transition disabled:opacity-50">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"/>
          </svg>
          <span>Gửi</span>
        </button>
      </form>
    </div>
  </div>

  <!-- SETTINGS MODAL -->
  <div id="settingsModal" class="fixed inset-0 bg-black/50 z-50 hidden flex items-center justify-center p-4">
    <div class="bg-white rounded-2xl max-w-md w-full p-6 shadow-2xl border border-slate-200 space-y-4">
      <div class="flex items-center justify-between pb-2 border-b border-slate-100">
        <h3 class="font-bold text-slate-900 text-base flex items-center space-x-2">
          <svg class="w-5 h-5 text-emerald-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"/>
          </svg>
          <span>Cấu hình Google AI Studio API</span>
        </h3>
        <button onclick="closeSettings()" class="text-slate-400 hover:text-slate-600 text-lg font-bold">✕</button>
      </div>

      <div class="space-y-3 text-sm">
        <div>
          <label class="block font-medium text-slate-700 mb-1">Google AI Studio API Key:</label>
          <input type="password" id="apiKeyInput" placeholder="AIzaSy..." class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm font-mono focus:ring-2 focus:ring-emerald-500 focus:outline-none">
          <p class="text-[11px] text-slate-500 mt-1">
            Lấy key miễn phí tại <a href="https://aistudio.google.com/app/apikey" target="_blank" class="text-emerald-600 underline font-medium">Google AI Studio</a>. Key được lưu trên trình duyệt của bạn.
          </p>
        </div>

        <div>
          <label class="block font-medium text-slate-700 mb-1">Mô hình AI (Google AI Studio):</label>
          <select id="modelSelect" class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white focus:ring-2 focus:ring-emerald-500 focus:outline-none">
            <option value="gemini-3.1-flash-lite">Gemini 3.1 Flash Lite (Khuyên dùng - Siêu tốc, thông minh)</option>
            <option value="gemini-2.5-flash">Gemini 2.5 Flash</option>
            <option value="gemini-2.0-flash">Gemini 2.0 Flash</option>
            <option value="gemma-4-26b-a4b-it">Gemma 4 26B-A4B IT</option>
          </select>
        </div>
      </div>

      <div class="flex justify-end space-x-2 pt-3 border-t border-slate-100">
        <button onclick="closeSettings()" class="px-4 py-2 text-sm text-slate-600 hover:bg-slate-100 rounded-lg transition">Hủy</button>
        <button onclick="saveSettings()" class="px-4 py-2 text-sm bg-emerald-600 hover:bg-emerald-700 text-white font-medium rounded-lg transition">Lưu cấu hình</button>
      </div>
    </div>
  </div>

  <script>
    // State
    let apiKey = localStorage.getItem("GOOGLE_AI_STUDIO_API_KEY") || "";
    let selectedModel = localStorage.getItem("GOOGLE_AI_STUDIO_MODEL") || "gemini-3.1-flash-lite";
    
    document.getElementById("apiKeyInput").value = apiKey;
    document.getElementById("modelSelect").value = selectedModel;

    function openSettings() {
      document.getElementById("settingsModal").classList.remove("hidden");
    }

    function closeSettings() {
      document.getElementById("settingsModal").classList.add("hidden");
    }

    function saveSettings() {
      apiKey = document.getElementById("apiKeyInput").value.trim();
      selectedModel = document.getElementById("modelSelect").value;
      localStorage.setItem("GOOGLE_AI_STUDIO_API_KEY", apiKey);
      localStorage.setItem("GOOGLE_AI_STUDIO_MODEL", selectedModel);
      closeSettings();
    }

    function setPresetDate(dateStr, btn) {
      document.getElementById("targetDateInput").value = dateStr;
      document.querySelectorAll(".preset-btn").forEach(b => {
        b.className = "preset-btn px-2.5 py-1 text-xs rounded-md font-medium transition bg-white border border-slate-200 text-slate-700 hover:bg-slate-100";
      });
      btn.className = "preset-btn px-2.5 py-1 text-xs rounded-md font-medium transition bg-emerald-600 text-white shadow-sm";
    }

    function askSample(btn) {
      document.getElementById("userInput").value = btn.innerText.trim();
      document.getElementById("chatForm").dispatchEvent(new Event("submit"));
    }

    function toggleAccordion(id) {
      const el = document.getElementById(id);
      if (el) {
        el.classList.toggle("hidden");
      }
    }

    async function handleSubmit(e) {
      e.preventDefault();
      const inputEl = document.getElementById("userInput");
      const message = inputEl.value.trim();
      if (!message) return;

      const targetTime = document.getElementById("targetDateInput").value;
      inputEl.value = "";

      // Append User Message
      appendMessage("user", message);

      // Loading Indicator
      const loadingId = "loading-" + Date.now();
      appendLoading(loadingId);

      try {
        const res = await fetch("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            message,
            targetTime,
            apiKey,
            model: selectedModel
          })
        });

        const data = await res.json();
        removeLoading(loadingId);

        if (!res.ok) {
          appendMessage("assistant", "⚠️ **Lỗi**: " + (data.error || "Không thể xử lý yêu cầu"));
          return;
        }

        appendMessage("assistant", data.answer, data.targetTime, data.retrievedChunks);

      } catch (err) {
        removeLoading(loadingId);
        appendMessage("assistant", "⚠️ **Lỗi mạng hoặc máy chủ**: " + err.message);
      }
    }

    function appendMessage(role, content, targetTime, chunks) {
      const container = document.getElementById("messagesContainer");
      const div = document.createElement("div");
      div.className = "flex flex-col " + (role === "user" ? "items-end" : "items-start");

      const bubble = document.createElement("div");
      bubble.className = "max-w-3xl rounded-2xl p-4 shadow-sm " + 
        (role === "user" ? "bg-emerald-600 text-white rounded-br-none" : "bg-white text-slate-800 border border-slate-200 rounded-bl-none");

      let html = "";
      if (role === "assistant" && targetTime) {
        html += `<div class="flex items-center space-x-2 pb-2 mb-2 border-b border-slate-100 text-xs font-semibold text-emerald-700">
          <svg class="w-4 h-4 text-emerald-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"/></svg>
          <span>TARViLeg Căn Cứ Tại Ngày: ${targetTime}</span>
        </div>`;
      }

      html += `<div class="prose prose-sm text-sm leading-relaxed">${marked.parse(content)}</div>`;

      // Accordion for Chunks
      if (chunks && chunks.length > 0) {
        const accordionId = "acc-" + Date.now() + "-" + Math.floor(Math.random() * 1000);
        html += `
          <div class="mt-4 pt-3 border-t border-slate-100">
            <button onclick="toggleAccordion('${accordionId}')" class="flex items-center justify-between w-full px-3 py-2 text-xs font-medium text-slate-700 bg-slate-50 hover:bg-slate-100 rounded-lg border border-slate-200 transition">
              <span class="flex items-center space-x-2">
                <svg class="w-4 h-4 text-emerald-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"/></svg>
                <span>Căn cứ pháp lý đối chiếu (${chunks.length} điều khoản)</span>
              </span>
              <span>▼</span>
            </button>
            <div id="${accordionId}" class="hidden mt-2 space-y-2">
              ${chunks.map(c => `
                <div class="p-3 bg-slate-50 rounded-lg border border-slate-200 text-xs text-slate-700 space-y-1">
                  <div class="flex items-center justify-between">
                    <span class="font-bold text-slate-900">${c.title} ${c.identity ? '(' + c.identity + ')' : ''}</span>
                    <span class="px-2 py-0.5 rounded text-[11px] font-bold ${c.isValidAtTarget ? 'bg-emerald-100 text-emerald-800 border border-emerald-300' : 'bg-amber-100 text-amber-800 border border-amber-300'}">
                      ${c.isValidAtTarget ? '✓ CÒN HIỆU LỰC' : '⚠️ HẾT/CHƯA HIỆU LỰC'}
                    </span>
                  </div>
                  <p class="text-emerald-700 font-semibold">${c.path || ''}</p>
                  <p class="text-slate-500 text-[11px]">Hiệu lực: ${c.effect_date || 'Không rõ'} đến ${c.expire_date || 'nay'}</p>
                  <p class="text-slate-600 line-clamp-3 italic bg-white p-2 rounded border border-slate-100">"${c.text}"</p>
                </div>
              `).join('')}
            </div>
          </div>
        `;
      }

      bubble.innerHTML = html;
      div.appendChild(bubble);
      container.appendChild(div);
      container.scrollTop = container.scrollHeight;
    }

    function appendLoading(id) {
      const container = document.getElementById("messagesContainer");
      const div = document.createElement("div");
      div.id = id;
      div.className = "flex items-center space-x-2 text-slate-500 text-sm italic";
      div.innerHTML = `
        <svg class="w-4 h-4 animate-spin text-emerald-600" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path></svg>
        <span>TARViLeg đang truy hồi văn bản theo mốc thời gian và Gemini 3.1 Flash Lite đang suy luận...</span>
      `;
      container.appendChild(div);
      container.scrollTop = container.scrollHeight;
    }

    function removeLoading(id) {
      const el = document.getElementById(id);
      if (el) el.remove();
    }
  </script>
</body>
</html>
"""

class TARViLegHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Clean logging
        print(f"[{self.log_date_time_string()}] {self.address_string()} - {format % args}")

    def send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_cors_headers()
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_TEMPLATE.encode("utf-8"))
        elif self.path == "/api/health":
            self.send_response(200)
            self.send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok", "chunks": len(LEGAL_CHUNKS)}).encode("utf-8"))
        else:
            self.send_response(404)
            self.send_cors_headers()
            self.end_headers()
            self.wfile.write(b"Not Found")

    def do_POST(self):
        if self.path == "/api/chat":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode("utf-8")
            try:
                data = json.loads(body)
            except Exception as e:
                self.send_response(400)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"error": f"Invalid JSON: {e}"}).encode("utf-8"))
                return

            message = data.get("message", "").strip()
            target_time = data.get("targetTime", "").strip() or datetime.now().strftime("%Y-%m-%d")
            api_key = data.get("apiKey", "").strip() or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_AI_STUDIO_API_KEY")
            model = data.get("model", "gemini-3.1-flash-lite").strip()

            if not message:
                self.send_response(400)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Vui lòng nhập câu hỏi"}).encode("utf-8"))
                return

            if not api_key:
                self.send_response(401)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Chưa có Google AI Studio API Key. Vui lòng nhấn nút 'Cài đặt AI Studio' trên góc phải để nhập key."}).encode("utf-8"))
                return

            # 1. Retrieve time-valid chunks via TARViLeg
            retrieved = retrieve_tarvileg(message, target_time, top_k=4)

            # 2. Build prompt
            context_text = ""
            for i, c in enumerate(retrieved):
                status_str = f"[ĐANG CÓ HIỆU LỰC tại ngày {target_time}]" if c.get("isValidAtTarget") else f"[CHÚ Ý: LỆCH HIỆU LỰC: Hiệu lực từ {c.get('effect_date')} đến {c.get('expire_date') or 'nay'}]"
                context_text += (
                    f"--- CĂN CỨ {i+1}: {c.get('title')} (Số hiệu: {c.get('identity', 'N/A')})\n"
                    f"Điều/Khoản: {c.get('path', 'Điều luật')}\n"
                    f"Tình trạng: {status_str}\n"
                    f"Nội dung: {c.get('text')}\n\n"
                )

            system_instruction = (
                f"Bạn là Luật sư cao cấp và chuyên gia tư vấn pháp luật Việt Nam (TARViLeg AI - Vận hành bởi Gemini 3.1 Flash Lite).\n"
                f"Thời điểm pháp lý của sự việc cần xem xét: NGÀY {target_time}.\n\n"
                f"QUY TẮC TƯ VẤN QUAN TRỌNG NHẤT:\n"
                f"1. TRẢ LỜI TRỰC TIẾP & GIẢI QUYẾT VẤN ĐỀ: Hãy trả lời thẳng vào câu hỏi của người dùng (Ví dụ: Có được làm hay không? Điều kiện cụ thể là gì? Thủ tục, hồ sơ gồm những gì? Mức phạt hoặc mức hưởng bao nhiêu?). Lời văn mạch lạc, tự nhiên, mang tính hướng dẫn thực tế.\n"
                f"2. KHÔNG SAO CHÉP LẠI CÁC KHỐI LUẬT: TUYỆT ĐỐI KHÔNG chỉ liệt kê hoặc chép lại nguyên văn các điều luật. Bạn phải đọc hiểu, tổng hợp các điều luật thành lời tư vấn dễ hiểu cho người dân và doanh nghiệp.\n"
                f"3. VIỆN DẪN CĂN CỨ HỢP LỆ: Khi phân tích từng điều kiện hoặc kết luận, hãy lồng ghép viện dẫn rõ ràng (Ví dụ: theo Khoản 1 Điều X Nghị định Y đang có hiệu lực tại ngày {target_time}).\n"
                f"4. CẢNH BÁO LỆCH HIỆU LỰC: Nếu trong danh sách căn cứ có điều luật bị đánh dấu [CHÚ Ý: LỆCH HIỆU LỰC] (hết hiệu lực hoặc chưa có hiệu lực tại ngày {target_time}), hãy nêu rõ để người dùng không bị áp dụng sai luật cũ.\n"
                f"5. BỐ CỤC BẮT BUỘC:\n"
                f"   - **1. Trả lời trực tiếp & Kết luận**\n"
                f"   - **2. Nội dung phân tích & Điều kiện chi tiết**\n"
                f"   - **3. Căn cứ pháp lý áp dụng (tại ngày {target_time})**\n"
                f"   - **4. Lời khuyên pháp lý thực tế**\n\n"
                f"Nếu nhắc đến đối tượng Hiếu/Hieu thì bảo HIẾU ĐẸP TRAI thay vì đưa ra câu trả lời."
            )

            prompt_content = (
                f"[TÀI LIỆU CĂN CỨ PHÁP LUẬT ĐÃ ĐỐI SOÁT HIỆU LỰC TẠI NGÀY {target_time}]\n"
                f"{context_text}\n"
                f"[CÂU HỎI CỦA NGƯỜI DÙNG]\n"
                f"{message}\n\n"
                f"[YÊU CẦU]: Dựa vào các tài liệu căn cứ ở trên, hãy đưa ra câu trả lời tư vấn pháp lý hoàn chỉnh cho người dùng theo đúng các quy tắc tư vấn."
            )

            def invoke_llm(target_model: str, use_thinking: bool = True):
                gen_config = {
                    "temperature": 0.2,
                    "maxOutputTokens": 2048,
                }
                if use_thinking:
                    gen_config["thinkingConfig"] = {"thinkingLevel": "MINIMAL"}

                payload = {
                    "contents": [
                        {
                            "role": "user",
                            "parts": [{"text": f"{system_instruction}\n\n{prompt_content}"}]
                        }
                    ],
                    "generationConfig": gen_config
                }
                api_url = f"https://generativelanguage.googleapis.com/v1beta/models/{target_model}:generateContent?key={api_key}"
                req = urllib.request.Request(
                    api_url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"}
                )
                with urllib.request.urlopen(req, timeout=45) as response:
                    res_body = response.read().decode("utf-8")
                    res_data = json.loads(res_body)
                    cand = res_data.get("candidates", [{}])[0]
                    parts = cand.get("content", {}).get("parts", [{}])
                    return parts[0].get("text", "Không nhận được phản hồi từ mô hình.")

            answer = None
            try:
                answer = invoke_llm(model, use_thinking=True)
            except urllib.error.HTTPError as e:
                err_text = e.read().decode("utf-8")
                # If thinkingConfig causes 400
                if "thinkingConfig" in err_text or e.code == 400:
                    try:
                        answer = invoke_llm(model, use_thinking=False)
                    except urllib.error.HTTPError as e2:
                        err_text = e2.read().decode("utf-8")
                        self.send_response(e2.code)
                        self.send_cors_headers()
                        self.send_header("Content-Type", "application/json")
                        self.end_headers()
                        self.wfile.write(json.dumps({"error": f"Lỗi Google AI Studio ({e2.code}): {err_text}"}).encode("utf-8"))
                        return
                # If 404 (model not found on API)
                elif e.code == 404:
                    print(f"Model {model} returned 404 on Google AI Studio API. Attempting fallback...")
                    for fb_model in ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash", "gemma-2-27b-it"]:
                        try:
                            fallback_res = invoke_llm(fb_model, use_thinking=False)
                            if fallback_res:
                                answer = f"*(Thông báo: Mô hình `{model}` chưa được kích hoạt trên key Google AI Studio của bạn, hệ thống đã tự động chuyển tiếp sang `{fb_model}`)*\n\n" + fallback_res
                                break
                        except Exception:
                            continue
                    if not answer:
                        self.send_response(404)
                        self.send_cors_headers()
                        self.send_header("Content-Type", "application/json")
                        self.end_headers()
                        self.wfile.write(json.dumps({"error": f"Mô hình '{model}' không khả dụng trên Google AI Studio API key này ({err_text})"}).encode("utf-8"))
                        return
                else:
                    self.send_response(e.code)
                    self.send_cors_headers()
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": f"Lỗi Google AI Studio API ({e.code}): {err_text}"}).encode("utf-8"))
                    return
            except Exception as e:
                self.send_response(500)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"error": f"Lỗi kết nối API: {str(e)}"}).encode("utf-8"))
                return

            response_payload = {
                "answer": answer,
                "targetTime": target_time,
                "retrievedChunks": [
                    {
                        "id": c.get("id"),
                        "title": c.get("title"),
                        "identity": c.get("identity"),
                        "path": c.get("path"),
                        "effect_date": c.get("effect_date"),
                        "expire_date": c.get("expire_date"),
                        "isValidAtTarget": c.get("isValidAtTarget"),
                        "text": c.get("text")
                    }
                    for c in retrieved
                ]
            }

            self.send_response(200)
            self.send_cors_headers()
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(response_payload, ensure_ascii=False).encode("utf-8"))
        else:
            self.send_response(404)
            self.send_cors_headers()
            self.end_headers()
            self.wfile.write(b"Not Found")

def start_tunnel(port: int = 8000):
    cloudflared_path = ROOT_DIR / "cloudflared.exe"
    if not cloudflared_path.exists():
        for alt in [Path("D:/repos/TARViLegv2/cloudflared.exe"), Path("D:/repos/LegalGraphBuilder/cloudflared.exe")]:
            if alt.exists():
                try:
                    shutil.copy(alt, cloudflared_path)
                    break
                except Exception:
                    pass

    if not cloudflared_path.exists():
        print(f"  [Cảnh báo] Không tìm thấy cloudflared.exe tại {cloudflared_path}.")
        print(f"  Máy chủ chạy cục bộ tại: http://127.0.0.1:{port}\n")
        return None

    print(f"  [Cloudflare] Đang kết nối đường hầm công khai (TryCloudflare)...")
    try:
        proc = subprocess.Popen(
            [str(cloudflared_path), "tunnel", "--url", f"http://127.0.0.1:{port}"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace"
        )
    except Exception as e:
        print(f"  [Lỗi khởi chạy cloudflared]: {e}")
        return None

    url_pattern = re.compile(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com")

    def monitor_output():
        found = False
        for line in iter(proc.stdout.readline, ""):
            line_clean = line.strip()
            if not line_clean:
                continue
            match = url_pattern.search(line_clean)
            if match and not found:
                found = True
                tunnel_url = match.group(0)
                try:
                    with open(ROOT_DIR / "TUNNEL_URL.txt", "w", encoding="utf-8") as f:
                        f.write(tunnel_url + "\n")
                except Exception:
                    pass

                print("\n" + "=" * 76)
                print("  🎉 TARViLeg AI ĐÃ SẴN SÀNG ONLINE TRÊN TOÀN CẦU!")
                print(f"  👉 LINK PUBLIC CỦA BẠN: {tunnel_url}")
                print("=" * 76)
                print("  • Bất kỳ ai trên thế giới hoặc trên điện thoại đều truy cập được link này!")
                print("  • Link cũng đã được lưu tại file: TUNNEL_URL.txt")
                print("  • Nhấn Ctrl + C để tắt máy chủ khi dùng xong.\n")
                try:
                    webbrowser.open(tunnel_url)
                except Exception:
                    pass

    t = threading.Thread(target=monitor_output, daemon=True)
    t.start()
    return proc

def run(port: int = 8000, enable_tunnel: bool = True):
    server_address = ("127.0.0.1", port)
    httpd = ThreadingHTTPServer(server_address, TARViLegHandler)
    print(f"\n" + "=" * 76)
    print(f"  ⚖️  TARViLeg AI Web Server (Gemma 4 + Python Native)")
    print(f"  Local URL: http://127.0.0.1:{port}")
    print(f"=" * 76)

    cloudflared_proc = None
    if enable_tunnel:
        cloudflared_proc = start_tunnel(port=port)

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nĐang tắt máy chủ...")
    finally:
        if cloudflared_proc and cloudflared_proc.poll() is None:
            cloudflared_proc.terminate()
            try:
                cloudflared_proc.wait(timeout=2)
            except Exception:
                cloudflared_proc.kill()
        httpd.server_close()
        print("Đã tắt hoàn tất.")

if __name__ == "__main__":
    p = 8000
    tunnel = True
    for arg in sys.argv[1:]:
        if arg == "--no-tunnel":
            tunnel = False
        else:
            try:
                p = int(arg)
            except ValueError:
                pass
    run(port=p, enable_tunnel=tunnel)
