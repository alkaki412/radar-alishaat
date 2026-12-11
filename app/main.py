"""رادار الإشاعات — الخلفية (FastAPI).

يستقبل نص خبر أو صورته، ويفحصه عبر Claude مع بحث مقيَّد بقائمة مصادر موثوقة،
ثم يعيد حكماً منظماً مع الأدلة والروابط.
"""
from __future__ import annotations

import base64
import json
import logging
import os
import re
import time
from collections import defaultdict, deque
from pathlib import Path

from anthropic import Anthropic, APIError
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .prompt import SYSTEM_PROMPT
from .sources import ALLOWED_DOMAINS

log = logging.getLogger("radar")
logging.basicConfig(level=logging.INFO)

# ---------- الإعدادات (من متغيرات البيئة، لا أسرار في الكود) ----------
MODEL = os.getenv("RADAR_MODEL", "claude-sonnet-5-5")
MAX_TEXT_CHARS = int(os.getenv("RADAR_MAX_TEXT_CHARS", "4000"))
MAX_IMAGE_BYTES = int(os.getenv("RADAR_MAX_IMAGE_MB", "5")) * 1024 * 1024
PER_IP_PER_HOUR = int(os.getenv("RADAR_PER_IP_PER_HOUR", "10"))
GLOBAL_PER_DAY = int(os.getenv("RADAR_GLOBAL_PER_DAY", "300"))
MAX_SEARCHES = int(os.getenv("RADAR_MAX_SEARCHES", "5"))
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
VALID_VERDICTS = {"true", "misleading", "false", "unverified"}

BASE_DIR = Path(__file__).resolve().parent.parent
app = FastAPI(title="رادار الإشاعات", docs_url=None, redoc_url=None)
_client: Anthropic | None = None


def client() -> Anthropic:
    """ينشئ العميل عند أول طلب، ويقرأ المفتاح من ANTHROPIC_API_KEY."""
    global _client
    if _client is None:
        if not os.getenv("ANTHROPIC_API_KEY"):
            raise HTTPException(503, "الخدمة غير مهيأة: مفتاح الواجهة البرمجية غير موجود.")
        _client = Anthropic()
    return _client


# ---------- حدود الاستخدام (حماية من استنزاف الرصيد) ----------
_ip_hits: dict[str, deque] = defaultdict(deque)
_day_hits: deque = deque()


def check_limits(ip: str) -> None:
    now = time.time()
    hits = _ip_hits[ip]
    while hits and now - hits[0] > 3600:
        hits.popleft()
    while _day_hits and now - _day_hits[0] > 86400:
        _day_hits.popleft()
    if len(hits) >= PER_IP_PER_HOUR:
        raise HTTPException(429, "وصلت للحد الأقصى من الفحوصات هذه الساعة، جرّب لاحقاً.")
    if len(_day_hits) >= GLOBAL_PER_DAY:
        raise HTTPException(429, "اكتمل الحد اليومي للرادار، عُد غداً بإذن الله.")
    hits.append(now)
    _day_hits.append(now)


def client_ip(request: Request) -> str:
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        return fwd.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


# ---------- المعالجة ----------
def extract_json(text: str) -> dict:
    """يستخرج كائن JSON من رد النموذج حتى لو أحاطه بنص."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("no json")
    return json.loads(match.group(0))


def is_allowed_url(url: str) -> bool:
    m = re.match(r"https?://([^/]+)", url or "")
    if not m:
        return False
    host = m.group(1).lower().split(":")[0]
    return any(host == d or host.endswith("." + d) for d in ALLOWED_DOMAINS)


def sanitize(result: dict, searched_urls: set[str]) -> dict:
    """يضمن سلامة الشكل ويحذف أي رابط لم يظهر فعلاً في نتائج البحث."""
    claims = []
    for c in result.get("claims", [])[:10]:
        verdict = c.get("verdict") if c.get("verdict") in VALID_VERDICTS else "unverified"
        sources = [
            {"name": str(s.get("name", ""))[:80], "url": s["url"]}
            for s in c.get("sources", [])
            if isinstance(s, dict) and s.get("url") in searched_urls and is_allowed_url(s["url"])
        ]
        # حكم بلا مصدر حقيقي لا يُقبل: يتحول إلى "غير مؤكد"
        if verdict != "unverified" and not sources:
            verdict = "unverified"
        claims.append({
            "claim": str(c.get("claim", ""))[:400],
            "verdict": verdict,
            "evidence": str(c.get("evidence", ""))[:1200],
            "sources": sources[:5],
        })
    overall = result.get("overall_verdict")
    if overall not in VALID_VERDICTS or (claims and all(c["verdict"] == "unverified" for c in claims)):
        overall = "unverified"
    return {
        "claims": claims,
        "overall_verdict": overall,
        "advice": str(result.get("advice", ""))[:600],
    }


def run_radar(text: str, image: tuple[str, str] | None) -> dict:
    content: list[dict] = []
    if image:
        media_type, b64 = image
        content.append({"type": "image", "source": {"type": "base64", "media_type": media_type, "data": b64}})
    prompt = "افحص هذا الخبر/الرسالة:" if not text else f"افحص هذا الخبر/الرسالة:\n\n<message>\n{text}\n</message>"
    content.append({"type": "text", "text": prompt})

    resp = client().messages.create(
        model=MODEL,
        max_tokens=2500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": content}],
        tools=[{
            "type": "web_search_20250305",
            "name": "web_search",
            "max_uses": MAX_SEARCHES,
            "allowed_domains": ALLOWED_DOMAINS,
        }],
    )

    searched_urls: set[str] = set()
    final_text = ""
    for block in resp.content:
        if block.type == "web_search_tool_result" and isinstance(block.content, list):
            for r in block.content:
                url = getattr(r, "url", None)
                if url:
                    searched_urls.add(url)
        elif block.type == "text":
            final_text += block.text

    try:
        return sanitize(extract_json(final_text), searched_urls)
    except (ValueError, json.JSONDecodeError):
        log.warning("تعذر تحليل رد النموذج")
        return {
            "claims": [],
            "overall_verdict": "unverified",
            "advice": "تعذر إكمال الفحص هذه المرة. أعد المحاولة، ولا تنشر الخبر قبل التأكد من مصدر رسمي.",
        }


# ---------- المسارات ----------
@app.post("/api/check")
async def check(
    request: Request,
    text: str = Form(default=""),
    image: UploadFile | None = File(default=None),
):
    text = (text or "").strip()
    if not text and not image:
        raise HTTPException(400, "أرسل نص الخبر أو صورته.")
    if len(text) > MAX_TEXT_CHARS:
        raise HTTPException(413, f"النص طويل جداً (الحد {MAX_TEXT_CHARS} حرفاً).")

    img: tuple[str, str] | None = None
    if image and image.filename:
        if image.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(415, "نوع الصورة غير مدعوم (JPG أو PNG أو WEBP).")
        data = await image.read()
        if len(data) > MAX_IMAGE_BYTES:
            raise HTTPException(413, "حجم الصورة كبير (الحد 5 ميجابايت).")
        img = (image.content_type, base64.b64encode(data).decode())

    if not text and not img:
        raise HTTPException(400, "أرسل نص الخبر أو صورته.")

    check_limits(client_ip(request))
    try:
        return JSONResponse(run_radar(text, img))
    except HTTPException:
        raise
    except APIError as e:
        log.error("خطأ من الواجهة البرمجية: %s", e)
        raise HTTPException(502, "تعذر الاتصال بمحرك الفحص حالياً، حاول بعد قليل.")


@app.get("/api/health")
def health():
    return {"status": "ok", "sources": len(ALLOWED_DOMAINS)}


@app.get("/api/sources")
def sources():
    return {"domains": ALLOWED_DOMAINS}


app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


@app.get("/")
def index():
    return FileResponse(BASE_DIR / "static" / "index.html")
