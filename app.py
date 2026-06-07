from collections import Counter
from html import escape, unescape
from pathlib import Path
import re
from socket import timeout as SocketTimeout
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qsl, quote_plus, urlencode, urldefrag, urljoin, urlparse, urlunparse
from urllib.request import Request, urlopen

import streamlit as st
from bs4 import BeautifulSoup

import db


APP_DIR = Path(__file__).resolve().parent
MAX_PREVIEW_LENGTH = 3000
CONTENT_SELECTORS = [
    "article",
    "main",
    "[role='main']",
    ".post-content",
    ".article-content",
    ".entry-content",
    ".content",
    ".article-body",
    ".post-body",
]
BLOCKED_STATUS_CODES = {401, 403, 408, 429, 451, 503, 504}
PREFERRED_LINK_HINTS = [
    "docs",
    "documentation",
    "guide",
    "tutorial",
    "getting-started",
    "introduction",
    "readme",
]
NON_HTML_FILE_HINTS = [
    ".json",
    ".xml",
    ".txt",
    ".csv",
    ".zip",
    ".tar",
    ".gz",
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".svg",
]

TEXT = {
    "zh": {
        "page_title": "AI 学习情报仪表盘",
        "caption": "先读取网页标题和正文预览，再确认保存到本地知识库。",
        "language": "语言",
        "language_options": ["中文", "English"],
        "status": "状态",
        "database": "数据库",
        "status_hint": "当前版本支持读取网页标题和正文预览。",
        "read_webpage": "读取网页",
        "url": "网址",
        "enter_url_first": "请先输入网址。",
        "read_success": "网页读取完成，请确认后再保存。",
        "preview_title": "网页预览",
        "webpage_title": "网页标题",
        "content_preview_short": "正文预览（前 3000 个字符）",
        "keywords": "关键词",
        "note": "备注",
        "save_to_sqlite": "保存到 SQLite",
        "saved_to_sqlite": "已保存到 SQLite。",
        "save_hint": "先输入网址并点击“读取网页”，确认预览后才能保存。",
        "tabs": ["知识库列表", "技能树", "学习计划", "实践任务"],
        "knowledge_base": "知识库列表",
        "no_resource": "还没有资料，先读取并保存一条。",
        "detail_view": "查看资料详情",
        "select_resource": "选择一条资料",
        "title": "标题",
        "content_preview": "正文预览",
        "created_at": "创建时间",
        "unnamed": "未命名",
        "ai_summary": "AI 总结",
        "core_idea": "核心观点",
        "key_points": "关键知识",
        "learning_value": "学习价值",
        "practice_advice": "实践建议",
        "next_step": "下一步学习",
        "save_summary": "保存总结",
        "summary_saved": "AI 总结已保存。",
        "current_saved_content": "当前已保存内容",
        "no_content": "还没有内容。",
        "prompt_generator": "通用 AI 提示词生成器",
        "prompt_hint": "点击生成后，可复制到 ChatGPT、Claude、Gemini、DeepSeek、Kimi、通义、本地 Ollama 或其他 AI 工具中使用。",
        "generate_prompt": "生成 AI 总结提示词",
        "copyable_prompt": "可复制提示词",
        "skill_tree": "技能树",
        "learning_plan": "学习计划",
        "practice_tasks": "实践任务",
        "skill_focus": "重点关键词：",
        "skill_stages": ["信息收集", "主题整理", "知识沉淀", "行动复盘"],
        "learning_plan_items_empty": [
            "第 1 步：先读取一条网页，确认标题和正文预览。",
            "第 2 步：补上关键词和备注，再保存进知识库。",
            "第 3 步：每周整理一次，把可执行内容单独提出来。",
        ],
        "learning_plan_item_1": "围绕最新资料《{title}》先做 10 分钟速读。",
        "learning_plan_item_2": "把核心关键词整理成 3 到 5 个主题。",
        "learning_plan_item_3": "补一条自己的备注，写清楚下一步要做什么。",
        "practice_items": [
            "输入一个网址并读取网页。",
            "检查正文预览是否准确。",
            "为这条资料补 2 到 5 个关键词。",
            "写一句自己的备注。",
        ],
        "practice_review": "复习最近保存的 {count} 条资料。",
        "placeholder_keywords": "Streamlit, Python, 数据分析",
        "placeholder_note": "写下你的理解、疑问或下一步动作",
        "invalid_url": "请输入完整网址，例如 https://example.com",
        "read_failed_status": "网页读取失败，状态码：{code}",
        "read_failed_network": "网页读取失败，请检查网址或网络连接",
        "no_preview_content": "没有提取到可用正文",
    },
    "en": {
        "page_title": "AI Learning Intelligence Dashboard",
        "caption": "Read the webpage title and preview first, then confirm before saving to your local knowledge base.",
        "language": "Language",
        "language_options": ["中文", "English"],
        "status": "Status",
        "database": "Database",
        "status_hint": "This version supports reading webpage titles and content previews.",
        "read_webpage": "Read Webpage",
        "url": "URL",
        "enter_url_first": "Please enter a URL first.",
        "read_success": "Webpage loaded. Review it before saving.",
        "preview_title": "Webpage Preview",
        "webpage_title": "Webpage Title",
        "content_preview_short": "Content Preview (first 3000 characters)",
        "keywords": "Keywords",
        "note": "Note",
        "save_to_sqlite": "Save to SQLite",
        "saved_to_sqlite": "Saved to SQLite.",
        "save_hint": "Enter a URL and click “Read Webpage” before saving.",
        "tabs": ["Knowledge Base", "Skill Tree", "Learning Plan", "Practice Tasks"],
        "knowledge_base": "Knowledge Base",
        "no_resource": "No resources yet. Read and save one first.",
        "detail_view": "View Resource Details",
        "select_resource": "Select a resource",
        "title": "Title",
        "content_preview": "Content Preview",
        "created_at": "Created At",
        "unnamed": "Untitled",
        "ai_summary": "AI Summary",
        "core_idea": "Core Idea",
        "key_points": "Key Points",
        "learning_value": "Learning Value",
        "practice_advice": "Practice Advice",
        "next_step": "Next Step",
        "save_summary": "Save Summary",
        "summary_saved": "AI summary saved.",
        "current_saved_content": "Current Saved Content",
        "no_content": "No content yet.",
        "prompt_generator": "Universal AI Prompt Generator",
        "prompt_hint": "Generate a prompt you can copy into ChatGPT, Claude, Gemini, DeepSeek, Kimi, Tongyi, local Ollama, or any other AI tool.",
        "generate_prompt": "Generate AI Summary Prompt",
        "copyable_prompt": "Copyable Prompt",
        "skill_tree": "Skill Tree",
        "learning_plan": "Learning Plan",
        "practice_tasks": "Practice Tasks",
        "skill_focus": "Focus keywords:",
        "skill_stages": ["Information Gathering", "Topic Structuring", "Knowledge Building", "Action Review"],
        "learning_plan_items_empty": [
            "Step 1: Read one webpage and confirm the title and content preview.",
            "Step 2: Add keywords and notes, then save it to the knowledge base.",
            "Step 3: Review once a week and extract what is actionable.",
        ],
        "learning_plan_item_1": "Start with a 10-minute quick read of the latest resource: “{title}”.",
        "learning_plan_item_2": "Organize the core keywords into 3 to 5 themes.",
        "learning_plan_item_3": "Add a short note describing what to do next.",
        "practice_items": [
            "Enter a URL and read the webpage.",
            "Check whether the content preview is accurate.",
            "Add 2 to 5 keywords for the resource.",
            "Write one short note.",
        ],
        "practice_review": "Review the latest {count} saved resources.",
        "placeholder_keywords": "Streamlit, Python, Data Analysis",
        "placeholder_note": "Write your understanding, questions, or next action",
        "invalid_url": "Please enter a complete URL, for example https://example.com",
        "read_failed_status": "Webpage read failed with status code: {code}",
        "read_failed_network": "Webpage read failed. Check the URL or network connection.",
        "no_preview_content": "No usable content was extracted.",
    },
}

TEXT["zh"].update(
    {
        "blocked_site_hint": "该网站可能禁止自动读取，建议手动复制正文或换一个资料来源。",
        "manual_save_section": "手动填写并保存",
        "manual_save_hint": "如果自动读取失败，你可以手动填写标题、网址、关键词、正文预览后保存到知识库。",
        "manual_preview_input": "正文预览",
        "read_and_save": "读取正文并保存",
        "read_and_save_note": "由候选资料读取正文后保存",
        "read_and_save_fallback_note": "由候选资料读取正文后保存；正文读取失败，已保存链接基础信息",
        "read_and_save_fallback_hint": "该网站可能禁止自动读取，已保存链接基础信息。建议手动复制正文。",
        "learning_coach_title": "AI 自动学习教练",
        "learning_coach_caption": "输入你想学什么，系统会自动找资料、读资料、保存资料，并生成可复制给任意 AI 的课程规划提示词。",
        "coach_topic": "学习主题",
        "coach_goal": "学习目标",
        "coach_difficulty": "难度",
        "coach_difficulty_options": ["入门", "进阶", "实战"],
        "coach_start": "开始生成学习项目",
        "coach_missing_input": "请先填写学习主题、关键词、起始网址、学习目标和难度。",
        "coach_running_done": "学习项目已生成。",
        "coach_candidates_found": "发现候选资料",
        "coach_saved_resources": "自动保存资料",
        "coach_failed_resources": "读取失败但已保存基础信息",
        "coach_no_candidates": "没有发现相关候选资料，已基于你的输入和现有知识库生成提示词。",
        "coach_prompt": "AI 课程规划提示词",
        "coach_prompt_hint": "复制这段提示词到 ChatGPT、Claude、Gemini、DeepSeek、Kimi、通义、本地 Ollama 或其他 AI 工具中使用。",
        "coach_success_note": "由 AI 自动学习教练自动读取正文后保存",
        "coach_fallback_note": "由 AI 自动学习教练保存；正文读取失败，已保存链接基础信息",
        "coach_fallback_hint": "该网站可能禁止自动读取，已保存链接基础信息。建议手动复制正文。",
        "coach_advanced": "高级功能",
        "coach_knowledge": "知识库与详情",
        "coach_learning_tools": "学习辅助",
        "low_quality_links_hint": "当前自动发现的资料质量较低，建议换一个起始网址或手动添加官方文档。",
    }
)

TEXT["en"].update(
    {
        "blocked_site_hint": "This website may block automatic reading. Try copying the content manually or using another source.",
        "manual_save_section": "Manual Save",
        "manual_save_hint": "If automatic reading fails, you can fill in the title, URL, keywords, and content preview manually and save them to the knowledge base.",
        "manual_preview_input": "Content Preview",
        "read_and_save": "Read Content and Save",
        "read_and_save_note": "Saved after reading the candidate resource content",
        "read_and_save_fallback_note": "Saved after reading the candidate resource content; content read failed, so only basic link information was saved",
        "read_and_save_fallback_hint": "This website may block automatic reading. Basic link information was saved. Try copying the content manually.",
        "learning_coach_title": "AI Automatic Learning Coach",
        "learning_coach_caption": "Enter what you want to learn. The system finds resources, reads them, saves them, and generates a copyable course planning prompt for any AI tool.",
        "coach_topic": "Learning Topic",
        "coach_goal": "Learning Goal",
        "coach_difficulty": "Difficulty",
        "coach_difficulty_options": ["Beginner", "Intermediate", "Hands-on"],
        "coach_start": "Start Learning Project",
        "coach_missing_input": "Please fill in the learning topic, keywords, starting URL, learning goal, and difficulty.",
        "coach_running_done": "Learning project generated.",
        "coach_candidates_found": "Candidate resources found",
        "coach_saved_resources": "Automatically saved resources",
        "coach_failed_resources": "Read failed, basic information saved",
        "coach_no_candidates": "No related candidate resources were found. A prompt was generated from your input and existing knowledge base.",
        "coach_prompt": "AI Course Planning Prompt",
        "coach_prompt_hint": "Copy this prompt into ChatGPT, Claude, Gemini, DeepSeek, Kimi, Tongyi, local Ollama, or any other AI tool.",
        "coach_success_note": "Saved by AI Automatic Learning Coach after reading content automatically",
        "coach_fallback_note": "Saved by AI Automatic Learning Coach; content read failed, so basic link information was saved",
        "coach_fallback_hint": "This website may block automatic reading. Basic link information was saved. Try copying the content manually.",
        "coach_advanced": "Advanced Features",
        "coach_knowledge": "Knowledge Base and Details",
        "coach_learning_tools": "Learning Tools",
        "low_quality_links_hint": "The automatically discovered resources are low quality. Try a different starting URL or add the official documentation manually.",
    }
)


def get_language() -> str:
    selected = st.sidebar.selectbox(
        TEXT["zh"]["language"],
        options=TEXT["zh"]["language_options"],
        index=0,
        key="language_selector",
    )
    return "en" if selected == "English" else "zh"


def t(lang: str, key: str) -> str | list[str]:
    return TEXT[lang][key]


def split_keywords(raw: str) -> list[str]:
    normalized = raw.replace("，", ",").replace("；", ",").replace(";", ",")
    return [item.strip() for item in normalized.split(",") if item.strip()]


def clean_text(text: str) -> str:
    return " ".join(unescape(text).split()).strip()


def sanitize_url_value(value: str) -> str:
    if not value:
        return ""
    value = value.strip()
    match = re.search(r"https?://[^\s<>'\"）】》」』，。,；、]+", value)
    if match:
        return match.group(0)
    return value.split()[0] if value.split() else ""


def has_learning_doc_signal(text: str) -> bool:
    lowered = (text or "").lower()
    return any(hint in lowered for hint in PREFERRED_LINK_HINTS)


def is_github_repo_homepage(url: str) -> bool:
    parsed = urlparse(sanitize_url_value(url))
    if parsed.netloc.lower() != "github.com":
        return False
    path_parts = [part for part in parsed.path.split("/") if part]
    return len(path_parts) in {1, 2}


def is_disallowed_learning_url(url: str, title: str = "") -> bool:
    clean_url = sanitize_url_value(url).lower()
    parsed = urlparse(clean_url)
    path = parsed.path.lower()
    if not clean_url:
        return True
    if "example-server" in clean_url or "localhost" in clean_url:
        return True
    if any(path.endswith(ext) for ext in NON_HTML_FILE_HINTS):
        return True
    if "/mcp" in path and not has_learning_doc_signal(clean_url) and not has_learning_doc_signal(title) and not is_github_repo_homepage(clean_url):
        return True
    return False


def preview_looks_invalid(title: str, preview: str) -> bool:
    clean_title = clean_text(title)
    clean_preview = clean_text(preview)
    lowered_preview = clean_preview.lower()
    if "cannot get" in lowered_preview:
        return True
    if not clean_title and not clean_preview:
        return True
    if len(clean_preview) < 120:
        return True
    return False


def score_learning_link(url: str, title: str = "", preview: str = "") -> int:
    clean_url = sanitize_url_value(url)
    combined = f"{clean_url} {title}".lower()
    score = 0
    if has_learning_doc_signal(combined):
        score += 3
    if is_github_repo_homepage(clean_url):
        score += 3
    if "modelcontextprotocol.io/docs/getting-started/intro" in clean_url.lower():
        score += 6
    if "github.com/modelcontextprotocol" in clean_url.lower():
        score += 5
    if preview and len(clean_text(preview)) >= 300:
        score += 1
    return score


def evaluate_candidate_quality(candidate: dict) -> tuple[bool, int]:
    title = clean_text(candidate.get("title") or "")
    url = sanitize_url_value(candidate.get("url") or "")
    if is_disallowed_learning_url(url, title):
        return False, 0
    if len(title) < 3 and not has_learning_doc_signal(url) and not is_github_repo_homepage(url):
        return False, 0
    return True, score_learning_link(url, title)


def evaluate_resource_quality(resource: dict) -> tuple[bool, int]:
    title = clean_text(resource.get("title") or "")
    url = sanitize_url_value(resource.get("url") or "")
    preview = resource.get("content_preview") or ""
    if is_disallowed_learning_url(url, title):
        return False, 0
    if preview_looks_invalid(title, preview):
        return False, 0
    return True, score_learning_link(url, title, preview)


def filter_quality_resources(resources: list[dict]) -> list[dict]:
    filtered = []
    for item in resources:
        is_valid, quality_score = evaluate_resource_quality(item)
        if not is_valid:
            continue
        resource = dict(item)
        resource["url"] = sanitize_url_value(resource.get("url") or "")
        resource["quality_score"] = quality_score
        filtered.append(resource)
    return filtered


def is_valid_web_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def get_blocked_site_hint(lang: str) -> str:
    return str(t(lang, "blocked_site_hint"))


def looks_like_blocked_page(html_bytes: bytes, headers) -> bool:
    sample_text = html_bytes[:120000].decode("utf-8", errors="ignore").lower()
    header_text = " ".join(
        [
            str(headers.get("Server") or ""),
            str(headers.get("cf-ray") or ""),
            str(headers.get("x-sucuri-id") or ""),
        ]
    ).lower()

    cloudflare_markers = [
        "cloudflare",
        "attention required",
        "just a moment",
        "verify you are human",
        "checking your browser",
    ]
    blocked_markers = [
        "access denied",
        "request blocked",
        "forbidden",
        "captcha",
        "bot protection",
    ]

    if any(marker in sample_text for marker in cloudflare_markers):
        return True
    if "cloudflare" in header_text and any(marker in sample_text for marker in blocked_markers):
        return True
    if "access denied" in sample_text and ("reference" in sample_text or "request id" in sample_text):
        return True
    if "forbidden" in sample_text and ("bot" in sample_text or "automated" in sample_text):
        return True
    return False


def fetch_html_bytes(url: str, lang: str) -> bytes:
    if not is_valid_web_url(url):
        raise ValueError(str(t(lang, "invalid_url")))

    request = Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
            )
        },
    )

    try:
        with urlopen(request, timeout=15) as response:
            html_bytes = response.read()
            if looks_like_blocked_page(html_bytes, response.headers):
                raise ValueError(get_blocked_site_hint(lang))
    except ValueError:
        raise
    except HTTPError as exc:
        if exc.code in BLOCKED_STATUS_CODES:
            raise ValueError(get_blocked_site_hint(lang)) from exc
        raise ValueError(str(t(lang, "read_failed_status")).format(code=exc.code)) from exc
    except (URLError, SocketTimeout, TimeoutError, ConnectionResetError, ConnectionRefusedError, OSError) as exc:
        raise ValueError(get_blocked_site_hint(lang)) from exc
    except Exception as exc:
        raise ValueError(get_blocked_site_hint(lang)) from exc

    return html_bytes


def extract_page_preview(url: str, lang: str) -> tuple[str, str]:
    html_bytes = fetch_html_bytes(url, lang)

    soup = BeautifulSoup(html_bytes, "html.parser")

    for tag in soup(["script", "style", "noscript", "header", "footer", "svg"]):
        tag.decompose()

    title = clean_text(soup.title.get_text()) if soup.title else ""
    preview_text = ""

    for selector in CONTENT_SELECTORS:
        node = soup.select_one(selector)
        if not node:
            continue
        text = clean_text(node.get_text(" ", strip=True))
        if len(text) >= 120:
            preview_text = text
            break

    if not preview_text:
        preview_text = clean_text(soup.get_text(" ", strip=True))

    if not preview_text:
        raise ValueError(str(t(lang, "no_preview_content")))

    return title or str(t(lang, "unnamed")), preview_text[:MAX_PREVIEW_LENGTH]


def build_skill_tree(resources: list[dict], lang: str) -> list[str]:
    keywords = []
    for item in resources:
        keywords.extend(split_keywords(item["keywords"]))

    counter = Counter(keywords)
    top_keywords = [name for name, _ in counter.most_common(5)]

    tree = list(t(lang, "skill_stages"))
    if top_keywords:
        tree.append(str(t(lang, "skill_focus")))
        tree.extend([f"  - {name}" for name in top_keywords])
    return tree


def build_learning_plan(resources: list[dict], lang: str) -> list[dict]:
    quality_resources = filter_quality_resources(resources)
    if not quality_resources:
        return [
            {"title": "", "url": "", "advice": item}
            for item in list(t(lang, "learning_plan_items_empty"))
        ]

    latest = quality_resources[0]
    latest_title = latest["title"] or str(t(lang, "unnamed"))
    latest_url = sanitize_url_value(latest["url"])
    return [
        {
            "title": latest_title,
            "url": latest_url,
            "advice": str(t(lang, "learning_plan_item_1")).format(title=latest_title),
        },
        {"title": "", "url": "", "advice": str(t(lang, "learning_plan_item_2"))},
        {"title": "", "url": "", "advice": str(t(lang, "learning_plan_item_3"))},
    ]


def build_practice_tasks(resources: list[dict], lang: str) -> list[str]:
    tasks = list(t(lang, "practice_items"))
    if resources:
        tasks.insert(0, str(t(lang, "practice_review")).format(count=len(resources)))
    return tasks


def reset_preview_if_url_changed(url: str) -> None:
    preview = st.session_state.get("preview_data")
    if preview and preview.get("url") != url.strip():
        st.session_state.preview_data = None


def clear_manual_resource_form() -> None:
    st.session_state["manual_resource_title"] = ""
    st.session_state["manual_resource_url"] = ""
    st.session_state["manual_resource_keywords"] = ""
    st.session_state["manual_resource_content_preview"] = ""
    st.session_state["manual_resource_note"] = ""
    st.session_state["manual_resource_source"] = ""


def prefill_manual_resource_form(title: str, url: str, content_preview: str) -> None:
    st.session_state["manual_resource_title"] = title
    st.session_state["manual_resource_url"] = url
    st.session_state["manual_resource_content_preview"] = content_preview
    st.session_state["manual_resource_source"] = url


def render_manual_resource_save(lang: str) -> None:
    st.subheader(str(t(lang, "manual_save_section")))
    st.caption(str(t(lang, "manual_save_hint")))

    with st.form("manual_resource_save_form"):
        title = st.text_input(str(t(lang, "title")), key="manual_resource_title")
        resource_url = st.text_input(str(t(lang, "url")), key="manual_resource_url")
        keywords = st.text_input(
            str(t(lang, "keywords")),
            placeholder=str(t(lang, "placeholder_keywords")),
            key="manual_resource_keywords",
        )
        content_preview = st.text_area(
            str(t(lang, "manual_preview_input")),
            height=220,
            key="manual_resource_content_preview",
        )
        note = st.text_area(
            str(t(lang, "note")),
            placeholder=str(t(lang, "placeholder_note")),
            key="manual_resource_note",
        )
        submitted = st.form_submit_button(str(t(lang, "save_to_sqlite")))

    if submitted:
        if not resource_url.strip():
            st.warning(str(t(lang, "enter_url_first")))
            return
        if not is_valid_web_url(resource_url.strip()):
            st.warning(str(t(lang, "invalid_url")))
            return

        db.add_resource(
            title.strip() or str(t(lang, "unnamed")),
            resource_url.strip(),
            keywords.strip(),
            content_preview.strip(),
            note.strip(),
        )
        st.success(str(t(lang, "saved_to_sqlite")))
        st.session_state.preview_data = None
        clear_manual_resource_form()
        st.rerun()


def build_general_ai_prompt(resource: dict) -> str:
    title = resource["title"] or "Untitled"
    url = resource["url"] or ""
    keywords = resource["keywords"] or ""
    content_preview = (resource["content_preview"] or "")[:MAX_PREVIEW_LENGTH]

    return f"""You are a learning assistant. Based on the material below, produce a structured learning summary.

Please output exactly these 5 sections:
1. 核心观点 / Core Idea
2. 关键知识 / Key Points
3. 学习价值 / Learning Value
4. 实践建议 / Practice Advice
5. 下一步学习 / Next Step

Requirements:
- Use Chinese if the source material is mainly Chinese; otherwise use the source language.
- Keep the output concise, clear, and actionable.
- Do not repeat the source text directly.
- Do not output anything outside these 5 sections.

Title:
{title}

URL:
{url}

Keywords:
{keywords}

Content Preview:
{content_preview}
"""


def render_prompt_generator(selected_resource: dict, lang: str) -> None:
    st.subheader(str(t(lang, "prompt_generator")))
    st.caption(str(t(lang, "prompt_hint")))

    prompt_state_key = f"generated_prompt_{selected_resource['id']}"
    if st.button(str(t(lang, "generate_prompt")), key=f"generate_prompt_{selected_resource['id']}"):
        st.session_state[prompt_state_key] = build_general_ai_prompt(selected_resource)

    generated_prompt = st.session_state.get(prompt_state_key, "")
    st.text_area(
        str(t(lang, "copyable_prompt")),
        value=generated_prompt,
        height=320,
        key=f"prompt_text_{selected_resource['id']}",
    )


def render_ai_summary_section(selected_resource: dict, lang: str) -> None:
    st.subheader(str(t(lang, "ai_summary")))
    with st.form(f"ai_summary_{selected_resource['id']}"):
        core_idea = st.text_area(str(t(lang, "core_idea")), value=selected_resource["core_idea"], height=100)
        key_points = st.text_area(str(t(lang, "key_points")), value=selected_resource["key_points"], height=120)
        learning_value = st.text_area(str(t(lang, "learning_value")), value=selected_resource["learning_value"], height=100)
        practice_advice = st.text_area(str(t(lang, "practice_advice")), value=selected_resource["practice_advice"], height=120)
        next_step = st.text_area(str(t(lang, "next_step")), value=selected_resource["next_step"], height=100)
        submitted = st.form_submit_button(str(t(lang, "save_summary")))

    if submitted:
        db.save_ai_summary(
            selected_resource["id"],
            core_idea.strip(),
            key_points.strip(),
            learning_value.strip(),
            practice_advice.strip(),
            next_step.strip(),
        )
        st.success(str(t(lang, "summary_saved")))
        st.rerun()

    summary_values = [
        selected_resource["core_idea"],
        selected_resource["key_points"],
        selected_resource["learning_value"],
        selected_resource["practice_advice"],
        selected_resource["next_step"],
    ]
    if any(value.strip() for value in summary_values):
        st.markdown(f"**{t(lang, 'current_saved_content')}**")
        st.write(f"{t(lang, 'core_idea')}：{selected_resource['core_idea'] or t(lang, 'no_content')}")
        st.write(f"{t(lang, 'key_points')}：{selected_resource['key_points'] or t(lang, 'no_content')}")
        st.write(f"{t(lang, 'learning_value')}：{selected_resource['learning_value'] or t(lang, 'no_content')}")
        st.write(f"{t(lang, 'practice_advice')}：{selected_resource['practice_advice'] or t(lang, 'no_content')}")
        st.write(f"{t(lang, 'next_step')}：{selected_resource['next_step'] or t(lang, 'no_content')}")
    else:
        st.caption(str(t(lang, "no_content")))


def render_resource_detail(resources: list[dict], lang: str) -> None:
    st.subheader(str(t(lang, "detail_view")))
    detail_options = {
        f"{item['id']} | {item['title'] or t(lang, 'unnamed')}": item
        for item in resources
    }
    selected_label = st.selectbox(
        str(t(lang, "select_resource")),
        options=list(detail_options.keys()),
        key="resource_detail_select",
    )
    selected_resource = detail_options[selected_label]

    st.text_input(str(t(lang, "title")), value=selected_resource["title"], disabled=True)
    st.text_input(str(t(lang, "url")), value=selected_resource["url"], disabled=True)
    st.text_input(str(t(lang, "keywords")), value=selected_resource["keywords"], disabled=True)
    st.text_area(
        str(t(lang, "content_preview")),
        value=selected_resource["content_preview"],
        height=220,
        disabled=True,
    )
    st.text_area(
        str(t(lang, "note")),
        value=selected_resource["note"],
        height=120,
        disabled=True,
    )
    st.text_input(str(t(lang, "created_at")), value=selected_resource["created_at"], disabled=True)
    render_ai_summary_section(selected_resource, lang)
    render_prompt_generator(selected_resource, lang)


def split_course_keywords(raw: str) -> list[str]:
    normalized = raw.replace("，", ",").replace("；", ",").replace(";", ",")
    for char in ["\n", "\t", " "]:
        normalized = normalized.replace(char, ",")
    return [item.strip().lower() for item in normalized.split(",") if item.strip()]


def select_course_resources(resources: list[dict], project_keywords: str) -> tuple[list[dict], bool]:
    quality_resources = filter_quality_resources(resources)
    if not quality_resources:
        return [], False

    tokens = split_course_keywords(project_keywords)
    if not tokens:
        return quality_resources[:5], False

    scored_resources = []
    for index, item in enumerate(quality_resources):
        searchable_text = " ".join(
            [
                str(item.get("title") or ""),
                str(item.get("keywords") or ""),
                str(item.get("content_preview") or ""),
            ]
        ).lower()
        score = sum(1 for token in tokens if token in searchable_text)
        scored_resources.append((score, index, item))

    related = [item for score, _index, item in sorted(scored_resources, key=lambda row: (-row[0], row[1])) if score > 0]
    unrelated = [item for score, _index, item in scored_resources if score == 0]
    selected = (related + unrelated)[:5]
    low_relevance = len(related) == 0
    return selected, low_relevance


def split_discovery_keywords(raw: str) -> list[str]:
    normalized = raw.replace("，", ",").replace("；", ",").replace(";", ",")
    for char in ["\n", "\t", " "]:
        normalized = normalized.replace(char, ",")
    tokens = [item.strip().lower() for item in normalized.split(",") if item.strip()]
    return list(dict.fromkeys(tokens))


def fetch_link_source(url: str, lang: str) -> tuple[BeautifulSoup, str]:
    html_bytes = fetch_html_bytes(url, lang)

    soup = BeautifulSoup(html_bytes, "html.parser")
    page_title = clean_text(soup.title.get_text()) if soup.title else ""
    return soup, page_title or url


def discover_related_links(start_url: str, raw_keywords: str, lang: str) -> tuple[str, list[dict], bool]:
    keywords = split_discovery_keywords(raw_keywords)
    if not keywords:
        return "", [], False

    soup, source_title = fetch_link_source(start_url, lang)
    candidates = []
    seen_urls = set()

    for index, anchor in enumerate(soup.find_all("a"), start=1):
        href = (anchor.get("href") or "").strip()
        if not href:
            continue

        resolved_url = sanitize_url_value(urljoin(start_url, href))
        resolved_url, _fragment = urldefrag(resolved_url)
        parsed = urlparse(resolved_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            continue
        if resolved_url in seen_urls:
            continue

        link_text = clean_text(anchor.get_text(" ", strip=True))
        title_attr = clean_text(anchor.get("title") or "")
        aria_label = clean_text(anchor.get("aria-label") or "")
        searchable = {
            "text": link_text.lower(),
            "url": resolved_url.lower(),
            "title": title_attr.lower(),
            "aria": aria_label.lower(),
        }

        matched_keywords = []
        matched_sources = []
        for keyword in keywords:
            hit_sources = []
            if keyword in searchable["text"]:
                hit_sources.append("text")
            if keyword in searchable["url"]:
                hit_sources.append("url")
            if keyword in searchable["title"]:
                hit_sources.append("title")
            if keyword in searchable["aria"]:
                hit_sources.append("aria")
            if hit_sources:
                matched_keywords.append(keyword)
                matched_sources.extend(hit_sources)

        if not matched_keywords:
            continue

        title = link_text or title_attr or aria_label or resolved_url
        candidate = {
            "title": title,
            "url": resolved_url,
            "matched_keywords": matched_keywords,
            "matched_sources": matched_sources,
            "score": len(matched_keywords),
            "order": index,
            "source_title": source_title,
        }
        is_valid, quality_score = evaluate_candidate_quality(candidate)
        if not is_valid:
            continue
        seen_urls.add(resolved_url)
        candidate["quality_score"] = quality_score
        candidates.append(
            candidate
        )

    sorted_candidates = sorted(candidates, key=lambda item: (-item["quality_score"], -item["score"], item["order"]))
    low_quality = bool(sorted_candidates) and max(item["quality_score"] for item in sorted_candidates) < 3
    return source_title, sorted_candidates[:10], low_quality


def build_link_relevance_text(candidate: dict, lang: str) -> str:
    source_labels = {
        "zh": {
            "text": "链接文字匹配",
            "url": "URL 匹配",
            "title": "title 属性匹配",
            "aria": "aria-label 匹配",
        },
        "en": {
            "text": "Matched in link text",
            "url": "Matched in URL",
            "title": "Matched in title attribute",
            "aria": "Matched in aria-label",
        },
    }[lang]

    ordered_sources = []
    for source_key in candidate.get("matched_sources", []):
        if source_key not in ordered_sources:
            ordered_sources.append(source_key)

    if not ordered_sources:
        return ""

    return " / ".join(source_labels[source_key] for source_key in ordered_sources)


def build_link_preview_text(candidate: dict, lang: str) -> str:
    title_line = candidate["title"]
    source_title = candidate.get("source_title") or candidate["url"]
    relevance = build_link_relevance_text(candidate, lang)
    if lang == "zh":
        return f"链接文字：{title_line}\n来源页面：{source_title}\n相关性说明：{relevance}"
    return f"Link Text: {title_line}\nSource Page: {source_title}\nRelevance: {relevance}"


def build_course_planning_prompt(
    lang: str,
    topic: str,
    project_keywords: str,
    start_url: str,
    learning_goal: str,
    difficulty: str,
    resources: list[dict],
) -> str:
    resource_blocks = []
    for index, item in enumerate(resources[:5], start=1):
        preview = (item.get("content_preview") or "")[:1000]
        resource_blocks.append(
            "\n".join(
                [
                    f"[资料 {index}]" if lang == "zh" else f"[Resource {index}]",
                    f"标题: {item.get('title') or '未命名'}" if lang == "zh" else f"Title: {item.get('title') or 'Untitled'}",
                    f"网址: {item.get('url') or ''}" if lang == "zh" else f"URL: {item.get('url') or ''}",
                    f"关键词: {item.get('keywords') or ''}" if lang == "zh" else f"Keywords: {item.get('keywords') or ''}",
                    f"正文预览: {preview}" if lang == "zh" else f"Content Preview: {preview}",
                ]
            )
        )

    resources_text = "\n\n".join(resource_blocks) if resource_blocks else ("当前没有可用资料。" if lang == "zh" else "There are no available resources yet.")

    if lang == "zh":
        return f"""你是一名课程设计助手。请基于下面的学习项目需求和参考资料，生成一个适合自学者使用的“AI 自动课程生成系统”课程规划。

请严格按以下结构输出：
1. 学习路线
2. 章节大纲
3. 每章学习目标
4. 每章核心知识点
5. 每章课后习题
6. 每章实践任务
7. 推荐学习顺序
8. 哪些内容先学，哪些内容后学
9. 学完后应该能做出什么项目

要求：
- 使用中文输出
- 内容要清晰、具体、可执行
- 不要输出与课程规划无关的解释
- 参考资料只作为辅助，不要逐字复述

学习项目输入：
- 学习主题：{topic}
- 关键词：{project_keywords}
- 起始网址：{start_url}
- 学习目标：{learning_goal}
- 难度：{difficulty}

参考资料（最多 5 条）：
{resources_text}
"""

    return f"""You are a course design assistant. Based on the learning project request and reference materials below, generate a structured self-study course plan.

Please output exactly these sections:
1. Learning Path
2. Chapter Outline
3. Learning Goal for Each Chapter
4. Core Knowledge Points for Each Chapter
5. Post-Chapter Exercises
6. Practice Tasks for Each Chapter
7. Recommended Learning Sequence
8. What to Learn First and What to Learn Later
9. What Project the Learner Should Be Able to Build After Finishing

Requirements:
- Write in clear, practical English
- Keep the result structured and actionable
- Do not output unrelated explanations
- Use the reference materials only as supporting context, not as text to repeat

Learning Project Input:
- Topic: {topic}
- Keywords: {project_keywords}
- Starting URL: {start_url}
- Learning Goal: {learning_goal}
- Difficulty: {difficulty}

Reference Materials (up to 5):
{resources_text}
"""


def merge_learning_coach_resources(primary_resources: list[dict], recent_resources: list[dict]) -> list[dict]:
    merged = []
    seen_urls = set()
    for item in primary_resources + recent_resources[:5]:
        url = item.get("url") or f"resource-{len(merged)}"
        if url in seen_urls:
            continue
        seen_urls.add(url)
        merged.append(item)
    return merged[:10]


def build_learning_coach_course_prompt(
    lang: str,
    project_input: dict,
    resources: list[dict],
) -> str:
    topic = project_input["topic"]
    project_keywords = project_input["project_keywords"]
    start_url = project_input["start_url"]
    learning_goal = project_input["learning_goal"]
    difficulty = project_input["difficulty"]

    resource_blocks = []
    for index, item in enumerate(resources[:10], start=1):
        preview = (item.get("content_preview") or "")[:1000]
        if lang == "zh":
            resource_blocks.append(
                "\n".join(
                    [
                        f"[资料 {index}]",
                        f"标题：{item.get('title') or '未命名'}",
                        f"网址：{item.get('url') or ''}",
                        f"关键词：{item.get('keywords') or ''}",
                        f"正文预览：{preview}",
                    ]
                )
            )
        else:
            resource_blocks.append(
                "\n".join(
                    [
                        f"[Resource {index}]",
                        f"Title: {item.get('title') or 'Untitled'}",
                        f"URL: {item.get('url') or ''}",
                        f"Keywords: {item.get('keywords') or ''}",
                        f"Content Preview: {preview}",
                    ]
                )
            )

    if lang == "zh":
        resources_text = "\n\n".join(resource_blocks) if resource_blocks else "当前没有可用资料。"
        return f"""你是一个 AI 自动学习教练。请根据下面的学习目标和参考资料，设计一个适合自学者执行的学习项目。

请严格输出以下 9 个部分：
1. 学习路线
2. 章节大纲
3. 每章学习目标
4. 每章核心知识点
5. 每章课后习题
6. 每章实践任务
7. 推荐学习顺序
8. 哪些内容先学，哪些内容后学
9. 学完后应该能做出的项目

要求：
- 用中文输出
- 内容要清楚、具体、可执行
- 不要复制原文
- 不要输出和学习项目无关的解释
- 参考资料只作为辅助依据

学习项目输入：
- 学习主题：{topic}
- 关键词：{project_keywords}
- 起始网址：{start_url}
- 学习目标：{learning_goal}
- 难度：{difficulty}

参考资料：
{resources_text}
"""

    resources_text = "\n\n".join(resource_blocks) if resource_blocks else "There are no available resources yet."
    return f"""You are an AI automatic learning coach. Design an actionable self-study project based on the learning goal and reference materials below.

Please output exactly these 9 sections:
1. Learning Path
2. Chapter Outline
3. Learning Goal for Each Chapter
4. Core Knowledge Points for Each Chapter
5. Post-Chapter Exercises
6. Practice Tasks for Each Chapter
7. Recommended Learning Sequence
8. What to Learn First and What to Learn Later
9. What Project the Learner Should Be Able to Build After Finishing

Requirements:
- Write in clear, practical English
- Keep the plan specific and actionable
- Do not copy the source text
- Do not output unrelated explanations
- Use the reference materials only as supporting context

Learning Project Input:
- Topic: {topic}
- Keywords: {project_keywords}
- Starting URL: {start_url}
- Learning Goal: {learning_goal}
- Difficulty: {difficulty}

Reference Materials:
{resources_text}
"""


def build_learning_coach_fallback_preview(candidate: dict, lang: str) -> str:
    relevance = build_link_relevance_text(candidate, lang)
    matched_keywords = ", ".join(candidate.get("matched_keywords", []))
    if lang == "zh":
        return "\n".join(
            [
                f"链接文字：{candidate.get('title') or ''}",
                f"网址：{candidate.get('url') or ''}",
                f"匹配关键词：{matched_keywords}",
                f"相关性说明：{relevance}",
                "正文读取失败，已保存链接基础信息。",
            ]
        )
    return "\n".join(
        [
            f"Link Text: {candidate.get('title') or ''}",
            f"URL: {candidate.get('url') or ''}",
            f"Matched Keywords: {matched_keywords}",
            f"Relevance: {relevance}",
            "Content read failed, so basic link information was saved.",
        ]
    )


def run_learning_coach_project(
    project_input: dict,
    lang: str,
) -> dict:
    topic = project_input["topic"]
    project_keywords = project_input["project_keywords"]
    start_url = project_input["start_url"]
    learning_goal = project_input["learning_goal"]
    difficulty = project_input["difficulty"]

    result = {
        "candidates": [],
        "saved_resources": [],
        "failed_resources": [],
        "messages": [],
        "prompt": "",
    }

    try:
        _source_title, candidates, low_quality = discover_related_links(start_url, project_keywords, lang)
    except ValueError as exc:
        candidates = []
        low_quality = False
        result["messages"].append(str(exc))
    result["candidates"] = candidates
    result["low_quality_candidates"] = low_quality

    existing_resources = db.fetch_resources()
    existing_by_url = {
        item.get("url"): item
        for item in existing_resources
        if item.get("url")
    }
    prompt_primary_resources = []

    for candidate in candidates[:5]:
        matched_keywords = ", ".join(candidate.get("matched_keywords", []))
        existing_resource = existing_by_url.get(candidate["url"])
        if existing_resource:
            prompt_primary_resources.append(existing_resource)
            continue

        try:
            page_title, content_preview = extract_page_preview(candidate["url"], lang)
        except ValueError:
            fallback_preview = build_learning_coach_fallback_preview(candidate, lang)
            resource = {
                "title": candidate["title"],
                "url": candidate["url"],
                "keywords": matched_keywords,
                "content_preview": fallback_preview,
                "note": str(t(lang, "coach_fallback_note")),
            }
            db.add_resource(
                resource["title"],
                resource["url"],
                resource["keywords"],
                resource["content_preview"],
                resource["note"],
            )
            result["failed_resources"].append(resource)
            prompt_primary_resources.append(resource)
        else:
            resource = {
                "title": page_title or candidate["title"],
                "url": sanitize_url_value(candidate["url"]),
                "keywords": matched_keywords,
                "content_preview": content_preview[:MAX_PREVIEW_LENGTH],
                "note": str(t(lang, "coach_success_note")),
            }
            is_valid_resource, _quality_score = evaluate_resource_quality(resource)
            if not is_valid_resource:
                continue
            db.add_resource(
                resource["title"],
                resource["url"],
                resource["keywords"],
                resource["content_preview"],
                resource["note"],
            )
            result["saved_resources"].append(resource)
            prompt_primary_resources.append(resource)

    recent_resources = db.fetch_resources()[:5]
    prompt_resources = merge_learning_coach_resources(prompt_primary_resources, recent_resources)
    result["prompt"] = build_learning_coach_course_prompt(
        lang,
        project_input,
        prompt_resources,
    )
    return result


def render_learning_coach(lang: str) -> None:
    with st.form("learning_coach_form"):
        left_col, right_col = st.columns(2)
        with left_col:
            topic = st.text_input(str(t(lang, "coach_topic")), key="coach_topic_input")
            project_keywords = st.text_input(
                str(t(lang, "keywords")),
                placeholder=str(t(lang, "placeholder_keywords")),
                key="coach_keywords_input",
            )
            start_url = st.text_input(str(t(lang, "url")), placeholder="https://example.com", key="coach_start_url_input")
        with right_col:
            learning_goal = st.text_area(str(t(lang, "coach_goal")), height=128, key="coach_goal_input")
            difficulty = st.selectbox(
                str(t(lang, "coach_difficulty")),
                options=list(t(lang, "coach_difficulty_options")),
                key="coach_difficulty_input",
            )
        submitted = st.form_submit_button(str(t(lang, "coach_start")), type="primary")

    if submitted:
        required_values = [
            topic.strip(),
            project_keywords.strip(),
            start_url.strip(),
            learning_goal.strip(),
            difficulty,
        ]
        if not all(required_values):
            st.warning(str(t(lang, "coach_missing_input")))
        elif not is_valid_web_url(start_url.strip()):
            st.warning(str(t(lang, "invalid_url")))
        else:
            project_input = {
                "topic": topic.strip(),
                "project_keywords": project_keywords.strip(),
                "start_url": start_url.strip(),
                "learning_goal": learning_goal.strip(),
                "difficulty": difficulty,
            }
            result = run_learning_coach_project(
                project_input,
                lang,
            )
            result["project_input"] = project_input
            st.session_state["learning_coach_result"] = result
            st.session_state["learning_coach_prompt_output"] = result["prompt"]

    result = st.session_state.get("learning_coach_result")
    if not result:
        return

    if result.get("messages"):
        for message in result["messages"]:
            st.warning(message)
    elif not result.get("candidates"):
        st.info(str(t(lang, "coach_no_candidates")))
    else:
        st.success(str(t(lang, "coach_running_done")))

    if result.get("low_quality_candidates"):
        st.warning(str(t(lang, "low_quality_links_hint")))

    metric_col_1, metric_col_2, metric_col_3 = st.columns(3)
    metric_col_1.metric(str(t(lang, "coach_candidates_found")), len(result.get("candidates", [])))
    metric_col_2.metric(str(t(lang, "coach_saved_resources")), len(result.get("saved_resources", [])))
    metric_col_3.metric(str(t(lang, "coach_failed_resources")), len(result.get("failed_resources", [])))

    if result.get("failed_resources"):
        st.warning(str(t(lang, "coach_fallback_hint")))

    with st.expander(str(t(lang, "coach_saved_resources")), expanded=False):
        resources_to_show = result.get("saved_resources", []) + result.get("failed_resources", [])
        if resources_to_show:
            for item in resources_to_show:
                st.markdown(f"**{item.get('title') or t(lang, 'unnamed')}**")
                st.code(sanitize_url_value(item.get("url") or ""))
                st.write(item.get("keywords") or "")
        else:
            st.caption(str(t(lang, "no_resource")))

    st.caption(str(t(lang, "coach_prompt_hint")))
    if "learning_coach_prompt_output" not in st.session_state:
        st.session_state["learning_coach_prompt_output"] = result.get("prompt", "")
    st.text_area(
        str(t(lang, "coach_prompt")),
        height=460,
        key="learning_coach_prompt_output",
    )


def render_course_generator(resources: list[dict], lang: str) -> None:
    labels = {
        "zh": {
            "section": "学习项目生成器",
            "topic": "学习主题",
            "keywords": "关键词",
            "start_url": "起始网址",
            "goal": "学习目标",
            "difficulty": "难度",
            "difficulty_options": ["入门", "进阶", "实战"],
            "generate": "生成 AI 课程规划提示词",
            "resources": "可用资料列表",
            "prompt": "课程规划提示词",
            "prompt_hint": "生成后可复制到任意 AI 工具中使用，不会自动调用 AI，也不会写入数据库。",
            "no_resources": "当前还没有资料，提示词会只基于学习项目输入生成。",
            "empty_prompt": "先填写左侧学习项目内容，再点击“生成 AI 课程规划提示词”。",
            "title": "标题",
            "url": "网址",
            "preview": "正文预览",
            "placeholder_topic": "例如：Python 自动化学习路径",
            "placeholder_keywords": "例如：Python, 自动化, 爬虫, SQLite",
            "placeholder_start_url": "https://example.com",
            "placeholder_goal": "例如：希望 30 天内完成一个可运行的小项目",
        },
        "en": {
            "section": "Learning Project Generator",
            "topic": "Learning Topic",
            "keywords": "Keywords",
            "start_url": "Starting URL",
            "goal": "Learning Goal",
            "difficulty": "Difficulty",
            "difficulty_options": ["Beginner", "Intermediate", "Hands-on"],
            "generate": "Generate AI Course Planning Prompt",
            "resources": "Available Resources",
            "prompt": "Course Planning Prompt",
            "prompt_hint": "You can copy the generated prompt into any AI tool. It will not call AI automatically and will not write anything to the database.",
            "no_resources": "There are no saved resources yet. The prompt will be generated only from the learning project inputs.",
            "empty_prompt": "Fill in the learning project fields on the left, then click “Generate AI Course Planning Prompt”.",
            "title": "Title",
            "url": "URL",
            "preview": "Content Preview",
            "placeholder_topic": "For example: Python automation learning path",
            "placeholder_keywords": "For example: Python, automation, crawler, SQLite",
            "placeholder_start_url": "https://example.com",
            "placeholder_goal": "For example: Build a runnable small project within 30 days",
        },
    }[lang]

    st.subheader(labels["section"])
    left_col, middle_col, right_col = st.columns([1, 1, 1.2])

    with left_col:
        topic = st.text_input(labels["topic"], placeholder=labels["placeholder_topic"], key="course_topic")
        project_keywords = st.text_input(labels["keywords"], placeholder=labels["placeholder_keywords"], key="course_keywords")
        start_url = st.text_input(labels["start_url"], placeholder=labels["placeholder_start_url"], key="course_start_url")
        learning_goal = st.text_area(labels["goal"], placeholder=labels["placeholder_goal"], height=140, key="course_goal")
        difficulty = st.selectbox(labels["difficulty"], options=labels["difficulty_options"], key="course_difficulty")
        generate_clicked = st.button(labels["generate"], key="generate_course_prompt")

    selected_course_resources, low_relevance = select_course_resources(resources, project_keywords)
    low_relevance_message = "当前知识库资料与关键词相关性较低，建议先添加相关资料。"
    if lang == "en":
        low_relevance_message = "The current knowledge base has low relevance to these keywords. Consider adding related resources first."

    if generate_clicked:
        prompt_text = build_course_planning_prompt(
            lang,
            topic.strip(),
            project_keywords.strip(),
            start_url.strip(),
            learning_goal.strip(),
            difficulty,
            selected_course_resources,
        )
        st.session_state["course_prompt_text"] = prompt_text
        st.session_state["course_prompt_output"] = prompt_text
        st.session_state["course_low_relevance"] = low_relevance

    with middle_col:
        st.subheader(labels["resources"])
        if selected_course_resources:
            if low_relevance:
                st.warning(low_relevance_message)
            for item in selected_course_resources:
                preview = (item.get("content_preview") or "")[:1000]
                st.markdown(f"**{labels['title']}**: {item.get('title') or t(lang, 'unnamed')}")
                st.write(f"{labels['url']}: {item.get('url') or ''}")
                st.write(f"{t(lang, 'keywords')}: {item.get('keywords') or ''}")
                st.text_area(
                    f"{labels['preview']} #{item['id']}",
                    value=preview,
                    height=140,
                    disabled=True,
                    key=f"course_preview_{item['id']}",
                )
        else:
            st.info(labels["no_resources"])

    with right_col:
        st.subheader(labels["prompt"])
        st.caption(labels["prompt_hint"])
        st.text_area(
            labels["prompt"],
            height=520,
            key="course_prompt_output",
        )
        if st.session_state.get("course_low_relevance"):
            st.warning(low_relevance_message)
        if not st.session_state.get("course_prompt_output"):
            st.caption(labels["empty_prompt"])


def render_link_discovery(lang: str) -> None:
    labels = {
        "zh": {
            "section": "起始网址相关资料发现",
            "start_url": "起始网址",
            "keywords": "关键词",
            "discover": "发现相关资料",
            "candidates": "候选资料",
            "title": "标题",
            "url": "URL",
            "matched_keywords": "匹配关键词",
            "relevance": "相关性说明",
            "save": "保存到知识库",
            "saved": "已保存到知识库。",
            "save_note": "由起始网址相关资料发现功能保存",
            "empty_url": "请先输入起始网址。",
            "empty_keywords": "请先输入关键词。",
            "no_results": "当前页面没有发现和关键词相关的链接。",
            "source_page": "来源页面",
        },
        "en": {
            "section": "Starting URL Related Resource Discovery",
            "start_url": "Starting URL",
            "keywords": "Keywords",
            "discover": "Discover Related Resources",
            "candidates": "Candidate Resources",
            "title": "Title",
            "url": "URL",
            "matched_keywords": "Matched Keywords",
            "relevance": "Relevance",
            "save": "Save to Knowledge Base",
            "saved": "Saved to the knowledge base.",
            "save_note": "Saved by the starting URL related resource discovery feature",
            "empty_url": "Please enter a starting URL first.",
            "empty_keywords": "Please enter keywords first.",
            "no_results": "No links related to the keywords were found on this page.",
            "source_page": "Source Page",
        },
    }[lang]

    st.subheader(labels["section"])
    start_url = st.text_input(labels["start_url"], placeholder="https://example.com", key="link_discovery_start_url")
    raw_keywords = st.text_input(labels["keywords"], placeholder=str(t(lang, "placeholder_keywords")), key="link_discovery_keywords")

    if st.button(labels["discover"], key="link_discovery_button"):
        if not start_url.strip():
            st.warning(labels["empty_url"])
        elif not raw_keywords.strip():
            st.warning(labels["empty_keywords"])
        else:
            try:
                source_title, candidates, low_quality = discover_related_links(start_url.strip(), raw_keywords.strip(), lang)
            except ValueError as exc:
                st.session_state["link_discovery_candidates"] = []
                st.session_state["link_discovery_source_title"] = None
                st.session_state["link_discovery_low_quality"] = False
                st.error(str(exc))
            else:
                st.session_state["link_discovery_candidates"] = candidates
                st.session_state["link_discovery_source_title"] = source_title
                st.session_state["link_discovery_saved_urls"] = []
                st.session_state["link_discovery_low_quality"] = low_quality

    candidates = st.session_state.get("link_discovery_candidates", [])
    source_title = st.session_state.get("link_discovery_source_title")
    saved_urls = set(st.session_state.get("link_discovery_saved_urls", []))
    low_quality = st.session_state.get("link_discovery_low_quality", False)
    feedback_message = st.session_state.pop("link_discovery_feedback_message", "")
    feedback_level = st.session_state.pop("link_discovery_feedback_level", "success")

    if feedback_message:
        if feedback_level == "warning":
            st.warning(feedback_message)
        else:
            st.success(feedback_message)

    if candidates:
        st.caption(f"{labels['source_page']}: {source_title}")
        if low_quality:
            st.warning(str(t(lang, "low_quality_links_hint")))
        st.markdown(f"**{labels['candidates']}**")
        for candidate in candidates:
            matched_keywords = ", ".join(candidate["matched_keywords"])
            relevance = build_link_relevance_text(candidate, lang)
            st.markdown(f"**{labels['title']}**: {candidate['title']}")
            st.write(f"{labels['url']}:")
            st.code(sanitize_url_value(candidate['url']))
            st.write(f"{labels['matched_keywords']}: {matched_keywords}")
            st.write(f"{labels['relevance']}: {relevance}")

            disabled = candidate["url"] in saved_urls
            save_col, read_col = st.columns(2)
            if save_col.button(labels["save"], key=f"save_discovered_{candidate['url']}", disabled=disabled):
                db.add_resource(
                    candidate["title"],
                    candidate["url"],
                    matched_keywords,
                    build_link_preview_text(candidate, lang),
                    labels["save_note"],
                )
                updated_saved_urls = list(saved_urls | {candidate["url"]})
                st.session_state["link_discovery_saved_urls"] = updated_saved_urls
                st.session_state["link_discovery_feedback_message"] = labels["saved"]
                st.session_state["link_discovery_feedback_level"] = "success"
                st.rerun()
            if read_col.button(str(t(lang, "read_and_save")), key=f"read_and_save_{candidate['url']}", disabled=disabled):
                try:
                    page_title, content_preview = extract_page_preview(candidate["url"], lang)
                except ValueError:
                    db.add_resource(
                        candidate["title"],
                        candidate["url"],
                        matched_keywords,
                        build_link_preview_text(candidate, lang),
                        str(t(lang, "read_and_save_fallback_note")),
                    )
                    st.session_state["link_discovery_feedback_message"] = str(t(lang, "read_and_save_fallback_hint"))
                    st.session_state["link_discovery_feedback_level"] = "warning"
                else:
                    db.add_resource(
                        page_title or candidate["title"],
                        candidate["url"],
                        matched_keywords,
                        content_preview,
                        str(t(lang, "read_and_save_note")),
                    )
                    st.session_state["link_discovery_feedback_message"] = labels["saved"]
                    st.session_state["link_discovery_feedback_level"] = "success"
                updated_saved_urls = list(saved_urls | {candidate["url"]})
                st.session_state["link_discovery_saved_urls"] = updated_saved_urls
                st.rerun()
    elif st.session_state.get("link_discovery_candidates") == [] and st.session_state.get("link_discovery_source_title") is not None:
        if start_url.strip() and raw_keywords.strip():
            st.info(labels["no_results"])


def split_domestic_keywords(raw: str) -> list[str]:
    parts = re.split(r"[，,;；\s]+", raw or "")
    tokens: list[str] = []
    seen = set()
    for part in parts:
        token = clean_text(part).lower()
        if not token or token in seen:
            continue
        seen.add(token)
        tokens.append(token)
    return tokens


def extract_candidate_urls(raw: str) -> list[str]:
    if not raw.strip():
        return []

    urls: list[str] = []
    seen = set()
    pattern = r"https?://[^\s<>'\"，。；、））》]+"
    for match in re.findall(pattern, raw):
        normalized = sanitize_url_value(match)
        normalized, _fragment = urldefrag(normalized)
        if normalized in seen:
            continue
        seen.add(normalized)
        urls.append(normalized)
    return urls


def classify_domestic_source(url: str) -> tuple[str, int, str]:
    clean_url = sanitize_url_value(url).lower()
    domain = urlparse(clean_url).netloc.lower()

    foreign_hints = ["github.com", "openai.com", "arxiv.org", "medium.com", "substack.com"]
    if any(hint in clean_url for hint in foreign_hints):
        return "foreign", 0, "本轮不作为主来源"

    official_hints = ["gov.cn", "edu.cn", "eea", "kszx", "gaokao", "ea.gov"]
    if any(hint in domain for hint in official_hints):
        return "official", 92, "官方政策/教育机构"

    if "bilibili.com" in domain:
        return "bilibili", 78, "B站教学视频"

    course_hints = ["xuetangx.com", "icourse163.org", "smartedu.cn", "mooc"]
    if any(hint in domain for hint in course_hints):
        return "course", 86, "正规课程平台"

    auxiliary_hints = ["zhihu.com", "eol.cn", "chsi.com.cn", "chinaeol.com"]
    if any(hint in domain for hint in auxiliary_hints):
        return "auxiliary", 58, "辅助资料"

    if domain.endswith(".cn") or ".cn" in domain:
        return "domestic", 62, "国内站点"

    return "foreign", 0, "本轮不作为主来源"


def is_bad_learning_page(title: str, preview: str, url: str) -> tuple[bool, str]:
    combined = f"{title} {preview} {url}".lower()
    clean_title = clean_text(title)
    clean_preview = clean_text(preview)

    if not clean_title and not clean_preview:
        return True, "标题和正文都为空"
    if len(clean_preview) < 120:
        return True, "正文太短"

    blocked_markers = [
        "cannot get",
        "404",
        "not found",
        "请登录",
        "登录",
        "sign in",
        "广告",
        "marketing",
        "captcha",
        "verify you are human",
        "access denied",
        "request blocked",
    ]
    if any(marker in combined for marker in blocked_markers):
        return True, "页面像登录页、错误页或广告页"

    non_html_hints = NON_HTML_FILE_HINTS + ["api", "/api/", "download", "signin", "login", "auth"]
    if any(hint in url.lower() for hint in non_html_hints):
        return True, "不是适合自动读取的页面"

    return False, ""



def domestic_source_label(source_type: str) -> str:
    return {
        "official": "????",
        "bilibili": "B???",
        "course": "????",
        "auxiliary": "????",
        "domestic": "????",
        "foreign": "???",
    }.get(source_type, "???")


def build_domestic_search_entries(project_input: dict) -> list[dict]:
    topic = clean_text(project_input.get("topic") or "")
    keywords = clean_text(project_input.get("keywords") or "")
    province = clean_text(project_input.get("province") or "")
    platform_key = project_input.get("platform_key") or "mixed"
    exam_mode = bool(project_input.get("exam_mode"))

    search_entries: list[dict] = []

    def add_entry(group: str, label: str, query: str, reason: str, url: str | None = None) -> None:
        search_entries.append(
            {
                "group": group,
                "label": label,
                "query": query,
                "url": url or build_baidu_search_url(query),
                "reason": reason,
            }
        )

    province_prefix = f"{province} " if province else ""

    official_entries = [
        (f"?????{province_prefix}{topic} ?????".strip(), f"{province_prefix}{topic} ?????".strip(), "??????????????????????"),
        (f"?????{province_prefix}{topic} ???".strip(), f"{province_prefix}{topic} ???".strip(), "????????????"),
        (f"?????{province_prefix}{topic} ????".strip(), f"{province_prefix}{topic} ????".strip(), "??????????????????"),
        (f"?????{province_prefix}{topic} ????".strip(), f"{province_prefix}{topic} ????".strip(), "????????????"),
    ]
    bilibili_entries = [
        ("B??????? ?? ???", "??? ?? ???", "?????????????"),
        ("B??????? ?? ???", "??? ?? ???", "???????????"),
        ("B??????? ?? ??", "??? ?? ??", "??????????????"),
        ("B??????? ????", "??? ????", "??????????????"),
    ]
    course_entries = [
        ("????MOOC ?????? ??", "site:icourse163.org ??? ??", "???????????????"),
        ("???? ???????", "site:xuetangx.com ????", "?????????"),
        ("???????? ??????", "site:smartedu.cn ???", "????????????"),
    ]
    auxiliary_entries = [
        ("?????? ?????? ??", "site:eol.cn ??? ??", "????????????????"),
        ("?? ?????? ????", "site:zhihu.com ??? ????", "????????????"),
    ]

    if exam_mode:
        add_entry(
            "official",
            f"?????{province_prefix}??? ??".strip(),
            f"{province_prefix}??? ??".strip(),
            "?????????????? / ???????????????",
        )

    if platform_key in {"policy", "mixed"}:
        for label, query, reason in official_entries:
            add_entry("official", label, query, reason)

    if platform_key in {"bilibili", "mixed"}:
        for label, query, reason in bilibili_entries:
            add_entry(
                "bilibili",
                label,
                query,
                reason,
                url=f"https://search.bilibili.com/all?keyword={quote_plus(query)}",
            )

    if platform_key in {"mooc", "xuetangx", "mixed"}:
        for label, query, reason in course_entries:
            add_entry("course", label, query, reason)

    if platform_key == "mixed":
        for label, query, reason in auxiliary_entries:
            add_entry("auxiliary", label, query, reason)

    if not search_entries:
        add_entry(
            "official",
            f"?????{province_prefix}{topic} ?????".strip(),
            f"{province_prefix}{topic} ?????".strip(),
            "?????????",
        )

    return search_entries[:10]


def build_baidu_search_url(query: str) -> str:
    return f"https://www.baidu.com/s?wd={quote_plus(query)}"


def score_domestic_link(url: str, title: str, preview: str, project_input: dict) -> tuple[int, str, str, str]:
    source_type, source_score, source_reason = classify_domestic_source(url)
    if source_type == "foreign":
        return 0, "???", source_reason, "???????"

    clean_title = clean_text(title)
    clean_preview = clean_text(preview)
    combined = f"{url} {clean_title} {clean_preview}".lower()
    matched_keywords = [token for token in split_domestic_keywords(project_input["keywords"]) if token in combined]

    score = source_score + len(matched_keywords) * 8

    stage_key = project_input["stage_key"]
    stage_hints = {
        "beginner": ["??", "??", "??", "??", "intro", "getting-started"],
        "intermediate": ["??", "??", "??", "??", "??"],
        "sprint": ["??", "??", "??", "??", "??", "??"],
    }
    if any(hint in combined for hint in stage_hints.get(stage_key, [])):
        score += 10

    if project_input.get("exam_mode") and "???" in combined:
        score += 8

    if any(token in combined for token in ["??", "2024", "2025", "2026", "updated"]):
        score += 3

    bad_signals = ["??", "??", "???", "??", "??", "??", "??", "??app", "??"]
    if any(token in combined for token in bad_signals):
        score -= 20

    if len(clean_preview) < 180:
        score -= 15

    score = max(0, min(100, score))
    if score >= 75:
        status = "??"
        stage_fit = "??????"
    elif score >= 45:
        status = "???"
        stage_fit = "??????"
    else:
        status = "???"
        stage_fit = "???????"

    reason_bits = [source_reason]
    if matched_keywords:
        reason_bits.append("??????" + "?".join(matched_keywords))
    if stage_key == "beginner":
        reason_bits.append("?????")
    elif stage_key == "intermediate":
        reason_bits.append("?????")
    else:
        reason_bits.append("???????")
    if project_input.get("exam_mode"):
        reason_bits.append("???????????")

    return score, status, "?".join(reason_bits), stage_fit


def evaluate_domestic_candidate(raw_url: str, project_input: dict, lang: str) -> dict:
    normalized_url = sanitize_url_value(raw_url)
    normalized_url, _fragment = urldefrag(normalized_url)
    source_type, base_score, source_reason = classify_domestic_source(normalized_url)

    result = {
        "title": normalized_url,
        "url": normalized_url,
        "score": 0,
        "status": "???",
        "source_type": source_type,
        "source_label": domestic_source_label(source_type),
        "can_open": False,
        "stage_fit": "???????",
        "reason": source_reason,
        "preview": "",
        "matched_keywords": [],
    }

    if not is_valid_web_url(normalized_url):
        result["reason"] = "URL ????????"
        return result

    if source_type == "foreign":
        return result

    if any(normalized_url.lower().endswith(ext) for ext in NON_HTML_FILE_HINTS):
        result["reason"] = "?? HTML ???"
        return result

    try:
        page_title, content_preview = extract_page_preview(normalized_url, lang)
    except ValueError as exc:
        result["score"] = max(0, base_score - 30)
        result["status"] = "????"
        result["reason"] = str(exc)
        return result

    page_title = page_title or normalized_url
    content_preview = content_preview[:MAX_PREVIEW_LENGTH]
    result["can_open"] = True

    unusable, unusable_reason = is_bad_learning_page(page_title, content_preview, normalized_url)
    if unusable:
        result.update(
            {
                "title": page_title,
                "preview": content_preview,
                "score": max(0, base_score // 2),
                "status": "???",
                "reason": unusable_reason,
            }
        )
        return result

    score, status, reason, stage_fit = score_domestic_link(normalized_url, page_title, content_preview, project_input)
    matched_keywords = [token for token in split_domestic_keywords(project_input["keywords"]) if token in f"{normalized_url} {page_title} {content_preview}".lower()]
    result.update(
        {
            "title": page_title,
            "score": score,
            "status": status,
            "reason": reason,
            "stage_fit": stage_fit,
            "preview": content_preview,
            "matched_keywords": matched_keywords,
        }
    )
    return result


def build_domestic_learning_prompt(project_input: dict, search_entries: list[dict], validated_links: list[dict]) -> str:
    topic = project_input["topic"]
    platform = project_input["platform_label"]
    keywords = project_input["keywords"]
    province = project_input["province"] or "???"
    stage = project_input["stage_label"]
    goal = project_input["goal"]

    ranked_links = [item for item in validated_links if item.get("score", 0) >= 45]
    ranked_links = sorted(ranked_links, key=lambda row: (-row["score"], row["url"]))[:5]

    if ranked_links:
        lines = []
        for index, item in enumerate(ranked_links, start=1):
            lines.append(
                f"{index}. {item.get('title')}\n"
                f"   URL?{item.get('url')}\n"
                f"   ?????{item.get('source_label')}\n"
                f"   ??????{'?' if item.get('can_open') else '?'}\n"
                f"   ?????{item.get('score', 0)}\n"
                f"   ???????{item.get('stage_fit')}\n"
                f"   ?????{item.get('reason')}"
            )
        reference_text = "\n".join(lines)
    else:
        reference_text = "????????????????????????????????????"

    search_text = "\n".join(
        [
            f"- {item['label']}\n  ???{item['reason']}"
            for item in search_entries
        ]
    )

    intro = "???????????????????????????????????????????????? AI ??????"
    special_note = (
        "?????????????????????? / ????????????????"
        if project_input.get("exam_mode")
        else "???????????????????"
    )

    return f"""{intro}

???
1. ??????????
2. ???? / ????
3. ?????????
4. ????
5. ????
6. ??????
7. ?????
8. ????
9. ????
10. ????????

?????
- ???{province}
- ?????{stage}
- ?????{platform}
- ????????????????????
- ?????????????????
- ?????? AI API??????????????
- ???????????????????????????

?????
- ?????{topic}
- ????{keywords}
- ?????{goal}

???????
{reference_text}

???????
{search_text}

?????
{special_note}
"""
def run_china_learning_coach(project_input: dict, candidate_links_raw: str, lang: str) -> dict:
    messages: list[str] = []
    validated_links: list[dict] = []

    if project_input.get("exam_mode") and not project_input.get("province"):
        messages.append("?????????????????????????????")

    if project_input.get("exam_mode"):
        messages.append("???????????????? / ????????????????")

    search_entries = build_domestic_search_entries(project_input)
    candidate_urls = extract_candidate_urls(candidate_links_raw)

    for raw_url in candidate_urls[:10]:
        validated_links.append(evaluate_domestic_candidate(raw_url, project_input, lang))

    validated_links = sorted(validated_links, key=lambda item: (-item.get("score", 0), item.get("url", "")))

    if not candidate_urls:
        messages.append("????????????????????????????????????")
    elif not any(item.get("score", 0) >= 45 for item in validated_links):
        messages.append("?????????????????????????????????")

    prompt = build_domestic_learning_prompt(project_input, search_entries, validated_links)
    return {
        "messages": messages,
        "search_entries": search_entries,
        "candidate_results": validated_links,
        "prompt": prompt,
        "candidate_count": len(candidate_urls),
        "usable_count": sum(1 for item in validated_links if item.get("score", 0) >= 45),
        "official_count": sum(1 for item in validated_links if item.get("source_type") == "official" and item.get("score", 0) >= 45),
    }
def render_search_entry_group(group_label: str, items: list[dict]) -> None:
    st.markdown(f"**{group_label}**")
    for item in items:
        label = escape(sanitize_url_value(item.get("label") or ""))
        url = escape(sanitize_url_value(item.get("url") or ""), quote=True)
        reason = escape(clean_text(item.get("reason") or ""))
        st.markdown(
            f"""
<div style="padding:0.72rem 0.9rem;border:1px solid rgba(49,51,63,0.18);border-radius:10px;margin:0.35rem 0 0.7rem 0;">
  <div><a href="{url}" target="_blank" rel="noreferrer noopener">{label}</a></div>
  <div style="font-size:0.9rem;opacity:0.8;margin-top:0.25rem;">{reason}</div>
</div>
""",
            unsafe_allow_html=True,
        )


def render_china_learning_coach(lang: str) -> None:
    labels = {
        "zh": {
            "title": "????????????",
            "caption": "?????????????????????????????????? AI ?????????",
            "topic": "????",
            "platform": "????",
            "platform_options": ["B?", "????", "????MOOC", "????", "??"],
            "keywords": "???",
            "province": "??",
            "stage": "????",
            "stage_options": ["???", "????", "??"],
            "goal": "????",
            "start": "???????????",
            "auto_result": "??????",
            "candidate_result": "????????",
            "prompt": "???????????",
            "search_entries": "??????",
            "paste_title": "??????????????",
            "paste_hint": "??????????????????? B??????????????????????????",
            "paste_placeholder": "https://example.com/a\nhttps://example.com/b",
            "no_result": "???????????????",
            "score": "????",
            "status": "??",
            "reason": "????",
            "source_type": "????",
            "can_open": "?????",
            "stage_fit": "????????",
            "matched": "?????",
            "prompt_hint": "??????????? AI ???????????? AI??????????",
        },
        "en": {
            "title": "China Domestic Learning Material Search Coach",
            "caption": "First show search entry points, then let you paste candidate links for validation, and finally generate a copyable prompt for any AI tool.",
            "topic": "Learning Topic",
            "platform": "Platform",
            "platform_options": ["Bilibili", "Official Policy", "China MOOC", "XuetangX", "Mixed"],
            "keywords": "Keywords",
            "province": "Province",
            "stage": "Current Stage",
            "stage_options": ["Beginner", "Some Progress", "Sprint"],
            "goal": "Learning Goal",
            "start": "Search and Generate Learning Plan",
            "auto_result": "Auto Processing Result",
            "candidate_result": "Candidate Link Scoring",
            "prompt": "Copyable Learning Plan Prompt",
            "search_entries": "Search Entry Suggestions",
            "paste_title": "Paste candidate links for validation",
            "paste_hint": "Open the search entry points above, then paste useful Bilibili videos, official policy links, or course pages here, one per line.",
            "paste_placeholder": "https://example.com/a\nhttps://example.com/b",
            "no_result": "Click the main button to see results here.",
            "score": "Score",
            "status": "Status",
            "reason": "Reason",
            "source_type": "Source Type",
            "can_open": "Openable",
            "stage_fit": "Fits Current Stage",
            "matched": "Matched Keywords",
            "prompt_hint": "Copy the prompt into any AI tool. It will not call AI automatically or write to the database.",
        },
    }[lang]

    st.subheader(labels["title"])
    st.caption(labels["caption"])

    with st.form("china_learning_coach_form"):
        left_col, right_col = st.columns(2)
        with left_col:
            topic = st.text_input(labels["topic"], key="china_learning_topic")
            platform_label = st.selectbox(labels["platform"], options=labels["platform_options"], key="china_learning_platform")
            keywords = st.text_input(labels["keywords"], key="china_learning_keywords")
        with right_col:
            province = st.text_input(labels["province"], key="china_learning_province")
            stage_label = st.selectbox(labels["stage"], options=labels["stage_options"], key="china_learning_stage")
            goal = st.text_area(labels["goal"], height=140, key="china_learning_goal")
        submitted = st.form_submit_button(labels["start"], type="primary")

    with st.expander(labels["paste_title"], expanded=False):
        st.caption(labels["paste_hint"])
        st.text_area(
            labels["paste_title"],
            placeholder=labels["paste_placeholder"],
            height=160,
            key="china_learning_candidate_links",
        )

    if submitted:
        if not topic.strip() or not keywords.strip() or not goal.strip() or not stage_label.strip():
            st.warning("?????????????????????????")
            return

        platform_keys = ["bilibili", "policy", "mooc", "xuetangx", "mixed"]
        stage_keys = ["beginner", "intermediate", "sprint"]
        project_input = {
            "topic": topic.strip(),
            "platform_label": platform_label,
            "platform_key": platform_keys[labels["platform_options"].index(platform_label)],
            "keywords": keywords.strip(),
            "province": province.strip(),
            "stage_label": stage_label,
            "stage_key": stage_keys[labels["stage_options"].index(stage_label)],
            "goal": goal.strip(),
            "exam_mode": "???" in f"{topic} {keywords}".lower(),
        }
        candidate_links_raw = st.session_state.get("china_learning_candidate_links", "")
        result = run_china_learning_coach(project_input, candidate_links_raw, lang)
        result["project_input"] = project_input
        st.session_state["china_learning_coach_result"] = result
        st.session_state["china_learning_coach_prompt_output"] = result["prompt"]

    result = st.session_state.get("china_learning_coach_result")
    st.subheader(labels["auto_result"])
    if not result:
        st.info(labels["no_result"])
        st.caption("???????B????????????")
        return

    for message in result.get("messages", []):
        st.warning(message)

    metric_col_1, metric_col_2, metric_col_3 = st.columns(3)
    metric_col_1.metric("????", result.get("candidate_count", 0))
    metric_col_2.metric("????", result.get("usable_count", 0))
    metric_col_3.metric("????", result.get("official_count", 0))

    st.markdown(f"**{labels['search_entries']}**")
    search_entries = result.get("search_entries", [])
    if search_entries:
        group_order = ["official", "bilibili", "course", "auxiliary"]
        group_labels = {
            "official": "??????",
            "bilibili": "B?????",
            "course": "??????",
            "auxiliary": "??????",
        }
        for group in group_order:
            items = [item for item in search_entries if item.get("group") == group]
            if items:
                render_search_entry_group(group_labels[group], items)
    else:
        st.caption("??????????????????????")

    st.subheader(labels["candidate_result"])
    candidate_results = result.get("candidate_results", [])
    if candidate_results:
        for item in candidate_results:
            st.markdown(f"**{labels['title']}**?{item.get('title')}")
            st.write(f"{labels['source_type']}?{item.get('source_label')}")
            st.write(f"{labels['can_open']}?{'?' if item.get('can_open') else '?'}")
            st.write(f"{labels['score']}?{item.get('score', 0)}")
            st.write(f"{labels['stage_fit']}?{item.get('stage_fit')}")
            if item.get("matched_keywords"):
                st.write(f"{labels['matched']}?{', '.join(item['matched_keywords'])}")
            st.write(f"{labels['reason']}?{item.get('reason')}")
            st.code(sanitize_url_value(item.get("url") or ""))
            preview = clean_text(item.get("preview") or "")
            if preview:
                st.text_area(
                    f"{labels['title']} #{sanitize_url_value(item.get('url') or '')}",
                    value=preview[:MAX_PREVIEW_LENGTH],
                    height=180,
                    disabled=True,
                    key=f"china_candidate_preview_{item.get('url')}",
                )
            st.divider()
    else:
        st.info("????????????????????????????????????")

    st.subheader(labels["prompt"])
    st.caption(labels["prompt_hint"])
    if "china_learning_coach_prompt_output" not in st.session_state:
        st.session_state["china_learning_coach_prompt_output"] = result.get("prompt", "")
    st.text_area(
        labels["prompt"],
        height=520,
        key="china_learning_coach_prompt_output",
    )
def main() -> None:
    db.init_db()
    lang = get_language()
    st.set_page_config(page_title=str(t(lang, "page_title")), page_icon="📚", layout="wide")

    if "preview_data" not in st.session_state:
        st.session_state.preview_data = None
    if "manual_resource_title" not in st.session_state:
        clear_manual_resource_form()
    if "link_discovery_source_title" not in st.session_state:
        st.session_state["link_discovery_source_title"] = None

    st.title(str(t(lang, "learning_coach_title")))
    st.caption(str(t(lang, "learning_coach_caption")))

    with st.sidebar:
        st.subheader(str(t(lang, "status")))
        st.write(f"{t(lang, 'database')}：`{APP_DIR / 'data' / 'knowledge.db'}`")
        st.write(str(t(lang, "status_hint")))

    render_learning_coach(lang)

    resources = db.fetch_resources()
    with st.expander(str(t(lang, "coach_advanced")), expanded=False):
        st.subheader(str(t(lang, "read_webpage")))
        url = st.text_input(str(t(lang, "url")), placeholder="https://example.com", key="url_input")
        reset_preview_if_url_changed(url)

        if st.button(str(t(lang, "read_webpage")), type="primary"):
            if not url.strip():
                st.warning(str(t(lang, "enter_url_first")))
            else:
                try:
                    title, content_preview = extract_page_preview(url.strip(), lang)
                except ValueError as exc:
                    st.session_state.preview_data = None
                    st.session_state["manual_resource_url"] = url.strip()
                    st.session_state["manual_resource_source"] = url.strip()
                    st.error(str(exc))
                else:
                    st.session_state.preview_data = {
                        "title": title,
                        "url": url.strip(),
                        "content_preview": content_preview,
                    }
                    prefill_manual_resource_form(title, url.strip(), content_preview)
                    st.success(str(t(lang, "read_success")))

        preview = st.session_state.get("preview_data")
        if preview:
            st.subheader(str(t(lang, "preview_title")))
            st.text_input(str(t(lang, "webpage_title")), value=preview["title"], disabled=True)
            st.text_area(
                str(t(lang, "content_preview_short")),
                value=preview["content_preview"],
                height=260,
                disabled=True,
            )
        else:
            st.info(str(t(lang, "save_hint")))

        if url.strip() and not st.session_state.get("manual_resource_url"):
            st.session_state["manual_resource_url"] = url.strip()

        render_manual_resource_save(lang)
        render_course_generator(resources, lang)
        render_link_discovery(lang)

    resources = db.fetch_resources()
    with st.expander(str(t(lang, "coach_knowledge")), expanded=False):
        st.subheader(str(t(lang, "knowledge_base")))
        if resources:
            st.dataframe(resources, use_container_width=True, hide_index=True)
            render_resource_detail(resources, lang)
        else:
            st.info(str(t(lang, "no_resource")))

    with st.expander(str(t(lang, "coach_learning_tools")), expanded=False):
        tabs = st.tabs([
            str(t(lang, "skill_tree")),
            str(t(lang, "learning_plan")),
            str(t(lang, "practice_tasks")),
        ])

        with tabs[0]:
            st.subheader(str(t(lang, "skill_tree")))
            for line in build_skill_tree(resources, lang):
                st.write(line)

        with tabs[1]:
            st.subheader(str(t(lang, "learning_plan")))
            for item in build_learning_plan(resources, lang):
                if item.get("title"):
                    st.markdown(f"**{item['title']}**")
                if item.get("url"):
                    st.code(sanitize_url_value(item["url"]))
                st.write(item["advice"])

        with tabs[2]:
            st.subheader(str(t(lang, "practice_tasks")))
            for line in build_practice_tasks(resources, lang):
                st.write(f"- {line}")


def main() -> None:
    db.init_db()
    lang = get_language()
    st.set_page_config(page_title="中国国内学习资料搜索教练", page_icon="📘", layout="wide")

    if "preview_data" not in st.session_state:
        st.session_state.preview_data = None
    if "manual_resource_title" not in st.session_state:
        clear_manual_resource_form()
    if "link_discovery_source_title" not in st.session_state:
        st.session_state["link_discovery_source_title"] = None
    if "china_learning_coach_result" not in st.session_state:
        st.session_state["china_learning_coach_result"] = None
    if "china_learning_coach_prompt_output" not in st.session_state:
        st.session_state["china_learning_coach_prompt_output"] = ""
    if "china_learning_candidate_links" not in st.session_state:
        st.session_state["china_learning_candidate_links"] = ""

    st.title("中国国内学习资料搜索教练")
    st.caption("输入学习目标后，系统先给出国内搜索入口，再验证你粘贴的候选链接，最后生成可复制给任意 AI 的学习方案提示词。")

    with st.sidebar:
        st.subheader(str(t(lang, "status")))
        st.write(f"{t(lang, 'database')}锛歚{APP_DIR / 'data' / 'knowledge.db'}`")
        st.write(str(t(lang, "status_hint")))

    render_china_learning_coach(lang)

    with st.expander("高级功能", expanded=False):
        st.subheader(str(t(lang, "read_webpage")))
        url = st.text_input(str(t(lang, "url")), placeholder="https://example.com", key="url_input")
        reset_preview_if_url_changed(url)

        if st.button(str(t(lang, "read_webpage")), type="primary"):
            if not url.strip():
                st.warning(str(t(lang, "enter_url_first")))
            else:
                try:
                    title, content_preview = extract_page_preview(url.strip(), lang)
                except ValueError as exc:
                    st.session_state.preview_data = None
                    st.session_state["manual_resource_url"] = url.strip()
                    st.session_state["manual_resource_source"] = url.strip()
                    st.error(str(exc))
                else:
                    st.session_state.preview_data = {
                        "title": title,
                        "url": url.strip(),
                        "content_preview": content_preview,
                    }
                    prefill_manual_resource_form(title, url.strip(), content_preview)
                    st.success(str(t(lang, "read_success")))

        preview = st.session_state.get("preview_data")
        if preview:
            st.subheader(str(t(lang, "preview_title")))
            st.text_input(str(t(lang, "webpage_title")), value=preview["title"], disabled=True)
            st.text_area(
                str(t(lang, "content_preview_short")),
                value=preview["content_preview"],
                height=260,
                disabled=True,
            )
        else:
            st.info(str(t(lang, "save_hint")))

        if url.strip() and not st.session_state.get("manual_resource_url"):
            st.session_state["manual_resource_url"] = url.strip()

        render_manual_resource_save(lang)
        st.divider()
        st.subheader("旧的学习项目生成器")
        render_learning_coach(lang)
        st.divider()
        resources = db.fetch_resources()
        render_course_generator(resources, lang)
        render_link_discovery(lang)

        st.divider()
        st.subheader(str(t(lang, "coach_knowledge")))
        if resources:
            st.dataframe(resources, use_container_width=True, hide_index=True)
            render_resource_detail(resources, lang)
        else:
            st.info(str(t(lang, "no_resource")))

        st.divider()
        tabs = st.tabs([
            str(t(lang, "skill_tree")),
            str(t(lang, "learning_plan")),
            str(t(lang, "practice_tasks")),
        ])

        with tabs[0]:
            st.subheader(str(t(lang, "skill_tree")))
            for line in build_skill_tree(resources, lang):
                st.write(line)

        with tabs[1]:
            st.subheader(str(t(lang, "learning_plan")))
            for item in build_learning_plan(resources, lang):
                if item.get("title"):
                    st.markdown(f"**{item['title']}**")
                if item.get("url"):
                    st.code(sanitize_url_value(item["url"]))
                st.write(item["advice"])

        with tabs[2]:
            st.subheader(str(t(lang, "practice_tasks")))
            for line in build_practice_tasks(resources, lang):
                st.write(f"- {line}")


def domestic_source_label(source_type: str) -> str:
    return {
        "official": "官方政策",
        "bilibili": "B站视频",
        "course": "课程平台",
        "auxiliary": "辅助资料",
        "domestic": "辅助资料",
        "foreign": "低质量",
    }.get(source_type, "低质量")


def build_domestic_search_entries(project_input: dict) -> list[dict]:
    topic = clean_text(project_input.get("topic") or "")
    province = clean_text(project_input.get("province") or "")
    platform_key = project_input.get("platform_key") or "mixed"
    exam_mode = bool(project_input.get("exam_mode"))
    province_prefix = f"{province} " if province else ""
    entries: list[dict] = []

    def add(group: str, label: str, query: str, reason: str, url: str | None = None) -> None:
        entries.append({
            "group": group,
            "label": label,
            "query": query,
            "url": url or build_baidu_search_url(query),
            "reason": reason,
        })

    if exam_mode:
        add("official", f"百度搜索：{province_prefix}专升本 政策".strip(), f"{province_prefix}专升本 政策".strip(), "专升本场景优先看省教育考试院 / 教育厅，再看招生院校官方通知。")

    if platform_key in {"policy", "mixed"}:
        add("official", f"百度搜索：{province_prefix}{topic} 教育考试院".strip(), f"{province_prefix}{topic} 教育考试院".strip(), "先看省教育考试院，确认报名、考试和时间安排。")
        add("official", f"百度搜索：{province_prefix}{topic} 教育厅".strip(), f"{province_prefix}{topic} 教育厅".strip(), "再看省教育厅和官方通知。")
        add("official", f"百度搜索：{province_prefix}{topic} 招生政策".strip(), f"{province_prefix}{topic} 招生政策".strip(), "优先找招生简章、政策解读和院校通知。")
        add("official", f"百度搜索：{province_prefix}{topic} 报名时间".strip(), f"{province_prefix}{topic} 报名时间".strip(), "用于确认报名窗口和流程。")

    if platform_key in {"bilibili", "mixed"}:
        for label, query, reason in [
            ("B站搜索：专升本 英语 零基础", "专升本 英语 零基础", "先看讲解型视频，适合入门。"),
            ("B站搜索：专升本 高数 零基础", "专升本 高数 零基础", "适合补基础和跟做例题。"),
            ("B站搜索：专升本 经验 山东", "专升本 经验 山东", "结合省份经验，补充备考方法。"),
            ("B站搜索：专升本 备考计划", "专升本 备考计划", "用于安排复习节奏和阶段任务。"),
        ]:
            add("bilibili", label, query, reason, url=f"https://search.bilibili.com/all?keyword={quote_plus(query)}")

    if platform_key in {"mooc", "xuetangx", "mixed"}:
        add("course", "中国大学MOOC 搜索：专升本 英语", "site:icourse163.org 专升本 英语", "找正规课程页面，适合系统学习。")
        add("course", "学堂在线 搜索：高等数学", "site:xuetangx.com 高等数学", "适合按章节补基础。")
        add("course", "国家智慧教育平台 搜索：专升本", "site:smartedu.cn 专升本", "优先找官方教学和资源库。")

    if platform_key == "mixed":
        add("auxiliary", "中国教育在线 搜索：专升本 经验", "site:eol.cn 专升本 经验", "只作为辅助参考，不替代官方政策。")
        add("auxiliary", "知乎 搜索：专升本 备考经验", "site:zhihu.com 专升本 备考经验", "只看经验总结，注意甄别。")

    if not entries:
        add("official", f"百度搜索：{province_prefix}{topic} 教育考试院".strip(), f"{province_prefix}{topic} 教育考试院".strip(), "默认先找官方政策。")
    return entries[:10]


def score_domestic_link(url: str, title: str, preview: str, project_input: dict) -> tuple[int, str, str, str]:
    source_type, source_score, source_reason = classify_domestic_source(url)
    if source_type == "foreign":
        return 0, "低质量", source_reason, "不适合当前阶段"

    combined = f"{url} {clean_text(title)} {clean_text(preview)}".lower()
    matched_keywords = [token for token in split_domestic_keywords(project_input["keywords"]) if token in combined]
    score = source_score + len(matched_keywords) * 8

    stage_key = project_input["stage_key"]
    stage_hints = {
        "beginner": ["入门", "基础", "新手", "导学", "intro", "getting-started"],
        "intermediate": ["进阶", "提高", "强化", "专题", "系统"],
        "sprint": ["冲刺", "真题", "模拟", "复习", "考前", "押题"],
    }
    if any(hint in combined for hint in stage_hints.get(stage_key, [])):
        score += 10
    if project_input.get("exam_mode") and "专升本" in combined:
        score += 8
    if any(token in combined for token in ["最新", "2024", "2025", "2026", "updated"]):
        score += 3
    if any(token in combined for token in ["广告", "营销", "培训班", "报名", "优惠", "私聊", "加群", "下载app", "登录"]):
        score -= 20
    if len(clean_text(preview)) < 180:
        score -= 15

    score = max(0, min(100, score))
    if score >= 75:
        status, stage_fit = "推荐", "适合当前阶段"
    elif score >= 45:
        status, stage_fit = "可参考", "需要人工确认"
    else:
        status, stage_fit = "低质量", "不适合当前阶段"

    reason_bits = [source_reason]
    if matched_keywords:
        reason_bits.append("关键词命中：" + "、".join(matched_keywords))
    reason_bits.append({"beginner": "更适合入门", "intermediate": "更适合进阶", "sprint": "更适合冲刺复习"}.get(stage_key, "需人工判断阶段"))
    if project_input.get("exam_mode"):
        reason_bits.append("专升本场景优先官方政策")
    return score, status, "；".join(reason_bits), stage_fit


def evaluate_domestic_candidate(raw_url: str, project_input: dict, lang: str) -> dict:
    normalized_url = sanitize_url_value(raw_url)
    normalized_url, _fragment = urldefrag(normalized_url)
    source_type, base_score, source_reason = classify_domestic_source(normalized_url)
    result = {
        "title": normalized_url,
        "url": normalized_url,
        "score": 0,
        "status": "低质量",
        "source_type": source_type,
        "source_label": domestic_source_label(source_type),
        "can_open": False,
        "stage_fit": "不适合当前阶段",
        "reason": source_reason,
        "preview": "",
        "matched_keywords": [],
    }

    if not is_valid_web_url(normalized_url):
        result["reason"] = "URL 不完整或格式不对"
        return result
    if source_type == "foreign":
        return result
    if any(normalized_url.lower().endswith(ext) for ext in NON_HTML_FILE_HINTS):
        result["reason"] = "不是 HTML 文档页"
        return result

    try:
        page_title, content_preview = extract_page_preview(normalized_url, lang)
    except ValueError as exc:
        result["score"] = max(0, base_score - 30)
        result["status"] = "无法打开"
        result["reason"] = str(exc)
        return result

    result["can_open"] = True
    page_title = page_title or normalized_url
    content_preview = content_preview[:MAX_PREVIEW_LENGTH]
    unusable, unusable_reason = is_bad_learning_page(page_title, content_preview, normalized_url)
    if unusable:
        result.update({"title": page_title, "preview": content_preview, "score": max(0, base_score // 2), "status": "低质量", "reason": unusable_reason})
        return result

    score, status, reason, stage_fit = score_domestic_link(normalized_url, page_title, content_preview, project_input)
    matched_keywords = [token for token in split_domestic_keywords(project_input["keywords"]) if token in f"{normalized_url} {page_title} {content_preview}".lower()]
    result.update({"title": page_title, "score": score, "status": status, "reason": reason, "stage_fit": stage_fit, "preview": content_preview, "matched_keywords": matched_keywords})
    return result


def build_domestic_learning_prompt(project_input: dict, search_entries: list[dict], validated_links: list[dict]) -> str:
    ranked_links = sorted([item for item in validated_links if item.get("score", 0) >= 45], key=lambda row: (-row["score"], row["url"]))[:5]
    if ranked_links:
        reference_text = "\n".join(
            f"{index}. {item.get('title')}\n   URL：{item.get('url')}\n   来源类型：{item.get('source_label')}\n   是否可打开：{'是' if item.get('can_open') else '否'}\n   推荐分数：{item.get('score', 0)}\n   适合当前阶段：{item.get('stage_fit')}\n   推荐理由：{item.get('reason')}"
            for index, item in enumerate(ranked_links, start=1)
        )
    else:
        reference_text = "当前还没有经过验证的资料链接，请先从上方搜索入口找到资料后粘贴回来验证。"

    search_text = "\n".join(f"- {item['label']}\n  说明：{item['reason']}" for item in search_entries)
    special_note = "专升本场景必须优先省份政策，先看省教育考试院 / 教育厅，再看院校官网和视频课程。" if project_input.get("exam_mode") else "优先官方政策，再看正规课程与教学视频。"

    return f"""你是一名中国国内学习资料搜索教练。请基于用户输入、搜索入口建议和已验证链接，生成一个可复制给任意 AI 的学习方案。

要求：
1. 官方政策优先查看清单
2. 推荐视频 / 课程资料
3. 每个资料为什么推荐
4. 先学什么
5. 后学什么
6. 每周学习计划
7. 每阶段重点
8. 课后练习
9. 复习任务
10. 当前阶段注意事项

额外规则：
- 省份：{project_input["province"] or "未填写"}
- 当前阶段：{project_input["stage_label"]}
- 学习平台：{project_input["platform_label"]}
- 专升本相关时，必须强调省份和官方政策优先
- 视频只作为学习辅助，不替代官方政策
- 不要调用任何 AI API，不要写代码，只输出学习方案
- 不要把完整网页全文塞进去，引用参考链接时只保留关键信息

用户输入：
- 学习主题：{project_input["topic"]}
- 关键词：{project_input["keywords"]}
- 学习目标：{project_input["goal"]}

推荐资料清单：
{reference_text}

搜索入口建议：
{search_text}

补充说明：
{special_note}
"""


def run_china_learning_coach(project_input: dict, candidate_links_raw: str, lang: str) -> dict:
    messages: list[str] = []
    if project_input.get("exam_mode") and not project_input.get("province"):
        messages.append("专升本场景建议填写省份，这样才能优先找到对应省的官方政策。")
    if project_input.get("exam_mode"):
        messages.append("专升本场景请优先查看省教育考试院 / 教育厅政策，视频和课程只作辅助。")

    search_entries = build_domestic_search_entries(project_input)
    candidate_urls = extract_candidate_urls(candidate_links_raw)
    validated_links = [evaluate_domestic_candidate(url, project_input, lang) for url in candidate_urls[:10]]
    validated_links = sorted(validated_links, key=lambda item: (-item.get("score", 0), item.get("url", "")))

    if not candidate_urls:
        messages.append("未提供候选链接，系统仍然会生成学习方案提示词。")
        messages.append("当前还没有经过验证的资料链接，请先从上方搜索入口找到资料后粘贴回来验证。")
    elif not any(item.get("score", 0) >= 45 for item in validated_links):
        messages.append("当前自动发现的资料质量较低，建议换一个起始网址或手动添加官方文档。")

    return {
        "messages": messages,
        "search_entries": search_entries,
        "candidate_results": validated_links,
        "prompt": build_domestic_learning_prompt(project_input, search_entries, validated_links),
        "candidate_count": len(candidate_urls),
        "usable_count": sum(1 for item in validated_links if item.get("score", 0) >= 45),
        "official_count": sum(1 for item in validated_links if item.get("source_type") == "official" and item.get("score", 0) >= 45),
    }


def render_search_entry_group(group_label: str, items: list[dict]) -> None:
    st.markdown(f"**{group_label}**")
    for item in items:
        label = escape(sanitize_url_value(item.get("label") or ""))
        url = escape(sanitize_url_value(item.get("url") or ""), quote=True)
        reason = escape(clean_text(item.get("reason") or ""))
        st.markdown(
            f"""
<div style="padding:0.72rem 0.9rem;border:1px solid rgba(49,51,63,0.18);border-radius:10px;margin:0.35rem 0 0.7rem 0;">
  <div><a href="{url}" target="_blank" rel="noreferrer noopener">{label}</a></div>
  <div style="font-size:0.9rem;opacity:0.8;margin-top:0.25rem;">{reason}</div>
</div>
""",
            unsafe_allow_html=True,
        )


def render_china_learning_coach(lang: str) -> None:
    labels = {
        "title": "中国国内学习资料搜索教练",
        "caption": "输入学习目标后，系统先给出国内搜索入口，再验证你粘贴的候选链接，最后生成可复制给任意 AI 的学习方案提示词。",
        "topic": "学习主题",
        "platform": "平台",
        "platform_options": ["B站", "官方政策", "中国大学MOOC", "学堂在线", "综合"],
        "keywords": "关键词",
        "province": "省份",
        "stage": "当前阶段",
        "stage_options": ["零基础", "已学一点", "冲刺"],
        "goal": "学习目标",
        "start": "开始搜索并生成学习方案",
        "auto_result": "自动处理结果",
        "candidate_result": "候选链接评分结果",
        "prompt": "可复制的学习方案提示词",
        "search_entries": "搜索入口建议",
        "paste_title": "粘贴你找到的候选链接进行验证",
        "paste_hint": "从上面的搜索入口打开后，把你认为有用的 B站视频、官方政策、课程页面链接粘贴到这里，一行一个。",
        "paste_placeholder": "https://example.com/a\nhttps://example.com/b",
        "score": "推荐分数",
        "reason": "推荐理由",
        "source_type": "来源类型",
        "can_open": "是否可打开",
        "stage_fit": "是否适合当前阶段",
        "matched": "匹配关键词",
        "prompt_hint": "把下面提示词复制到任意 AI 工具里即可，不会自动调用 AI，也不会写入数据库。",
    }

    st.subheader(labels["title"])
    st.caption(labels["caption"])
    with st.form("china_learning_coach_form"):
        left_col, right_col = st.columns(2)
        with left_col:
            topic = st.text_input(labels["topic"], key="china_learning_topic")
            platform_label = st.selectbox(labels["platform"], options=labels["platform_options"], key="china_learning_platform")
            keywords = st.text_input(labels["keywords"], key="china_learning_keywords")
        with right_col:
            province = st.text_input(labels["province"], key="china_learning_province")
            stage_label = st.selectbox(labels["stage"], options=labels["stage_options"], key="china_learning_stage")
            goal = st.text_area(labels["goal"], height=140, key="china_learning_goal")
        submitted = st.form_submit_button(labels["start"], type="primary")

    with st.expander(labels["paste_title"], expanded=False):
        st.caption(labels["paste_hint"])
        st.text_area(labels["paste_title"], placeholder=labels["paste_placeholder"], height=160, key="china_learning_candidate_links")

    if submitted:
        if not topic.strip() or not keywords.strip() or not goal.strip() or not stage_label.strip():
            st.warning("请至少填写学习主题、关键词、学习目标，并选择阶段。")
            return
        platform_keys = ["bilibili", "policy", "mooc", "xuetangx", "mixed"]
        stage_keys = ["beginner", "intermediate", "sprint"]
        project_input = {
            "topic": topic.strip(),
            "platform_label": platform_label,
            "platform_key": platform_keys[labels["platform_options"].index(platform_label)],
            "keywords": keywords.strip(),
            "province": province.strip(),
            "stage_label": stage_label,
            "stage_key": stage_keys[labels["stage_options"].index(stage_label)],
            "goal": goal.strip(),
            "exam_mode": "专升本" in f"{topic} {keywords}".lower(),
        }
        result = run_china_learning_coach(project_input, st.session_state.get("china_learning_candidate_links", ""), lang)
        result["project_input"] = project_input
        st.session_state["china_learning_coach_result"] = result
        st.session_state["china_learning_coach_prompt_output"] = result["prompt"]

    result = st.session_state.get("china_learning_coach_result")
    st.subheader(labels["auto_result"])
    if not result:
        st.info("点击“开始搜索并生成学习方案”后，这里会显示结果。")
        st.caption("官方政策优先，B站和课程平台只作为辅助。")
        return

    for message in result.get("messages", []):
        st.warning(message)
    c1, c2, c3 = st.columns(3)
    c1.metric("候选链接", result.get("candidate_count", 0))
    c2.metric("可用链接", result.get("usable_count", 0))
    c3.metric("官方链接", result.get("official_count", 0))

    st.markdown(f"**{labels['search_entries']}**")
    group_labels = {"official": "官方政策入口", "bilibili": "B站视频入口", "course": "课程平台入口", "auxiliary": "辅助资料入口"}
    for group in ["official", "bilibili", "course", "auxiliary"]:
        items = [item for item in result.get("search_entries", []) if item.get("group") == group]
        if items:
            render_search_entry_group(group_labels[group], items)

    st.subheader(labels["candidate_result"])
    candidate_results = result.get("candidate_results", [])
    if candidate_results:
        for item in candidate_results:
            st.markdown(f"**标题**：{item.get('title')}")
            st.write(f"{labels['source_type']}：{item.get('source_label')}")
            st.write(f"{labels['can_open']}：{candidate_open_text(item.get('can_open'))}")
            st.write(f"{labels['score']}：{item.get('score', 0)}")
            st.write(f"{labels['stage_fit']}：{item.get('stage_fit')}")
            if item.get("matched_keywords"):
                st.write(f"{labels['matched']}：{', '.join(item['matched_keywords'])}")
            st.write(f"{labels['reason']}：{item.get('reason')}")
            st.code(sanitize_url_value(item.get("url") or ""))
            preview = clean_text(item.get("preview") or "")
            if preview:
                st.text_area(f"正文预览 #{sanitize_url_value(item.get('url') or '')}", value=preview[:MAX_PREVIEW_LENGTH], height=180, disabled=True, key=f"china_candidate_preview_{item.get('url')}")
            st.divider()
    else:
        st.info("当前还没有经过验证的资料链接，请先从上方搜索入口找到资料后粘贴回来验证。")

    st.subheader(labels["prompt"])
    st.caption(labels["prompt_hint"])
    if "china_learning_coach_prompt_output" not in st.session_state:
        st.session_state["china_learning_coach_prompt_output"] = result.get("prompt", "")
    st.text_area(labels["prompt"], height=520, key="china_learning_coach_prompt_output")


TEXT["zh"].update({
    "status": "状态",
    "database": "数据库",
    "status_hint": "当前版本支持国内资料入口、候选链接验证和学习方案提示词生成。",
    "read_webpage": "读取网页",
    "url": "网址",
    "enter_url_first": "请先输入网址。",
    "read_success": "网页读取完成，请确认后再保存。",
    "preview_title": "网页预览",
    "webpage_title": "网页标题",
    "content_preview_short": "正文预览（前 3000 个字符）",
    "save_hint": "先输入网址并点击“读取网页”，确认预览后再保存。",
    "manual_save_section": "手动填写并保存",
    "manual_save_hint": "如果自动读取失败，可以手动填写标题、网址、关键词、正文预览后保存到知识库。",
    "manual_preview_input": "正文预览",
    "title": "标题",
    "keywords": "关键词",
    "note": "备注",
    "save_to_sqlite": "保存到 SQLite",
    "saved_to_sqlite": "已保存到 SQLite。",
    "invalid_url": "请输入完整网址，例如 https://example.com",
    "no_resource": "还没有资料。",
    "coach_knowledge": "知识库与详情",
    "skill_tree": "技能树",
    "learning_plan": "学习计划",
    "practice_tasks": "实践任务",
    "unnamed": "未命名",
})


def main() -> None:
    db.init_db()
    lang = get_language()
    st.set_page_config(page_title="中国国内学习资料搜索教练", page_icon="📘", layout="wide")

    if "preview_data" not in st.session_state:
        st.session_state.preview_data = None
    if "manual_resource_title" not in st.session_state:
        clear_manual_resource_form()
    if "link_discovery_source_title" not in st.session_state:
        st.session_state["link_discovery_source_title"] = None
    if "china_learning_coach_result" not in st.session_state:
        st.session_state["china_learning_coach_result"] = None
    if "china_learning_coach_prompt_output" not in st.session_state:
        st.session_state["china_learning_coach_prompt_output"] = ""
    if "china_learning_candidate_links" not in st.session_state:
        st.session_state["china_learning_candidate_links"] = ""

    st.title("中国国内学习资料搜索教练")
    st.caption("输入学习目标后，系统先给出国内搜索入口，再验证你粘贴的候选链接，最后生成可复制给任意 AI 的学习方案提示词。")

    with st.sidebar:
        st.subheader(str(t(lang, "status")))
        st.write(f"{t(lang, 'database')}：`{APP_DIR / 'data' / 'knowledge.db'}`")
        st.write(str(t(lang, "status_hint")))

    render_china_learning_coach(lang)

    with st.expander("高级功能", expanded=False):
        st.subheader(str(t(lang, "read_webpage")))
        url = st.text_input(str(t(lang, "url")), placeholder="https://example.com", key="url_input")
        reset_preview_if_url_changed(url)
        if st.button(str(t(lang, "read_webpage")), type="primary"):
            if not url.strip():
                st.warning(str(t(lang, "enter_url_first")))
            else:
                try:
                    title, content_preview = extract_page_preview(url.strip(), lang)
                except ValueError as exc:
                    st.session_state.preview_data = None
                    st.session_state["manual_resource_url"] = url.strip()
                    st.session_state["manual_resource_source"] = url.strip()
                    st.error(str(exc))
                else:
                    st.session_state.preview_data = {"title": title, "url": url.strip(), "content_preview": content_preview}
                    prefill_manual_resource_form(title, url.strip(), content_preview)
                    st.success(str(t(lang, "read_success")))

        preview = st.session_state.get("preview_data")
        if preview:
            st.subheader(str(t(lang, "preview_title")))
            st.text_input(str(t(lang, "webpage_title")), value=preview["title"], disabled=True)
            st.text_area(str(t(lang, "content_preview_short")), value=preview["content_preview"], height=260, disabled=True)
        else:
            st.info(str(t(lang, "save_hint")))

        if url.strip() and not st.session_state.get("manual_resource_url"):
            st.session_state["manual_resource_url"] = url.strip()
        render_manual_resource_save(lang)

        st.divider()
        st.subheader("旧的学习项目生成器")
        render_learning_coach(lang)
        st.divider()
        resources = db.fetch_resources()
        render_course_generator(resources, lang)
        render_link_discovery(lang)

        st.divider()
        st.subheader("知识库与详情")
        if resources:
            st.dataframe(resources, use_container_width=True, hide_index=True)
            render_resource_detail(resources, lang)
        else:
            st.info(str(t(lang, "no_resource")))

        st.divider()
        tabs = st.tabs([str(t(lang, "skill_tree")), str(t(lang, "learning_plan")), str(t(lang, "practice_tasks"))])
        with tabs[0]:
            st.subheader(str(t(lang, "skill_tree")))
            for line in build_skill_tree(resources, lang):
                st.write(line)
        with tabs[1]:
            st.subheader(str(t(lang, "learning_plan")))
            for item in build_learning_plan(resources, lang):
                if item.get("title"):
                    st.markdown(f"**{item['title']}**")
                if item.get("url"):
                    st.code(sanitize_url_value(item["url"]))
                st.write(item["advice"])
        with tabs[2]:
            st.subheader(str(t(lang, "practice_tasks")))
            for line in build_practice_tasks(resources, lang):
                st.write(f"- {line}")


def sanitize_url_value(value: str) -> str:
    if not value:
        return ""
    value = value.strip()
    match = re.search(r'https?://[^\s<>\'\"，。；、））》]+', value)
    cleaned = match.group(0) if match else (value.split()[0] if value.split() else "")
    parsed = urlparse(cleaned)
    if not parsed.scheme or not parsed.netloc:
        return cleaned

    filtered_query = [
        (key, val)
        for key, val in parse_qsl(parsed.query, keep_blank_values=True)
        if key.lower() not in {
            "spm_id_from",
            "from_source",
            "vd_source",
            "broadcast_type",
            "session_id",
            "share_source",
            "share_medium",
            "share_plat",
            "share_session_id",
            "share_tag",
            "timestamp",
            "bbid",
            "ts",
        }
    ]
    return urlunparse(parsed._replace(query=urlencode(filtered_query), fragment=""))


def is_bilibili_video_url(url: str) -> bool:
    clean_url = sanitize_url_value(url)
    parsed = urlparse(clean_url)
    return parsed.netloc.lower().endswith("bilibili.com") and bool(re.search(r"/video/BV[0-9A-Za-z]+", parsed.path, re.IGNORECASE))


def score_domestic_link(url: str, title: str, preview: str, project_input: dict) -> tuple[int, str, str, str]:
    source_type, source_score, source_reason = classify_domestic_source(url)
    if source_type == "foreign":
        return 0, "低质量", source_reason, "不适合当前阶段"

    clean_url = sanitize_url_value(url)
    combined = f"{clean_url} {clean_text(title)} {clean_text(preview)}".lower()
    matched_keywords = [token for token in split_domestic_keywords(project_input["keywords"]) if token in combined]
    score = source_score + len(matched_keywords) * 8

    stage_key = project_input["stage_key"]
    stage_hints = {
        "beginner": ["入门", "基础", "新手", "导学", "intro", "getting-started"],
        "intermediate": ["进阶", "提高", "强化", "专题", "系统"],
        "sprint": ["冲刺", "真题", "模拟", "复习", "考前", "押题"],
    }
    if any(hint in combined for hint in stage_hints.get(stage_key, [])):
        score += 10
    if project_input.get("exam_mode") and "专升本" in combined:
        score += 8
    if any(token in combined for token in ["最新", "2024", "2025", "2026", "updated"]):
        score += 3
    if any(token in combined for token in ["广告", "营销", "培训班", "报名", "优惠", "私聊", "加群", "下载app", "登录"]):
        score -= 20
    if preview and len(clean_text(preview)) < 180:
        score -= 15

    score = max(0, min(100, score))
    if score >= 75:
        status, stage_fit = "推荐", "适合当前阶段"
    elif score >= 45:
        status, stage_fit = "可参考", "需要人工确认"
    else:
        status, stage_fit = "低质量", "不适合当前阶段"

    reason_bits = [source_reason]
    if matched_keywords:
        reason_bits.append("关键词命中：" + "、".join(matched_keywords))
    reason_bits.append({"beginner": "更适合入门", "intermediate": "更适合进阶", "sprint": "更适合冲刺复习"}.get(stage_key, "需人工判断阶段"))
    if project_input.get("exam_mode"):
        reason_bits.append("专升本场景优先官方政策")
    return score, status, "；".join(reason_bits), stage_fit


def evaluate_domestic_candidate(raw_url: str, project_input: dict, lang: str) -> dict:
    normalized_url = sanitize_url_value(raw_url)
    normalized_url, _fragment = urldefrag(normalized_url)
    source_type, base_score, source_reason = classify_domestic_source(normalized_url)
    result = {
        "title": normalized_url,
        "url": normalized_url,
        "score": 0,
        "status": "低质量",
        "source_type": source_type,
        "source_label": domestic_source_label(source_type),
        "can_open": False,
        "stage_fit": "不适合当前阶段",
        "reason": source_reason,
        "preview": "",
        "matched_keywords": [],
    }

    if not is_valid_web_url(normalized_url):
        result["reason"] = "URL 不完整或格式不对"
        return result
    if source_type == "foreign":
        return result
    if any(normalized_url.lower().endswith(ext) for ext in NON_HTML_FILE_HINTS):
        result["reason"] = "不是 HTML 文档页"
        return result

    try:
        page_title, content_preview = extract_page_preview(normalized_url, lang)
    except ValueError:
        if is_bilibili_video_url(normalized_url):
            score, _status, _reason, _stage_fit = score_domestic_link(normalized_url, "", "", project_input)
            score = max(60, score)
            result.update(
                {
                    "score": score,
                    "status": "待人工确认",
                    "can_open": "待人工确认 / 可能可用",
                    "stage_fit": "待人工确认",
                    "reason": "这是 B站具体视频链接，可能是可用视频，但由于 B站可能限制自动读取，需要用户人工确认标题和内容。",
                }
            )
            result["matched_keywords"] = [token for token in split_domestic_keywords(project_input["keywords"]) if token in normalized_url.lower()]
            return result

        result["score"] = max(0, base_score - 30)
        result["status"] = "无法打开"
        result["reason"] = get_blocked_site_hint(lang)
        return result

    result["can_open"] = True
    page_title = page_title or normalized_url
    content_preview = content_preview[:MAX_PREVIEW_LENGTH]
    unusable, unusable_reason = is_bad_learning_page(page_title, content_preview, normalized_url)
    if unusable:
        if is_bilibili_video_url(normalized_url):
            score, _status, _reason, _stage_fit = score_domestic_link(normalized_url, page_title, content_preview, project_input)
            score = max(60, score)
            result.update(
                {
                    "title": page_title,
                    "preview": content_preview,
                    "score": score,
                    "status": "待人工确认",
                    "can_open": "待人工确认 / 可能可用",
                    "stage_fit": "待人工确认",
                    "reason": "这是 B站具体视频链接，可能是可用视频，但由于 B站可能限制自动读取，需要用户人工确认标题和内容。",
                }
            )
            result["matched_keywords"] = [token for token in split_domestic_keywords(project_input["keywords"]) if token in f"{normalized_url} {page_title}".lower()]
            return result

        result.update({"title": page_title, "preview": content_preview, "score": max(0, base_score // 2), "status": "低质量", "reason": unusable_reason})
        return result

    score, status, reason, stage_fit = score_domestic_link(normalized_url, page_title, content_preview, project_input)
    matched_keywords = [token for token in split_domestic_keywords(project_input["keywords"]) if token in f"{normalized_url} {page_title} {content_preview}".lower()]
    result.update({"title": page_title, "score": score, "status": status, "reason": reason, "stage_fit": stage_fit, "preview": content_preview, "matched_keywords": matched_keywords})
    return result


def candidate_open_text(value) -> str:
    if isinstance(value, str) and value.strip():
        return value
    return "是" if value else "否"


def build_domestic_learning_prompt(project_input: dict, search_entries: list[dict], validated_links: list[dict]) -> str:
    ranked_links = sorted([item for item in validated_links if item.get("score", 0) >= 45], key=lambda row: (-row["score"], row["url"]))[:5]
    if ranked_links:
        reference_text = "\n".join(
            f"{index}. {item.get('title')}\n   URL：{item.get('url')}\n   来源类型：{item.get('source_label')}\n   是否可打开：{candidate_open_text(item.get('can_open'))}\n   推荐分数：{item.get('score', 0)}\n   适合当前阶段：{item.get('stage_fit')}\n   推荐理由：{item.get('reason')}"
            for index, item in enumerate(ranked_links, start=1)
        )
    else:
        reference_text = "当前还没有经过验证的资料链接，请先从上方搜索入口找到资料后粘贴回来验证。"

    search_text = "\n".join(f"- {item['label']}\n  说明：{item['reason']}" for item in search_entries)
    special_note = "专升本场景必须优先省份政策，先看省教育考试院 / 教育厅，再看院校官网和视频课程。" if project_input.get("exam_mode") else "优先官方政策，再看正规课程与教学视频。"

    return f"""你是一名中国国内学习资料搜索教练。请基于用户输入、搜索入口建议和已验证链接，生成一个可复制给任意 AI 的学习方案。

要求：
1. 官方政策优先查看清单
2. 推荐视频 / 课程资料
3. 每个资料为什么推荐
4. 先学什么
5. 后学什么
6. 每周学习计划
7. 每阶段重点
8. 课后练习
9. 复习任务
10. 当前阶段注意事项

额外规则：
- 省份：{project_input["province"] or "未填写"}
- 当前阶段：{project_input["stage_label"]}
- 学习平台：{project_input["platform_label"]}
- 专升本相关时，必须强调省份和官方政策优先
- 视频只作为学习辅助，不替代官方政策
- 不要调用任何 AI API，不要写代码，只输出学习方案
- 不要把完整网页全文塞进去，引用参考链接时只保留关键信息

用户输入：
- 学习主题：{project_input["topic"]}
- 关键词：{project_input["keywords"]}
- 学习目标：{project_input["goal"]}

推荐资料清单：
{reference_text}

搜索入口建议：
{search_text}

补充说明：
{special_note}
"""


def evaluate_domestic_candidate(raw_url: str, project_input: dict, lang: str) -> dict:
    normalized_url = sanitize_url_value(raw_url)
    normalized_url, _fragment = urldefrag(normalized_url)
    source_type, base_score, source_reason = classify_domestic_source(normalized_url)
    result = {
        "title": normalized_url,
        "url": normalized_url,
        "score": 0,
        "status": "低质量",
        "source_type": source_type,
        "source_label": domestic_source_label(source_type),
        "can_open": False,
        "stage_fit": "不适合当前阶段",
        "reason": source_reason,
        "preview": "",
        "matched_keywords": [],
    }

    if not is_valid_web_url(normalized_url):
        result["reason"] = "URL 不完整或格式不对"
        return result
    if source_type == "foreign":
        return result
    if any(normalized_url.lower().endswith(ext) for ext in NON_HTML_FILE_HINTS):
        result["reason"] = "不是 HTML 文档页"
        return result

    def apply_bilibili_video_fallback(page_title: str = "", content_preview: str = "") -> dict:
        score, _status, _reason, _stage_fit = score_domestic_link(
            normalized_url,
            page_title,
            content_preview,
            project_input,
        )
        matched_keywords = [
            token
            for token in split_domestic_keywords(project_input["keywords"])
            if token in f"{normalized_url} {page_title} {content_preview}".lower()
        ]
        result.update(
            {
                "title": page_title or normalized_url,
                "preview": content_preview,
                "score": max(60, score),
                "status": "待人工确认",
                "source_type": "bilibili",
                "source_label": "B站视频",
                "can_open": "待人工确认 / 可能可用",
                "stage_fit": "需要结合标题或人工确认",
                "reason": "这是 B站具体视频链接，可能是可用教学视频，但 B站可能限制自动读取，需要人工确认标题和内容。",
                "matched_keywords": matched_keywords,
            }
        )
        return result

    try:
        page_title, content_preview = extract_page_preview(normalized_url, lang)
    except ValueError:
        if is_bilibili_video_url(normalized_url):
            return apply_bilibili_video_fallback()
        result["score"] = max(0, base_score - 30)
        result["status"] = "无法打开"
        result["reason"] = get_blocked_site_hint(lang)
        return result

    result["can_open"] = True
    page_title = page_title or normalized_url
    content_preview = content_preview[:MAX_PREVIEW_LENGTH]
    unusable, unusable_reason = is_bad_learning_page(page_title, content_preview, normalized_url)
    if unusable:
        if is_bilibili_video_url(normalized_url):
            return apply_bilibili_video_fallback(page_title, content_preview)
        result.update(
            {
                "title": page_title,
                "preview": content_preview,
                "score": max(0, base_score // 2),
                "status": "低质量",
                "reason": unusable_reason,
            }
        )
        return result

    score, status, reason, stage_fit = score_domestic_link(
        normalized_url,
        page_title,
        content_preview,
        project_input,
    )
    matched_keywords = [
        token
        for token in split_domestic_keywords(project_input["keywords"])
        if token in f"{normalized_url} {page_title} {content_preview}".lower()
    ]
    result.update(
        {
            "title": page_title,
            "score": score,
            "status": status,
            "reason": reason,
            "stage_fit": stage_fit,
            "preview": content_preview,
            "matched_keywords": matched_keywords,
        }
    )
    return result


def render_china_learning_coach(lang: str) -> None:
    labels = {
        "title": "中国国内学习资料搜索教练",
        "caption": "输入学习目标后，系统先给出国内搜索入口，再验证你粘贴的候选链接，最后生成可复制给任意 AI 的学习方案提示词。",
        "topic": "学习主题",
        "platform": "平台",
        "platform_options": ["B站", "官方政策", "中国大学MOOC", "学堂在线", "综合"],
        "keywords": "关键词",
        "province": "省份",
        "stage": "当前阶段",
        "stage_options": ["零基础", "已学一点", "冲刺"],
        "goal": "学习目标",
        "start": "开始搜索并生成学习方案",
        "auto_result": "自动处理结果",
        "candidate_result": "候选链接评分结果",
        "prompt": "可复制的学习方案提示词",
        "search_entries": "搜索入口建议",
        "paste_title": "粘贴你找到的候选链接进行验证",
        "paste_hint": "从上面的搜索入口打开后，把你认为有用的 B站视频、官方政策、课程页面链接粘贴到这里，一行一个。",
        "paste_placeholder": "https://www.bilibili.com/video/BV1husGzwEtZ/\nhttps://example.com/page",
        "score": "推荐分数",
        "reason": "推荐理由",
        "source_type": "来源类型",
        "can_open": "是否可打开",
        "stage_fit": "是否适合当前阶段",
        "matched": "匹配关键词",
        "prompt_hint": "把下面提示词复制到任意 AI 工具里即可，不会自动调用 AI，也不会写入数据库。",
    }

    st.subheader(labels["title"])
    st.caption(labels["caption"])
    with st.form("china_learning_coach_form"):
        left_col, right_col = st.columns(2)
        with left_col:
            topic = st.text_input(labels["topic"], key="china_learning_topic")
            platform_label = st.selectbox(labels["platform"], options=labels["platform_options"], key="china_learning_platform")
            keywords = st.text_input(labels["keywords"], key="china_learning_keywords")
        with right_col:
            province = st.text_input(labels["province"], key="china_learning_province")
            stage_label = st.selectbox(labels["stage"], options=labels["stage_options"], key="china_learning_stage")
            goal = st.text_area(labels["goal"], height=140, key="china_learning_goal")

        with st.expander(labels["paste_title"], expanded=False):
            st.caption(labels["paste_hint"])
            candidate_links_raw = st.text_area(
                "候选链接，一行一个",
                placeholder=labels["paste_placeholder"],
                height=160,
                key="china_learning_candidate_links",
            )

        submitted = st.form_submit_button(labels["start"], type="primary")

    if submitted:
        if not topic.strip() or not keywords.strip() or not goal.strip() or not stage_label.strip():
            st.warning("请至少填写学习主题、关键词、学习目标，并选择阶段。")
            return
        platform_keys = ["bilibili", "policy", "mooc", "xuetangx", "mixed"]
        stage_keys = ["beginner", "intermediate", "sprint"]
        project_input = {
            "topic": topic.strip(),
            "platform_label": platform_label,
            "platform_key": platform_keys[labels["platform_options"].index(platform_label)],
            "keywords": keywords.strip(),
            "province": province.strip(),
            "stage_label": stage_label,
            "stage_key": stage_keys[labels["stage_options"].index(stage_label)],
            "goal": goal.strip(),
            "exam_mode": "专升本" in f"{topic} {keywords}".lower(),
        }
        result = run_china_learning_coach(project_input, candidate_links_raw, lang)
        result["project_input"] = project_input
        st.session_state["china_learning_coach_result"] = result
        st.session_state["china_learning_coach_prompt_output"] = result["prompt"]

    result = st.session_state.get("china_learning_coach_result")
    st.subheader(labels["auto_result"])
    if not result:
        st.info("点击“开始搜索并生成学习方案”后，这里会显示结果。")
        st.caption("官方政策优先，B站和课程平台只作为辅助。")
        return

    for message in result.get("messages", []):
        st.warning(message)
    c1, c2, c3 = st.columns(3)
    c1.metric("候选链接", result.get("candidate_count", 0))
    c2.metric("可用链接", result.get("usable_count", 0))
    c3.metric("官方链接", result.get("official_count", 0))

    st.markdown(f"**{labels['search_entries']}**")
    group_labels = {
        "official": "官方政策入口",
        "bilibili": "B站视频入口",
        "course": "课程平台入口",
        "auxiliary": "辅助资料入口",
    }
    for group in ["official", "bilibili", "course", "auxiliary"]:
        items = [item for item in result.get("search_entries", []) if item.get("group") == group]
        if items:
            render_search_entry_group(group_labels[group], items)

    st.subheader(labels["candidate_result"])
    candidate_results = result.get("candidate_results", [])
    if candidate_results:
        for item in candidate_results:
            st.markdown(f"**标题**：{item.get('title')}")
            st.write(f"{labels['source_type']}：{item.get('source_label')}")
            st.write(f"{labels['can_open']}：{candidate_open_text(item.get('can_open'))}")
            st.write(f"{labels['score']}：{item.get('score', 0)}")
            st.write(f"{labels['stage_fit']}：{item.get('stage_fit')}")
            if item.get("matched_keywords"):
                st.write(f"{labels['matched']}：{', '.join(item['matched_keywords'])}")
            st.write(f"{labels['reason']}：{item.get('reason')}")
            st.code(sanitize_url_value(item.get("url") or ""))
            preview = clean_text(item.get("preview") or "")
            if preview:
                st.text_area(
                    f"正文预览 #{sanitize_url_value(item.get('url') or '')}",
                    value=preview[:MAX_PREVIEW_LENGTH],
                    height=180,
                    disabled=True,
                    key=f"china_candidate_preview_final_{sanitize_url_value(item.get('url') or '')}",
                )
            st.divider()
    else:
        st.info("当前还没有经过验证的资料链接，请先从上方搜索入口找到资料后粘贴回来验证。")

    st.subheader(labels["prompt"])
    st.caption(labels["prompt_hint"])
    st.text_area(labels["prompt"], value=st.session_state.get("china_learning_coach_prompt_output", ""), height=420, key="china_learning_prompt_display")


def is_unreadable_text(text: str) -> bool:
    cleaned = text or ""
    if len(cleaned.strip()) < 20:
        return False
    bad_chars = sum(1 for char in cleaned if char in {"�", "□", "?", "\ufffd"})
    bad_ratio = bad_chars / max(len(cleaned), 1)
    return bad_ratio > 0.08 or "????" in cleaned or "���" in cleaned


def parse_candidate_info_lines(raw: str) -> dict[str, dict]:
    candidate_info: dict[str, dict] = {}
    for line in (raw or "").splitlines():
        line = line.strip()
        if not line:
            continue
        parts = [part.strip() for part in line.split("|")]
        url = sanitize_url_value(parts[0] if parts else "")
        url, _fragment = urldefrag(url)
        if not is_valid_web_url(url):
            continue
        candidate_info[url] = {
            "url": url,
            "manual_title": parts[1] if len(parts) > 1 else "",
            "manual_source": parts[2] if len(parts) > 2 else "",
            "manual_description": parts[3] if len(parts) > 3 else "",
        }
    return candidate_info


def build_manual_preview(info: dict) -> str:
    lines = []
    if info.get("manual_title"):
        lines.append(f"人工补充标题：{info['manual_title']}")
    if info.get("manual_source"):
        lines.append(f"UP主/来源：{info['manual_source']}")
    if info.get("manual_description"):
        lines.append(f"简介/描述：{info['manual_description']}")
    return "\n".join(lines)


def build_domestic_search_entries(project_input: dict) -> list[dict]:
    topic = clean_text(project_input.get("topic") or "")
    province = clean_text(project_input.get("province") or "")
    stage_label = clean_text(project_input.get("stage_label") or "")
    platform_key = project_input.get("platform_key") or "mixed"
    exam_mode = bool(project_input.get("exam_mode"))
    province_prefix = f"{province} " if province else ""
    entries: list[dict] = []

    def add(group: str, label: str, query: str, reason: str, url: str | None = None) -> None:
        entries.append({
            "group": group,
            "label": label,
            "query": query,
            "url": url or build_baidu_search_url(query),
            "reason": reason,
        })

    if exam_mode or platform_key in {"policy", "mixed"}:
        policy_queries = [
            (f"{province_prefix}专升本 教育考试院".strip(), "先看省教育考试院，确认报名、考试科目和时间安排。"),
            (f"{province_prefix}专升本 教育厅".strip(), "再看省教育厅政策和官方通知。"),
            (f"{province_prefix}专升本 招生政策".strip(), "查招生简章、招生计划和院校通知。"),
            (f"{province_prefix}专升本 报名时间".strip(), "确认报名窗口、流程和重要截止时间。"),
        ]
        for query, reason in policy_queries:
            add("official", f"百度搜索：{query}", query, reason)

    if platform_key in {"bilibili", "mixed"}:
        video_queries = []
        if exam_mode:
            video_queries = [
                f"{province_prefix}专升本 {stage_label}".strip(),
                f"{province_prefix}专升本 英语 {stage_label}".strip(),
                f"{province_prefix}专升本 高数 基础".strip(),
                f"{province_prefix}专升本 备考计划".strip(),
                f"{province_prefix}专升本 经验".strip(),
                "专升本 英语 词汇 语法",
                "专升本 高数 基础 真题",
            ]
        else:
            video_queries = [
                f"{province_prefix}{topic} {stage_label}".strip(),
                f"{topic} 入门 教程",
                f"{topic} 系统课",
                f"{topic} 备考计划",
            ]
        for query in video_queries:
            add("bilibili", f"B站搜索：{query}", query, "找具体教学视频，打开后把视频链接和标题粘贴回来评分。", url=f"https://search.bilibili.com/all?keyword={quote_plus(query)}")

    if platform_key in {"mooc", "xuetangx", "mixed"}:
        add("course", "中国大学MOOC 搜索：英语 / 高数", "site:icourse163.org 专升本 英语 高数", "找正规课程页面，适合系统学习。")
        add("course", "学堂在线 搜索：高等数学", "site:xuetangx.com 高等数学 基础", "适合按章节补基础。")
        add("course", "国家智慧教育平台 搜索：专升本", "site:smartedu.cn 专升本", "优先找官方教学和资源库。")

    if platform_key == "mixed":
        add("auxiliary", "中国教育在线 搜索：专升本 经验", "site:eol.cn 专升本 经验", "只作为辅助参考，不替代官方政策。")
        add("auxiliary", "知乎 搜索：专升本 备考经验", "site:zhihu.com 专升本 备考经验", "只看经验总结，注意甄别。")

    if not entries:
        add("official", f"百度搜索：{province_prefix}{topic} 教育考试院".strip(), f"{province_prefix}{topic} 教育考试院".strip(), "默认先找官方政策。")
    return entries[:14]


def score_domestic_link(url: str, title: str, preview: str, project_input: dict) -> tuple[int, str, str, str]:
    source_type, source_score, source_reason = classify_domestic_source(url)
    if source_type == "foreign":
        return 0, "低质量", source_reason, "不适合当前阶段"

    is_bv_video = is_bilibili_video_url(url)
    if source_type == "bilibili":
        source_score = 60 if is_bv_video else 30
        source_reason = "B站具体视频链接" if is_bv_video else "B站搜索页或非具体视频页"

    combined = f"{sanitize_url_value(url)} {clean_text(title)} {clean_text(preview)}".lower()
    keywords = split_domestic_keywords(project_input["keywords"])
    matched_keywords = [token for token in keywords if token in combined]
    score = source_score + len(matched_keywords) * 8
    reason_bits = [source_reason]

    if matched_keywords:
        reason_bits.append("关键词命中：" + "、".join(matched_keywords))

    province = clean_text(project_input.get("province") or "")
    if province and province in combined:
        score += 10
        reason_bits.append(f"标题或说明包含省份：{province}")

    stage_key = project_input.get("stage_key")
    stage_hints = {
        "beginner": ["零基础", "基础", "入门", "新手", "导学"],
        "intermediate": ["进阶", "提高", "强化", "专题", "系统"],
        "sprint": ["冲刺", "真题", "模拟", "复习", "考前", "押题"],
    }
    stage_matches = [hint for hint in stage_hints.get(stage_key, []) if hint in combined]
    if stage_matches:
        score += 12
        reason_bits.append("阶段匹配：" + "、".join(stage_matches[:3]))

    useful_terms = ["课程", "系统课", "真题", "基础", "复习", "计划", "经验", "词汇", "语法", "例题", "备考"]
    useful_matches = [term for term in useful_terms if term in combined]
    if useful_matches:
        score += min(14, len(useful_matches) * 3)
        reason_bits.append("资料特征：" + "、".join(useful_matches[:5]))

    if project_input.get("exam_mode") and "专升本" in combined:
        score += 8
        reason_bits.append("符合专升本场景")

    if source_type == "official" and project_input.get("exam_mode"):
        score += 8
        reason_bits.append("专升本场景官方政策优先")

    low_quality_terms = ["广告", "营销", "培训班", "报名优惠", "私聊", "加群", "引流", "下载app", "登录"]
    if any(term in combined for term in low_quality_terms):
        score -= 25
        reason_bits.append("疑似广告、卖课或引流")

    if source_type == "bilibili" and not is_bv_video:
        score = min(score, 42)
        reason_bits.append("不是具体 BV 视频链接，建议打开搜索结果后粘贴具体视频")

    if preview and len(clean_text(preview)) < 60 and not is_bv_video:
        score -= 10

    score = max(0, min(100, score))
    if score >= 75:
        status, stage_fit = "推荐", "适合当前阶段"
    elif score >= 45:
        status, stage_fit = "可参考", "需要人工确认"
    else:
        status, stage_fit = "低质量", "不适合当前阶段"

    if is_bv_video and score >= 60:
        status = "待人工确认"
        stage_fit = "需要结合标题或人工确认" if not stage_matches else "适合当前阶段"

    return score, status, "；".join(reason_bits), stage_fit


def evaluate_domestic_candidate(raw_url: str, project_input: dict, lang: str, candidate_info: dict | None = None) -> dict:
    normalized_url = sanitize_url_value(raw_url)
    normalized_url, _fragment = urldefrag(normalized_url)
    candidate_info = candidate_info or {}
    source_type, base_score, source_reason = classify_domestic_source(normalized_url)
    manual_preview = build_manual_preview(candidate_info)
    manual_title = clean_text(candidate_info.get("manual_title") or "")
    result = {
        "title": manual_title or normalized_url,
        "url": normalized_url,
        "score": 0,
        "status": "低质量",
        "source_type": source_type,
        "source_label": domestic_source_label(source_type),
        "can_open": False,
        "stage_fit": "不适合当前阶段",
        "reason": source_reason,
        "preview": manual_preview,
        "matched_keywords": [],
    }

    if not is_valid_web_url(normalized_url):
        result["reason"] = "URL 不完整或格式不对"
        return result
    if source_type == "foreign":
        return result
    if any(normalized_url.lower().endswith(ext) for ext in NON_HTML_FILE_HINTS):
        result["reason"] = "不是 HTML 文档页"
        return result

    def finish_with_scoring(page_title: str = "", content_preview: str = "", can_open=True) -> dict:
        title = manual_title or clean_text(page_title) or normalized_url
        preview = manual_preview or clean_text(content_preview)
        if is_bilibili_video_url(normalized_url) and (not preview or is_unreadable_text(preview)):
            preview = manual_preview or "自动读取失败或内容不可读，需要人工补充信息。"
            can_open_value = "可能可用，需人工确认"
        else:
            can_open_value = can_open

        score, status, reason, stage_fit = score_domestic_link(normalized_url, title, preview, project_input)
        matched_keywords = [
            token
            for token in split_domestic_keywords(project_input["keywords"])
            if token in f"{normalized_url} {title} {preview}".lower()
        ]
        if is_bilibili_video_url(normalized_url):
            reason = reason + "；这是 B站具体视频链接，B站可能限制自动读取，需要人工确认标题和内容。"
            result_source_label = "B站视频"
            source = "bilibili"
            can_open_value = "可能可用，需人工确认"
        else:
            result_source_label = domestic_source_label(source_type)
            source = source_type

        result.update({
            "title": title,
            "preview": preview,
            "score": max(60, score) if is_bilibili_video_url(normalized_url) else score,
            "status": status,
            "source_type": source,
            "source_label": result_source_label,
            "can_open": can_open_value,
            "stage_fit": stage_fit,
            "reason": reason,
            "matched_keywords": matched_keywords,
        })
        return result

    if is_bilibili_video_url(normalized_url) and manual_preview:
        return finish_with_scoring("", manual_preview, "可能可用，需人工确认")

    try:
        page_title, content_preview = extract_page_preview(normalized_url, lang)
    except ValueError:
        if is_bilibili_video_url(normalized_url):
            return finish_with_scoring("", manual_preview or "自动读取失败或内容不可读，需要人工补充信息。", "可能可用，需人工确认")
        result["score"] = max(0, base_score - 30)
        result["status"] = "无法打开"
        result["reason"] = get_blocked_site_hint(lang)
        return result

    if is_unreadable_text(content_preview):
        content_preview = "自动读取失败或内容不可读，需要人工补充信息。"
    unusable, unusable_reason = is_bad_learning_page(page_title, content_preview, normalized_url)
    if unusable and not is_bilibili_video_url(normalized_url):
        result.update({
            "title": page_title or normalized_url,
            "preview": manual_preview,
            "score": max(0, base_score // 2),
            "status": "低质量",
            "reason": unusable_reason,
        })
        return result
    return finish_with_scoring(page_title, content_preview, True)


def build_domestic_learning_prompt(project_input: dict, search_entries: list[dict], validated_links: list[dict]) -> str:
    ranked_links = sorted(
        [item for item in validated_links if item.get("score", 0) >= 45],
        key=lambda row: (-row["score"], row["url"]),
    )[:6]
    if ranked_links:
        reference_text = "\n".join(
            f"{index}. {item.get('title')}\n"
            f"   URL：{item.get('url')}\n"
            f"   来源类型：{item.get('source_label')}\n"
            f"   是否可打开：{candidate_open_text(item.get('can_open'))}\n"
            f"   推荐分数：{item.get('score', 0)}\n"
            f"   适合当前阶段：{item.get('stage_fit')}\n"
            f"   推荐理由：{item.get('reason')}\n"
            f"   可用信息：{clean_text(item.get('preview') or '')[:500]}"
            for index, item in enumerate(ranked_links, start=1)
        )
    else:
        reference_text = "当前还没有经过验证的资料链接，请先从上方搜索入口找到资料后粘贴回来验证。"

    search_text = "\n".join(f"- {item['label']}\n  说明：{item['reason']}" for item in search_entries)
    special_note = "专升本场景必须先核对省教育考试院 / 教育厅政策，视频和课程只能作为学习辅助。" if project_input.get("exam_mode") else "优先官方政策，再看正规课程与教学视频。"

    return f"""你是一名中国国内学习资料搜索教练。请基于用户输入、搜索入口建议和已验证候选链接，生成一个学习方案。

要求 AI 输出：
1. 官方政策优先查看清单
2. 推荐视频 / 课程资料
3. 每个资料为什么推荐
4. 哪些视频先看
5. 哪些视频后看
6. 哪些资料只适合辅助
7. 每周怎么安排
8. 每阶段重点
9. 课后练习
10. 复习任务
11. 注意先核对官方政策

用户输入：
- 学习主题：{project_input["topic"]}
- 平台：{project_input["platform_label"]}
- 关键词：{project_input["keywords"]}
- 省份：{project_input["province"] or "未填写"}
- 当前阶段：{project_input["stage_label"]}
- 学习目标：{project_input["goal"]}

已验证 / 已评分资料：
{reference_text}

搜索入口建议：
{search_text}

补充规则：
{special_note}
- 不要调用任何 AI API。
- 不要把完整网页全文塞进方案。
- B站视频如果只能人工确认，请明确写出需要用户核对标题、UP主和简介。
"""


def run_china_learning_coach(project_input: dict, candidate_links_raw: str, candidate_info_raw: str = "", lang: str = "zh") -> dict:
    messages: list[str] = []
    if project_input.get("exam_mode") and not project_input.get("province"):
        messages.append("专升本场景建议填写省份，这样才能优先找到对应省的官方政策。")
    if project_input.get("exam_mode"):
        messages.append("专升本场景请优先查看省教育考试院 / 教育厅政策，视频和课程只作辅助。")

    search_entries = build_domestic_search_entries(project_input)
    candidate_info_map = parse_candidate_info_lines(candidate_info_raw)
    candidate_urls = extract_candidate_urls(candidate_links_raw)
    for url in candidate_info_map:
        if url not in candidate_urls:
            candidate_urls.append(url)

    validated_links = [
        evaluate_domestic_candidate(url, project_input, lang, candidate_info_map.get(url, {}))
        for url in candidate_urls[:10]
    ]
    validated_links = sorted(validated_links, key=lambda item: (-item.get("score", 0), item.get("url", "")))

    if not candidate_urls:
        messages.append("未提供候选链接，系统仍然会生成学习方案提示词。")
        messages.append("当前还没有经过验证的资料链接，请先从上方搜索入口找到资料后粘贴回来验证。")
    elif not any(item.get("score", 0) >= 45 for item in validated_links):
        messages.append("当前候选资料质量较低，建议换一个搜索词，或补充更具体的视频标题、UP主和简介。")

    return {
        "messages": messages,
        "search_entries": search_entries,
        "candidate_results": validated_links,
        "prompt": build_domestic_learning_prompt(project_input, search_entries, validated_links),
        "candidate_count": len(candidate_urls),
        "usable_count": sum(1 for item in validated_links if item.get("score", 0) >= 45),
        "official_count": sum(1 for item in validated_links if item.get("source_type") == "official" and item.get("score", 0) >= 45),
    }


def render_china_learning_coach(lang: str) -> None:
    labels = {
        "title": "中国国内学习资料搜索教练",
        "caption": "输入学习目标后，系统先给出国内搜索入口，再验证你粘贴的候选链接，最后生成可复制给任意 AI 的学习方案提示词。",
        "topic": "学习主题",
        "platform": "平台",
        "platform_options": ["B站", "官方政策", "中国大学MOOC", "学堂在线", "综合"],
        "keywords": "关键词",
        "province": "省份",
        "stage": "当前阶段",
        "stage_options": ["零基础", "已学一点", "冲刺"],
        "goal": "学习目标",
        "start": "开始搜索并生成学习方案",
        "auto_result": "自动处理结果",
        "candidate_result": "候选链接评分结果",
        "prompt": "可复制的学习方案提示词",
        "search_entries": "搜索入口建议",
        "paste_title": "粘贴你找到的候选链接进行验证",
        "paste_hint": "候选链接一行一个；候选资料说明可按“链接 | 标题 | UP主/来源 | 简介/你看到的描述”填写。",
        "paste_placeholder": "https://www.bilibili.com/video/BV1husGzwEtZ/",
        "info_placeholder": "https://www.bilibili.com/video/BVxxxx | 山东专升本英语零基础课程 | B站UP主 | 适合零基础，讲词汇和语法",
        "score": "推荐分数",
        "reason": "推荐理由",
        "source_type": "来源类型",
        "can_open": "是否可打开",
        "stage_fit": "是否适合当前阶段",
        "matched": "匹配关键词",
        "prompt_hint": "把下面提示词复制到任意 AI 工具里即可，不会自动调用 AI，也不会写入数据库。",
    }

    st.subheader(labels["title"])
    st.caption(labels["caption"])
    with st.form("china_learning_coach_form"):
        left_col, right_col = st.columns(2)
        with left_col:
            topic = st.text_input(labels["topic"], key="china_learning_topic")
            platform_label = st.selectbox(labels["platform"], options=labels["platform_options"], key="china_learning_platform")
            keywords = st.text_input(labels["keywords"], key="china_learning_keywords")
        with right_col:
            province = st.text_input(labels["province"], key="china_learning_province")
            stage_label = st.selectbox(labels["stage"], options=labels["stage_options"], key="china_learning_stage")
            goal = st.text_area(labels["goal"], height=140, key="china_learning_goal")

        with st.expander(labels["paste_title"], expanded=False):
            st.caption(labels["paste_hint"])
            candidate_links_raw = st.text_area(
                "候选链接，一行一个",
                placeholder=labels["paste_placeholder"],
                height=100,
                key="china_learning_candidate_links",
            )
            candidate_info_raw = st.text_area(
                "候选资料说明",
                placeholder=labels["info_placeholder"],
                height=140,
                key="china_learning_candidate_info",
            )

        submitted = st.form_submit_button(labels["start"], type="primary")

    if submitted:
        if not topic.strip() or not keywords.strip() or not goal.strip() or not stage_label.strip():
            st.warning("请至少填写学习主题、关键词、学习目标，并选择阶段。")
            return
        platform_keys = ["bilibili", "policy", "mooc", "xuetangx", "mixed"]
        stage_keys = ["beginner", "intermediate", "sprint"]
        project_input = {
            "topic": topic.strip(),
            "platform_label": platform_label,
            "platform_key": platform_keys[labels["platform_options"].index(platform_label)],
            "keywords": keywords.strip(),
            "province": province.strip(),
            "stage_label": stage_label,
            "stage_key": stage_keys[labels["stage_options"].index(stage_label)],
            "goal": goal.strip(),
            "exam_mode": "专升本" in f"{topic} {keywords}".lower(),
        }
        result = run_china_learning_coach(project_input, candidate_links_raw, candidate_info_raw, lang)
        result["project_input"] = project_input
        st.session_state["china_learning_coach_result"] = result
        st.session_state["china_learning_coach_prompt_output"] = result["prompt"]

    result = st.session_state.get("china_learning_coach_result")
    st.subheader(labels["auto_result"])
    if not result:
        st.info("点击“开始搜索并生成学习方案”后，这里会显示结果。")
        st.caption("官方政策优先，B站和课程平台只作为辅助。")
        return

    for message in result.get("messages", []):
        st.warning(message)
    c1, c2, c3 = st.columns(3)
    c1.metric("候选链接", result.get("candidate_count", 0))
    c2.metric("可用链接", result.get("usable_count", 0))
    c3.metric("官方链接", result.get("official_count", 0))

    st.markdown(f"**{labels['search_entries']}**")
    group_labels = {
        "official": "官方政策入口",
        "bilibili": "B站视频入口",
        "course": "课程平台入口",
        "auxiliary": "辅助资料入口",
    }
    for group in ["official", "bilibili", "course", "auxiliary"]:
        items = [item for item in result.get("search_entries", []) if item.get("group") == group]
        if items:
            render_search_entry_group(group_labels[group], items)

    st.subheader(labels["candidate_result"])
    candidate_results = result.get("candidate_results", [])
    if candidate_results:
        for item in candidate_results:
            st.markdown(f"**标题**：{item.get('title')}")
            st.write(f"{labels['source_type']}：{item.get('source_label')}")
            st.write(f"{labels['can_open']}：{candidate_open_text(item.get('can_open'))}")
            st.write(f"{labels['score']}：{item.get('score', 0)}")
            st.write(f"{labels['stage_fit']}：{item.get('stage_fit')}")
            if item.get("matched_keywords"):
                st.write(f"{labels['matched']}：{', '.join(item['matched_keywords'])}")
            st.write(f"{labels['reason']}：{item.get('reason')}")
            st.code(sanitize_url_value(item.get("url") or ""))
            preview = clean_text(item.get("preview") or "")
            if preview:
                st.text_area(
                    f"资料说明 #{sanitize_url_value(item.get('url') or '')}",
                    value=preview[:MAX_PREVIEW_LENGTH],
                    height=150,
                    disabled=True,
                    key=f"china_candidate_preview_quality_{sanitize_url_value(item.get('url') or '')}",
                )
            elif item.get("source_type") == "bilibili":
                st.info("B站可能限制自动读取，请手动补充视频标题、UP主、简介或搜索结果信息。")
            st.divider()
    else:
        st.info("当前还没有经过验证的资料链接，请先从上方搜索入口找到资料后粘贴回来验证。")

    st.subheader(labels["prompt"])
    st.caption(labels["prompt_hint"])
    st.text_area(labels["prompt"], value=st.session_state.get("china_learning_coach_prompt_output", ""), height=420, key="china_learning_prompt_display")


def score_domestic_link(url: str, title: str, preview: str, project_input: dict) -> tuple[int, str, str, str]:
    source_type, source_score, source_reason = classify_domestic_source(url)
    if source_type == "foreign":
        return 0, "低质量", source_reason, "不适合当前阶段"

    combined = f"{sanitize_url_value(url)} {clean_text(title)} {clean_text(preview)}".lower()
    keywords = split_domestic_keywords(project_input["keywords"])
    matched_keywords = [token for token in keywords if token in combined]
    score = source_score + len(matched_keywords) * 8
    reason_bits = [source_reason]

    if matched_keywords:
        reason_bits.append("关键词命中：" + "、".join(matched_keywords))

    province = clean_text(project_input.get("province") or "")
    if province and province in combined:
        score += 10
        reason_bits.append(f"包含省份：{province}")

    stage_key = project_input.get("stage_key")
    stage_hints = {
        "beginner": ["零基础", "基础", "入门", "新手", "导学"],
        "intermediate": ["进阶", "提高", "强化", "专题", "系统"],
        "sprint": ["冲刺", "真题", "模拟", "复习", "考前", "押题"],
    }
    stage_matches = [hint for hint in stage_hints.get(stage_key, []) if hint in combined]
    if stage_matches:
        score += 10
        reason_bits.append("阶段匹配：" + "、".join(stage_matches[:3]))

    goal = clean_text(project_input.get("goal") or "")
    goal_tokens = [token for token in split_domestic_keywords(goal) if len(token) >= 2]
    goal_matches = [token for token in goal_tokens if token in combined]
    if goal_matches:
        score += min(10, len(goal_matches) * 4)
        reason_bits.append("学习目标相关：" + "、".join(goal_matches[:3]))

    useful_terms = ["课程", "系统课", "真题", "基础", "复习", "计划", "经验", "词汇", "语法", "例题", "备考"]
    useful_matches = [term for term in useful_terms if term in combined]
    if useful_matches:
        score += min(12, len(useful_matches) * 2)
        reason_bits.append("资料特征：" + "、".join(useful_matches[:5]))

    if project_input.get("exam_mode") and "专升本" in combined:
        score += 8
        reason_bits.append("符合专升本场景")

    if source_type == "official" and project_input.get("exam_mode"):
        score += 8
        reason_bits.append("官方政策优先")

    low_quality_terms = ["广告", "营销", "培训班", "报名优惠", "私聊", "加群", "引流", "下载app", "登录"]
    if any(term in combined for term in low_quality_terms):
        score -= 25
        reason_bits.append("疑似广告或引流")

    score = max(0, min(100, score))
    if score >= 75:
        status, stage_fit = "推荐", "适合当前阶段"
    elif score >= 45:
        status, stage_fit = "可参考", "需要人工确认"
    else:
        status, stage_fit = "低质量", "不适合当前阶段"
    return score, status, "；".join(reason_bits), stage_fit


def evaluate_domestic_candidate(raw_url: str, project_input: dict, lang: str, candidate_info: dict | None = None) -> dict:
    normalized_url = sanitize_url_value(raw_url)
    normalized_url, _fragment = urldefrag(normalized_url)
    candidate_info = candidate_info or {}

    source_type, base_score, source_reason = classify_domestic_source(normalized_url)
    manual_title = clean_text(candidate_info.get("manual_title") or "")
    manual_source = clean_text(candidate_info.get("manual_source") or "")
    manual_description = clean_text(candidate_info.get("manual_description") or "")
    manual_preview = build_manual_preview(candidate_info)
    is_bv_video = is_bilibili_video_url(normalized_url)

    result = {
        "title": manual_title or normalized_url,
        "url": normalized_url,
        "score": 0,
        "status": "低质量",
        "source_type": source_type,
        "source_label": domestic_source_label(source_type),
        "can_open": False,
        "stage_fit": "不适合当前阶段",
        "reason": source_reason,
        "preview": "",
        "matched_keywords": [],
        "user_title": manual_title,
        "verified_title": "",
        "verification_status": "未核验",
        "note_only": manual_preview,
        "user_source": manual_source,
    }

    if not is_valid_web_url(normalized_url):
        result["reason"] = "URL 不完整或格式不对"
        return result
    if source_type == "foreign":
        return result
    if any(normalized_url.lower().endswith(ext) for ext in NON_HTML_FILE_HINTS):
        result["reason"] = "不是 HTML 文档页"
        return result

    def finalize_verified(verified_title: str, reliable_preview: str) -> dict:
        title_for_score = clean_text(verified_title) or normalized_url
        preview_for_score = clean_text(reliable_preview)
        score, status, reason, stage_fit = score_domestic_link(
            normalized_url,
            title_for_score,
            preview_for_score,
            project_input,
        )
        mismatch = False
        if manual_title and clean_text(manual_title).lower() != title_for_score.lower():
            mismatch = True
            reason += "；人工填写标题可能与真实视频标题不一致，请人工确认。"

        matched_keywords = [
            token
            for token in split_domestic_keywords(project_input["keywords"])
            if token in f"{normalized_url} {title_for_score} {preview_for_score}".lower()
        ]
        result.update(
            {
                "title": title_for_score,
                "score": score,
                "status": status,
                "source_type": "bilibili" if is_bv_video else source_type,
                "source_label": "B站视频" if is_bv_video else domestic_source_label(source_type),
                "can_open": True if not is_bv_video else "可能可用，需人工确认",
                "stage_fit": stage_fit,
                "reason": reason,
                "preview": preview_for_score if preview_for_score else ("B站限制自动读取，未获取到可靠正文。" if is_bv_video else ""),
                "matched_keywords": matched_keywords,
                "verified_title": title_for_score,
                "verification_status": "已核验真实标题" if not mismatch else "已核验真实标题，但与人工填写可能不一致",
            }
        )
        return result

    def finalize_unverified() -> dict:
        combined = f"{normalized_url} {manual_title} {manual_source} {manual_description}".lower()
        keywords = split_domestic_keywords(project_input["keywords"])
        matched_keywords = [token for token in keywords if token in combined]
        score = 60 + min(10, len(matched_keywords) * 4)

        province = clean_text(project_input.get("province") or "")
        if province and province in combined:
            score += 4

        stage_hints = {
            "beginner": ["零基础", "基础", "入门"],
            "intermediate": ["进阶", "提高", "强化"],
            "sprint": ["冲刺", "真题", "复习"],
        }
        stage_matches = [hint for hint in stage_hints.get(project_input.get("stage_key"), []) if hint in combined]
        if stage_matches:
            score += 4

        score = min(70, max(60, score))
        reason_bits = ["该链接是 B站具体视频链接，但系统未能核验真实标题和内容，人工填写的信息仅供参考。"]
        if matched_keywords:
            reason_bits.append("用户备注命中关键词：" + "、".join(matched_keywords))
        if province and province in combined:
            reason_bits.append(f"用户备注提到省份：{province}")
        if stage_matches:
            reason_bits.append("用户备注提到阶段：" + "、".join(stage_matches))

        result.update(
            {
                "title": manual_title or normalized_url,
                "score": score,
                "status": "待人工确认",
                "source_type": "bilibili",
                "source_label": "B站视频",
                "can_open": "可能可用，需人工确认",
                "stage_fit": "需要结合真实标题人工确认",
                "reason": "；".join(reason_bits),
                "preview": "B站限制自动读取，未获取到可靠正文。",
                "matched_keywords": matched_keywords,
                "verified_title": "",
                "verification_status": "未核验真实标题",
            }
        )
        return result

    if is_bv_video:
        try:
            page_title, content_preview = extract_page_preview(normalized_url, lang)
        except ValueError:
            return finalize_unverified()

        verified_title = clean_text(page_title)
        readable_preview = ""
        if content_preview and not is_unreadable_text(content_preview):
            readable_preview = clean_text(content_preview)[:MAX_PREVIEW_LENGTH]

        if not verified_title:
            return finalize_unverified()
        return finalize_verified(verified_title, readable_preview)

    try:
        page_title, content_preview = extract_page_preview(normalized_url, lang)
    except ValueError:
        result["score"] = max(0, base_score - 30)
        result["status"] = "无法打开"
        result["reason"] = get_blocked_site_hint(lang)
        return result

    if is_unreadable_text(content_preview):
        content_preview = ""
    unusable, unusable_reason = is_bad_learning_page(page_title, content_preview, normalized_url)
    if unusable:
        result.update(
            {
                "title": clean_text(page_title) or normalized_url,
                "preview": manual_preview,
                "score": max(0, base_score // 2),
                "status": "低质量",
                "reason": unusable_reason,
                "verified_title": clean_text(page_title) or "",
                "verification_status": "已核验真实标题" if clean_text(page_title) else "未核验",
            }
        )
        return result
    return finalize_verified(page_title, content_preview)


def build_domestic_learning_prompt(project_input: dict, search_entries: list[dict], validated_links: list[dict]) -> str:
    verified_links = sorted(
        [item for item in validated_links if str(item.get("verification_status", "")).startswith("已核验") and item.get("score", 0) >= 45],
        key=lambda row: (-row["score"], row["url"]),
    )[:5]
    unverified_links = sorted(
        [item for item in validated_links if "未核验" in str(item.get("verification_status", "")) and item.get("score", 0) >= 45],
        key=lambda row: (-row["score"], row["url"]),
    )[:5]

    if verified_links:
        verified_text = "\n".join(
            f"{index}. {item.get('verified_title') or item.get('title')}\n"
            f"   URL：{item.get('url')}\n"
            f"   核验状态：{item.get('verification_status')}\n"
            f"   推荐分数：{item.get('score', 0)}\n"
            f"   推荐理由：{item.get('reason')}"
            for index, item in enumerate(verified_links, start=1)
        )
    else:
        verified_text = "当前没有已核验的高分资料。"

    if unverified_links:
        unverified_text = "\n".join(
            f"{index}. 用户填写标题：{item.get('user_title') or '未填写'}\n"
            f"   URL：{item.get('url')}\n"
            f"   核验状态：{item.get('verification_status')}\n"
            f"   推荐分数：{item.get('score', 0)}\n"
            f"   说明：{item.get('reason')}"
            for index, item in enumerate(unverified_links, start=1)
        )
    else:
        unverified_text = "当前没有待确认的未核验候选。"

    search_text = "\n".join(f"- {item['label']}\n  说明：{item['reason']}" for item in search_entries)
    special_note = "专升本场景必须先核对省教育考试院 / 教育厅政策，视频和课程只能作为学习辅助。" if project_input.get("exam_mode") else "优先官方政策，再看正规课程与教学视频。"

    return f"""你是一名中国国内学习资料搜索教练。请基于用户输入、搜索入口建议和候选资料，生成学习方案。

要求 AI 输出：
1. 官方政策优先查看清单
2. 已核验资料里哪些先看，哪些后看
3. 未核验资料里哪些只能作为待确认候选，不能强推荐
4. 每个资料为什么推荐
5. 每周怎么安排
6. 每阶段重点
7. 课后练习
8. 复习任务
9. 注意先核对官方政策

用户输入：
- 学习主题：{project_input["topic"]}
- 平台：{project_input["platform_label"]}
- 关键词：{project_input["keywords"]}
- 省份：{project_input["province"] or "未填写"}
- 当前阶段：{project_input["stage_label"]}
- 学习目标：{project_input["goal"]}

已核验资料：
{verified_text}

未核验资料：
{unverified_text}

搜索入口建议：
{search_text}

补充规则：
{special_note}
- 不要把未核验资料当成确定有效的主推荐。
- 不要调用任何 AI API。
- 不要把完整网页全文塞进方案。
"""


def run_china_learning_coach(project_input: dict, candidate_links_raw: str, candidate_info_raw: str = "", lang: str = "zh") -> dict:
    messages: list[str] = []
    if project_input.get("exam_mode") and not project_input.get("province"):
        messages.append("专升本场景建议填写省份，这样才能优先找到对应省的官方政策。")
    if project_input.get("exam_mode"):
        messages.append("专升本场景请优先查看省教育考试院 / 教育厅政策，视频和课程只作辅助。")

    search_entries = build_domestic_search_entries(project_input)
    candidate_info_map = parse_candidate_info_lines(candidate_info_raw)
    candidate_urls = extract_candidate_urls(candidate_links_raw)
    for url in candidate_info_map:
        if url not in candidate_urls:
            candidate_urls.append(url)

    validated_links = [
        evaluate_domestic_candidate(url, project_input, lang, candidate_info_map.get(url, {}))
        for url in candidate_urls[:10]
    ]
    validated_links = sorted(validated_links, key=lambda item: (-item.get("score", 0), item.get("url", "")))

    if not candidate_urls:
        messages.append("未提供候选链接，系统仍然会生成学习方案提示词。")
        messages.append("当前还没有经过验证的资料链接，请先从上方搜索入口找到资料后粘贴回来验证。")
    elif not any(item.get("score", 0) >= 45 for item in validated_links):
        messages.append("当前候选资料质量较低，建议换一个搜索词，或补充更具体的视频标题、UP主和简介。")

    return {
        "messages": messages,
        "search_entries": search_entries,
        "candidate_results": validated_links,
        "prompt": build_domestic_learning_prompt(project_input, search_entries, validated_links),
        "candidate_count": len(candidate_urls),
        "usable_count": sum(1 for item in validated_links if item.get("score", 0) >= 45),
        "official_count": sum(1 for item in validated_links if item.get("source_type") == "official" and item.get("score", 0) >= 45),
    }


def render_china_learning_coach(lang: str) -> None:
    labels = {
        "title": "中国国内学习资料搜索教练",
        "caption": "输入学习目标后，系统先给出国内搜索入口，再验证你粘贴的候选链接，最后生成可复制给任意 AI 的学习方案提示词。",
        "topic": "学习主题",
        "platform": "平台",
        "platform_options": ["B站", "官方政策", "中国大学MOOC", "学堂在线", "综合"],
        "keywords": "关键词",
        "province": "省份",
        "stage": "当前阶段",
        "stage_options": ["零基础", "已学一点", "冲刺"],
        "goal": "学习目标",
        "start": "开始搜索并生成学习方案",
        "auto_result": "自动处理结果",
        "candidate_result": "候选链接评分结果",
        "prompt": "可复制的学习方案提示词",
        "search_entries": "搜索入口建议",
        "paste_title": "粘贴你找到的候选链接进行验证",
        "paste_hint": "候选链接一行一个；候选资料说明可按“链接 | 标题 | UP主/来源 | 简介/你看到的描述”填写。",
        "paste_placeholder": "https://www.bilibili.com/video/BV1husGzwEtZ/",
        "info_placeholder": "https://www.bilibili.com/video/BVxxxx | 山东专升本英语零基础课程 | B站UP主 | 适合零基础，讲英语基础和备考方法",
        "score": "推荐分数",
        "reason": "推荐理由",
        "source_type": "来源类型",
        "can_open": "是否可打开",
        "stage_fit": "是否适合当前阶段",
        "matched": "匹配关键词",
        "prompt_hint": "把下面提示词复制到任意 AI 工具里即可，不会自动调用 AI，也不会写入数据库。",
    }

    st.subheader(labels["title"])
    st.caption(labels["caption"])
    with st.form("china_learning_coach_form"):
        left_col, right_col = st.columns(2)
        with left_col:
            topic = st.text_input(labels["topic"], key="china_learning_topic")
            platform_label = st.selectbox(labels["platform"], options=labels["platform_options"], key="china_learning_platform")
            keywords = st.text_input(labels["keywords"], key="china_learning_keywords")
        with right_col:
            province = st.text_input(labels["province"], key="china_learning_province")
            stage_label = st.selectbox(labels["stage"], options=labels["stage_options"], key="china_learning_stage")
            goal = st.text_area(labels["goal"], height=140, key="china_learning_goal")

        with st.expander(labels["paste_title"], expanded=False):
            st.caption(labels["paste_hint"])
            candidate_links_raw = st.text_area(
                "候选链接，一行一个",
                placeholder=labels["paste_placeholder"],
                height=100,
                key="china_learning_candidate_links",
            )
            candidate_info_raw = st.text_area(
                "候选资料说明",
                placeholder=labels["info_placeholder"],
                height=140,
                key="china_learning_candidate_info",
            )

        submitted = st.form_submit_button(labels["start"], type="primary")

    if submitted:
        if not topic.strip() or not keywords.strip() or not goal.strip() or not stage_label.strip():
            st.warning("请至少填写学习主题、关键词、学习目标，并选择阶段。")
            return
        platform_keys = ["bilibili", "policy", "mooc", "xuetangx", "mixed"]
        stage_keys = ["beginner", "intermediate", "sprint"]
        project_input = {
            "topic": topic.strip(),
            "platform_label": platform_label,
            "platform_key": platform_keys[labels["platform_options"].index(platform_label)],
            "keywords": keywords.strip(),
            "province": province.strip(),
            "stage_label": stage_label,
            "stage_key": stage_keys[labels["stage_options"].index(stage_label)],
            "goal": goal.strip(),
            "exam_mode": "专升本" in f"{topic} {keywords}".lower(),
        }
        result = run_china_learning_coach(project_input, candidate_links_raw, candidate_info_raw, lang)
        result["project_input"] = project_input
        st.session_state["china_learning_coach_result"] = result
        st.session_state["china_learning_coach_prompt_output"] = result["prompt"]

    result = st.session_state.get("china_learning_coach_result")
    st.subheader(labels["auto_result"])
    if not result:
        st.info("点击“开始搜索并生成学习方案”后，这里会显示结果。")
        st.caption("官方政策优先，B站和课程平台只作为辅助。")
        return

    for message in result.get("messages", []):
        st.warning(message)
    c1, c2, c3 = st.columns(3)
    c1.metric("候选链接", result.get("candidate_count", 0))
    c2.metric("可用链接", result.get("usable_count", 0))
    c3.metric("官方链接", result.get("official_count", 0))

    st.markdown(f"**{labels['search_entries']}**")
    group_labels = {
        "official": "官方政策入口",
        "bilibili": "B站视频入口",
        "course": "课程平台入口",
        "auxiliary": "辅助资料入口",
    }
    for group in ["official", "bilibili", "course", "auxiliary"]:
        items = [item for item in result.get("search_entries", []) if item.get("group") == group]
        if items:
            render_search_entry_group(group_labels[group], items)

    st.subheader(labels["candidate_result"])
    candidate_results = result.get("candidate_results", [])
    if candidate_results:
        for item in candidate_results:
            display_title = item.get("verified_title") or item.get("user_title") or item.get("title")
            st.markdown(f"**标题**：{display_title}")
            st.write(f"{labels['source_type']}：{item.get('source_label')}")
            st.write(f"{labels['can_open']}：{candidate_open_text(item.get('can_open'))}")
            st.write(f"核验状态：{item.get('verification_status')}")
            st.write(f"用户填写标题：{item.get('user_title') or '未填写'}")
            st.write(f"系统核验标题：{item.get('verified_title') or '未获取到'}")
            st.write(f"{labels['score']}：{item.get('score', 0)}")
            st.write(f"{labels['stage_fit']}：{item.get('stage_fit')}")
            if item.get("matched_keywords"):
                st.write(f"{labels['matched']}：{', '.join(item['matched_keywords'])}")
            st.write(f"{labels['reason']}：{item.get('reason')}")
            st.code(sanitize_url_value(item.get("url") or ""))
            preview = clean_text(item.get("preview") or "")
            if preview:
                st.text_area(
                    f"资料说明 #{sanitize_url_value(item.get('url') or '')}",
                    value=preview[:MAX_PREVIEW_LENGTH],
                    height=150,
                    disabled=True,
                    key=f"china_candidate_preview_verify_{sanitize_url_value(item.get('url') or '')}",
                )
            elif item.get("source_type") == "bilibili":
                st.info("B站限制自动读取，未获取到可靠正文。")
            st.divider()
    else:
        st.info("当前还没有经过验证的资料链接，请先从上方搜索入口找到资料后粘贴回来验证。")

    st.subheader(labels["prompt"])
    st.caption(labels["prompt_hint"])
    st.text_area(labels["prompt"], value=st.session_state.get("china_learning_coach_prompt_output", ""), height=420, key="china_learning_prompt_display")


_legacy_extract_page_preview = extract_page_preview


def _document_to_dict(document) -> dict:
    if document is None:
        return {}
    if isinstance(document, dict):
        return document
    if hasattr(document, "as_dict"):
        return document.as_dict()
    data = {}
    for key in ("title", "text", "raw_text", "description", "url", "sitename"):
        if hasattr(document, key):
            data[key] = getattr(document, key)
    return data


def _extract_preview_with_bs4_bytes(html_bytes: bytes, lang: str) -> tuple[str, str]:
    soup = BeautifulSoup(html_bytes, "html.parser")
    for tag in soup(["script", "style", "noscript", "header", "footer", "svg"]):
        tag.decompose()

    title = clean_text(soup.title.get_text()) if soup.title else ""
    preview_text = ""
    for selector in CONTENT_SELECTORS:
        node = soup.select_one(selector)
        if not node:
            continue
        text = clean_text(node.get_text(" ", strip=True))
        if len(text) >= 120:
            preview_text = text
            break
    if not preview_text:
        preview_text = clean_text(soup.get_text(" ", strip=True))
    return title, preview_text[:MAX_PREVIEW_LENGTH]


def _extract_preview_with_trafilatura(url: str, html_bytes: bytes) -> tuple[str, str]:
    try:
        from trafilatura import bare_extraction
    except ImportError:
        return "", ""

    try:
        document = bare_extraction(html_bytes, url=url, with_metadata=True, fast=True)
    except Exception:
        return "", ""

    data = _document_to_dict(document)
    title = clean_text(data.get("title") or "")
    preview = clean_text(
        data.get("text")
        or data.get("raw_text")
        or data.get("description")
        or ""
    )
    return title, preview[:MAX_PREVIEW_LENGTH]


def extract_page_preview(url: str, lang: str) -> tuple[str, str]:
    html_bytes = fetch_html_bytes(url, lang)
    tf_title, tf_preview = _extract_preview_with_trafilatura(url, html_bytes)

    if tf_preview and not is_unreadable_text(tf_preview):
        if is_bilibili_video_url(url) and len(clean_text(tf_preview)) < 60:
            return tf_title or str(t(lang, "unnamed")), "B站限制自动读取，未获取到可靠正文。"
        return tf_title or str(t(lang, "unnamed")), tf_preview[:MAX_PREVIEW_LENGTH]

    bs4_title, bs4_preview = _extract_preview_with_bs4_bytes(html_bytes, lang)
    if is_bilibili_video_url(url):
        verified_title = tf_title or bs4_title
        if verified_title:
            readable_preview = bs4_preview if bs4_preview and not is_unreadable_text(bs4_preview) else ""
            if readable_preview and len(clean_text(readable_preview)) >= 60:
                return verified_title, readable_preview[:MAX_PREVIEW_LENGTH]
            return verified_title, "B站限制自动读取，未获取到可靠正文。"

    if bs4_preview and not is_unreadable_text(bs4_preview):
        return (tf_title or bs4_title or str(t(lang, "unnamed"))), bs4_preview[:MAX_PREVIEW_LENGTH]

    return _legacy_extract_page_preview(url, lang)


def parse_candidate_info_lines(raw: str) -> dict[str, dict]:
    candidate_info: dict[str, dict] = {}
    for line in (raw or "").splitlines():
        line = line.strip()
        if not line:
            continue
        parts = [part.strip() for part in line.split("|")]
        url = sanitize_url_value(parts[0] if parts else "")
        url, _fragment = urldefrag(url)
        if not is_valid_web_url(url):
            continue
        candidate_info[url] = {
            "url": url,
            "manual_title": parts[1] if len(parts) > 1 else "",
            "manual_source": parts[2] if len(parts) > 2 else "",
            "manual_description": parts[3] if len(parts) > 3 else "",
        }
    return candidate_info


def build_manual_preview(info: dict) -> str:
    lines = []
    if info.get("manual_title"):
        lines.append(f"用户填写标题：{info['manual_title']}")
    if info.get("manual_source"):
        lines.append(f"UP主/来源：{info['manual_source']}")
    if info.get("manual_description"):
        lines.append(f"简介/描述：{info['manual_description']}")
    return "\n".join(lines)


def build_domestic_search_entries(project_input: dict) -> list[dict]:
    topic = clean_text(project_input.get("topic") or "")
    province = clean_text(project_input.get("province") or "")
    stage_label = clean_text(project_input.get("stage_label") or "")
    platform_key = project_input.get("platform_key") or "mixed"
    exam_mode = bool(project_input.get("exam_mode"))
    province_prefix = f"{province} " if province else ""
    entries: list[dict] = []

    def add(group: str, label: str, query: str, reason: str, url: str | None = None) -> None:
        entries.append(
            {
                "group": group,
                "label": label,
                "query": query,
                "url": url or build_baidu_search_url(query),
                "reason": reason,
            }
        )

    if exam_mode or platform_key in {"policy", "mixed"}:
        for query, reason in [
            (f"{province_prefix}专升本 教育考试院".strip(), "先看省教育考试院，确认报名、考试和时间安排。"),
            (f"{province_prefix}专升本 教育厅".strip(), "再看教育厅政策和官方通知。"),
            (f"{province_prefix}专升本 招生政策".strip(), "查招生简章、招生计划和院校通知。"),
            (f"{province_prefix}专升本 报名时间".strip(), "确认报名窗口和重要截止时间。"),
        ]:
            add("official", f"百度搜索：{query}", query, reason)

    if platform_key in {"bilibili", "mixed"}:
        if exam_mode:
            video_queries = [
                f"{province_prefix}专升本 {stage_label}".strip(),
                f"{province_prefix}专升本 英语 {stage_label}".strip(),
                f"{province_prefix}专升本 高数 基础".strip(),
                f"{province_prefix}专升本 备考计划".strip(),
                f"{province_prefix}专升本 经验".strip(),
                "专升本 英语 词汇 语法",
                "专升本 高数 基础 真题",
            ]
        else:
            video_queries = [
                f"{province_prefix}{topic} {stage_label}".strip(),
                f"{topic} 入门 教程".strip(),
                f"{topic} 系统课".strip(),
                f"{topic} 备考计划".strip(),
            ]
        for query in video_queries:
            add(
                "bilibili",
                f"B站搜索：{query}",
                query,
                "先打开搜索结果，再把具体视频链接和标题粘贴回来评分。",
                url=f"https://search.bilibili.com/all?keyword={quote_plus(query)}",
            )

    if platform_key in {"mooc", "xuetangx", "mixed"}:
        add("course", "中国大学MOOC 搜索：英语 / 高数", "site:icourse163.org 专升本 英语 高数", "找正规课程页面，适合系统学习。")
        add("course", "学堂在线 搜索：高等数学", "site:xuetangx.com 高等数学 基础", "适合按章节补基础。")
        add("course", "国家智慧教育平台 搜索：专升本", "site:smartedu.cn 专升本", "优先找官方教学和资源库。")

    if platform_key == "mixed":
        add("auxiliary", "中国教育在线 搜索：专升本经验", "site:eol.cn 专升本 经验", "只作辅助参考，不替代官方政策。")
        add("auxiliary", "知乎 搜索：专升本备考经验", "site:zhihu.com 专升本 备考经验", "只看经验总结，注意甄别。")

    if not entries:
        add("official", f"百度搜索：{province_prefix}{topic} 教育考试院".strip(), f"{province_prefix}{topic} 教育考试院".strip(), "默认先找官方政策。")
    return entries[:14]


def score_domestic_link(url: str, title: str, preview: str, project_input: dict) -> tuple[int, str, str, str]:
    source_type, source_score, source_reason = classify_domestic_source(url)
    if source_type == "foreign":
        return 0, "低质量", source_reason, "不适合当前阶段"

    combined = f"{sanitize_url_value(url)} {clean_text(title)} {clean_text(preview)}".lower()
    keywords = split_domestic_keywords(project_input["keywords"])
    matched_keywords = [token for token in keywords if token in combined]
    score = source_score + len(matched_keywords) * 8
    reason_bits = [source_reason]

    if matched_keywords:
        reason_bits.append("关键词命中：" + "、".join(matched_keywords))

    province = clean_text(project_input.get("province") or "")
    if province and province in combined:
        score += 10
        reason_bits.append(f"包含省份：{province}")

    stage_hints = {
        "beginner": ["零基础", "基础", "入门", "新手", "导学"],
        "intermediate": ["进阶", "提高", "强化", "专题", "系统"],
        "sprint": ["冲刺", "真题", "模拟", "复习", "考前", "押题"],
    }
    stage_key = project_input.get("stage_key")
    stage_matches = [hint for hint in stage_hints.get(stage_key, []) if hint in combined]
    if stage_matches:
        score += 10
        reason_bits.append("阶段匹配：" + "、".join(stage_matches[:3]))

    goal_tokens = [token for token in split_domestic_keywords(project_input.get("goal") or "") if len(token) >= 2]
    goal_matches = [token for token in goal_tokens if token in combined]
    if goal_matches:
        score += min(10, len(goal_matches) * 4)
        reason_bits.append("学习目标相关：" + "、".join(goal_matches[:3]))

    useful_terms = ["课程", "系统课", "真题", "基础", "复习", "计划", "经验", "词汇", "语法", "例题", "备考"]
    useful_matches = [term for term in useful_terms if term in combined]
    if useful_matches:
        score += min(12, len(useful_matches) * 2)
        reason_bits.append("资料特征：" + "、".join(useful_matches[:5]))

    if project_input.get("exam_mode") and "专升本" in combined:
        score += 8
        reason_bits.append("符合专升本场景")

    if source_type == "official" and project_input.get("exam_mode"):
        score += 8
        reason_bits.append("官方政策优先")

    if any(term in combined for term in ["广告", "营销", "培训班", "报名优惠", "私聊", "加群", "引流", "下载app", "登录"]):
        score -= 25
        reason_bits.append("疑似广告或引流")

    if source_type == "bilibili" and not is_bilibili_video_url(url):
        score = min(score, 42)
        reason_bits.append("不是具体 BV 视频链接")

    score = max(0, min(100, score))
    if score >= 75:
        status, stage_fit = "推荐", "适合当前阶段"
    elif score >= 45:
        status, stage_fit = "可参考", "需要人工确认"
    else:
        status, stage_fit = "低质量", "不适合当前阶段"
    return score, status, "；".join(reason_bits), stage_fit


def evaluate_domestic_candidate(raw_url: str, project_input: dict, lang: str, candidate_info: dict | None = None) -> dict:
    normalized_url = sanitize_url_value(raw_url)
    normalized_url, _fragment = urldefrag(normalized_url)
    candidate_info = candidate_info or {}

    source_type, base_score, source_reason = classify_domestic_source(normalized_url)
    manual_title = clean_text(candidate_info.get("manual_title") or "")
    manual_source = clean_text(candidate_info.get("manual_source") or "")
    manual_description = clean_text(candidate_info.get("manual_description") or "")
    manual_preview = build_manual_preview(candidate_info)
    is_bv_video = is_bilibili_video_url(normalized_url)

    result = {
        "title": manual_title or normalized_url,
        "url": normalized_url,
        "score": 0,
        "status": "低质量",
        "source_type": source_type,
        "source_label": domestic_source_label(source_type),
        "can_open": False,
        "stage_fit": "不适合当前阶段",
        "reason": source_reason,
        "preview": "",
        "matched_keywords": [],
        "user_title": manual_title,
        "verified_title": "",
        "verification_status": "未核验",
        "note_only": manual_preview,
        "user_source": manual_source,
    }

    if not is_valid_web_url(normalized_url):
        result["reason"] = "URL 不完整或格式不对"
        return result
    if source_type == "foreign":
        return result
    if any(normalized_url.lower().endswith(ext) for ext in NON_HTML_FILE_HINTS):
        result["reason"] = "不是 HTML 文档页"
        return result

    def finalize_unverified() -> dict:
        combined = f"{normalized_url} {manual_title} {manual_source} {manual_description}".lower()
        keywords = split_domestic_keywords(project_input["keywords"])
        matched_keywords = [token for token in keywords if token in combined]
        score = 60 + min(10, len(matched_keywords) * 4)

        province = clean_text(project_input.get("province") or "")
        if province and province in combined:
            score += 4

        stage_hints = {
            "beginner": ["零基础", "基础", "入门"],
            "intermediate": ["进阶", "提高", "强化"],
            "sprint": ["冲刺", "真题", "复习"],
        }
        stage_matches = [hint for hint in stage_hints.get(project_input.get("stage_key"), []) if hint in combined]
        if stage_matches:
            score += 4

        score = min(70, max(60, score))
        reason_bits = ["该链接是 B站具体视频链接，但系统未能核验真实标题和内容，人工填写的信息仅供参考。"]
        if matched_keywords:
            reason_bits.append("用户备注命中关键词：" + "、".join(matched_keywords))
        if province and province in combined:
            reason_bits.append(f"用户备注提到省份：{province}")
        if stage_matches:
            reason_bits.append("用户备注提到阶段：" + "、".join(stage_matches))

        result.update(
            {
                "title": manual_title or normalized_url,
                "score": score,
                "status": "待人工确认",
                "source_type": "bilibili",
                "source_label": "B站视频",
                "can_open": "可能可用，需人工确认",
                "stage_fit": "需要结合真实标题人工确认",
                "reason": "；".join(reason_bits),
                "preview": "B站限制自动读取，未获取到可靠正文。",
                "matched_keywords": matched_keywords,
                "verified_title": "",
                "verification_status": "未核验真实标题",
            }
        )
        return result

    def finalize_verified(verified_title: str, reliable_preview: str) -> dict:
        title_for_score = clean_text(verified_title) or normalized_url
        preview_for_score = clean_text(reliable_preview)
        score, status, reason, stage_fit = score_domestic_link(normalized_url, title_for_score, preview_for_score, project_input)
        matched_keywords = [
            token
            for token in split_domestic_keywords(project_input["keywords"])
            if token in f"{normalized_url} {title_for_score} {preview_for_score}".lower()
        ]
        mismatch = False
        if manual_title and manual_title.lower() != title_for_score.lower():
            mismatch = True
            reason += "；人工填写标题可能与真实视频标题不一致，请人工确认。"
        result.update(
            {
                "title": title_for_score,
                "score": score,
                "status": status,
                "source_type": "bilibili" if is_bv_video else source_type,
                "source_label": "B站视频" if is_bv_video else domestic_source_label(source_type),
                "can_open": "可能可用，需人工确认" if is_bv_video else True,
                "stage_fit": stage_fit,
                "reason": reason,
                "preview": preview_for_score if preview_for_score else ("B站限制自动读取，未获取到可靠正文。" if is_bv_video else ""),
                "matched_keywords": matched_keywords,
                "verified_title": title_for_score,
                "verification_status": "已核验真实标题，但与人工填写可能不一致" if mismatch else "已核验真实标题",
            }
        )
        return result

    if is_bv_video:
        try:
            page_title, content_preview = extract_page_preview(normalized_url, lang)
        except ValueError:
            return finalize_unverified()
        verified_title = clean_text(page_title)
        if not verified_title:
            return finalize_unverified()
        reliable_preview = ""
        if content_preview and content_preview != "B站限制自动读取，未获取到可靠正文。" and not is_unreadable_text(content_preview):
            reliable_preview = clean_text(content_preview)[:MAX_PREVIEW_LENGTH]
        return finalize_verified(verified_title, reliable_preview)

    try:
        page_title, content_preview = extract_page_preview(normalized_url, lang)
    except ValueError:
        result["score"] = max(0, base_score - 30)
        result["status"] = "无法打开"
        result["reason"] = get_blocked_site_hint(lang)
        return result

    if is_unreadable_text(content_preview):
        content_preview = ""
    unusable, unusable_reason = is_bad_learning_page(page_title, content_preview, normalized_url)
    if unusable:
        result.update(
            {
                "title": clean_text(page_title) or normalized_url,
                "preview": manual_preview,
                "score": max(0, base_score // 2),
                "status": "低质量",
                "reason": unusable_reason,
                "verified_title": clean_text(page_title) or "",
                "verification_status": "已核验真实标题" if clean_text(page_title) else "未核验",
            }
        )
        return result
    return finalize_verified(page_title, content_preview)


def build_domestic_learning_prompt(project_input: dict, search_entries: list[dict], validated_links: list[dict]) -> str:
    verified_links = sorted(
        [item for item in validated_links if str(item.get("verification_status", "")).startswith("已核验") and item.get("score", 0) >= 45],
        key=lambda row: (-row["score"], row["url"]),
    )[:5]
    unverified_links = sorted(
        [item for item in validated_links if "未核验" in str(item.get("verification_status", "")) and item.get("score", 0) >= 45],
        key=lambda row: (-row["score"], row["url"]),
    )[:5]

    if verified_links:
        verified_text = "\n".join(
            f"{index}. {item.get('verified_title') or item.get('title')}\n"
            f"   URL：{item.get('url')}\n"
            f"   核验状态：{item.get('verification_status')}\n"
            f"   推荐分数：{item.get('score', 0)}\n"
            f"   推荐理由：{item.get('reason')}"
            for index, item in enumerate(verified_links, start=1)
        )
    else:
        verified_text = "当前没有已核验的高分资料。"

    if unverified_links:
        unverified_text = "\n".join(
            f"{index}. 用户填写标题：{item.get('user_title') or '未填写'}\n"
            f"   URL：{item.get('url')}\n"
            f"   核验状态：{item.get('verification_status')}\n"
            f"   推荐分数：{item.get('score', 0)}\n"
            f"   说明：{item.get('reason')}"
            for index, item in enumerate(unverified_links, start=1)
        )
    else:
        unverified_text = "当前没有待确认的未核验候选。"

    search_text = "\n".join(f"- {item['label']}\n  说明：{item['reason']}" for item in search_entries)
    special_note = "专升本场景必须先核对省教育考试院 / 教育厅政策，视频和课程只能作为学习辅助。" if project_input.get("exam_mode") else "优先官方政策，再看正规课程与教学视频。"

    return f"""你是一名中国国内学习资料搜索教练。请基于用户输入、搜索入口建议和候选资料，生成学习方案。

要求 AI 输出：
1. 官方政策优先查看清单
2. 已核验资料里哪些先看，哪些后看
3. 未核验资料里哪些只能作为待确认候选，不能强推荐
4. 每个资料为什么推荐
5. 每周怎么安排
6. 每阶段重点
7. 课后练习
8. 复习任务
9. 注意先核对官方政策

用户输入：
- 学习主题：{project_input["topic"]}
- 平台：{project_input["platform_label"]}
- 关键词：{project_input["keywords"]}
- 省份：{project_input["province"] or "未填写"}
- 当前阶段：{project_input["stage_label"]}
- 学习目标：{project_input["goal"]}

已核验资料：
{verified_text}

未核验资料：
{unverified_text}

搜索入口建议：
{search_text}

补充规则：
{special_note}
- 不要把未核验资料当成确定有效的主推荐。
- 不要调用任何 AI API。
- 不要把完整网页全文塞进方案。
"""


def run_china_learning_coach(project_input: dict, candidate_links_raw: str, candidate_info_raw: str = "", lang: str = "zh") -> dict:
    messages: list[str] = []
    if project_input.get("exam_mode") and not project_input.get("province"):
        messages.append("专升本场景建议填写省份，这样才能优先找到对应省的官方政策。")
    if project_input.get("exam_mode"):
        messages.append("专升本场景请优先查看省教育考试院 / 教育厅政策，视频和课程只作辅助。")

    search_entries = build_domestic_search_entries(project_input)
    candidate_info_map = parse_candidate_info_lines(candidate_info_raw)
    candidate_urls = extract_candidate_urls(candidate_links_raw)
    for url in candidate_info_map:
        if url not in candidate_urls:
            candidate_urls.append(url)

    validated_links = [
        evaluate_domestic_candidate(url, project_input, lang, candidate_info_map.get(url, {}))
        for url in candidate_urls[:10]
    ]
    validated_links = sorted(validated_links, key=lambda item: (-item.get("score", 0), item.get("url", "")))

    if not candidate_urls:
        messages.append("未提供候选链接，系统仍然会生成学习方案提示词。")
        messages.append("当前还没有经过验证的资料链接，请先从上方搜索入口找到资料后粘贴回来验证。")
    elif not any(item.get("score", 0) >= 45 for item in validated_links):
        messages.append("当前候选资料质量较低，建议换一个搜索词，或补充更具体的视频标题、UP主和简介。")

    return {
        "messages": messages,
        "search_entries": search_entries,
        "candidate_results": validated_links,
        "prompt": build_domestic_learning_prompt(project_input, search_entries, validated_links),
        "candidate_count": len(candidate_urls),
        "usable_count": sum(1 for item in validated_links if item.get("score", 0) >= 45),
        "official_count": sum(1 for item in validated_links if item.get("source_type") == "official" and item.get("score", 0) >= 45),
    }


def render_china_learning_coach(lang: str) -> None:
    labels = {
        "title": "中国国内学习资料搜索教练",
        "caption": "输入学习目标后，系统先给出国内搜索入口，再验证你粘贴的候选链接，最后生成可复制给任意 AI 的学习方案提示词。",
        "topic": "学习主题",
        "platform": "平台",
        "platform_options": ["B站", "官方政策", "中国大学MOOC", "学堂在线", "综合"],
        "keywords": "关键词",
        "province": "省份",
        "stage": "当前阶段",
        "stage_options": ["零基础", "已学一点", "冲刺"],
        "goal": "学习目标",
        "start": "开始搜索并生成学习方案",
        "auto_result": "自动处理结果",
        "candidate_result": "候选链接评分结果",
        "prompt": "可复制的学习方案提示词",
        "search_entries": "搜索入口建议",
        "paste_title": "粘贴你找到的候选链接进行验证",
        "paste_hint": "候选链接一行一个；候选资料说明可按“链接 | 标题 | UP主/来源 | 简介/你看到的描述”填写。",
        "paste_placeholder": "https://www.bilibili.com/video/BV1husGzwEtZ/",
        "info_placeholder": "https://www.bilibili.com/video/BVxxxx | 山东专升本英语零基础课程 | B站UP主 | 适合零基础，讲英语基础和备考方法",
        "score": "推荐分数",
        "reason": "推荐理由",
        "source_type": "来源类型",
        "can_open": "是否可打开",
        "stage_fit": "是否适合当前阶段",
        "matched": "匹配关键词",
        "prompt_hint": "把下面提示词复制到任意 AI 工具里即可，不会自动调用 AI，也不会写入数据库。",
    }

    st.subheader(labels["title"])
    st.caption(labels["caption"])
    with st.form("china_learning_coach_form"):
        left_col, right_col = st.columns(2)
        with left_col:
            topic = st.text_input(labels["topic"], key="china_learning_topic")
            platform_label = st.selectbox(labels["platform"], options=labels["platform_options"], key="china_learning_platform")
            keywords = st.text_input(labels["keywords"], key="china_learning_keywords")
        with right_col:
            province = st.text_input(labels["province"], key="china_learning_province")
            stage_label = st.selectbox(labels["stage"], options=labels["stage_options"], key="china_learning_stage")
            goal = st.text_area(labels["goal"], height=140, key="china_learning_goal")

        with st.expander(labels["paste_title"], expanded=False):
            st.caption(labels["paste_hint"])
            candidate_links_raw = st.text_area(
                "候选链接，一行一个",
                placeholder=labels["paste_placeholder"],
                height=100,
                key="china_learning_candidate_links",
            )
            candidate_info_raw = st.text_area(
                "候选资料说明",
                placeholder=labels["info_placeholder"],
                height=140,
                key="china_learning_candidate_info",
            )

        submitted = st.form_submit_button(labels["start"], type="primary")

    if submitted:
        if not topic.strip() or not keywords.strip() or not goal.strip() or not stage_label.strip():
            st.warning("请至少填写学习主题、关键词、学习目标，并选择阶段。")
            return
        platform_keys = ["bilibili", "policy", "mooc", "xuetangx", "mixed"]
        stage_keys = ["beginner", "intermediate", "sprint"]
        project_input = {
            "topic": topic.strip(),
            "platform_label": platform_label,
            "platform_key": platform_keys[labels["platform_options"].index(platform_label)],
            "keywords": keywords.strip(),
            "province": province.strip(),
            "stage_label": stage_label,
            "stage_key": stage_keys[labels["stage_options"].index(stage_label)],
            "goal": goal.strip(),
            "exam_mode": "专升本" in f"{topic} {keywords}".lower(),
        }
        result = run_china_learning_coach(project_input, candidate_links_raw, candidate_info_raw, lang)
        result["project_input"] = project_input
        st.session_state["china_learning_coach_result"] = result
        st.session_state["china_learning_coach_prompt_output"] = result["prompt"]

    result = st.session_state.get("china_learning_coach_result")
    st.subheader(labels["auto_result"])
    if not result:
        st.info("点击“开始搜索并生成学习方案”后，这里会显示结果。")
        st.caption("官方政策优先，B站和课程平台只作为辅助。")
        return

    for message in result.get("messages", []):
        st.warning(message)
    c1, c2, c3 = st.columns(3)
    c1.metric("候选链接", result.get("candidate_count", 0))
    c2.metric("可用链接", result.get("usable_count", 0))
    c3.metric("官方链接", result.get("official_count", 0))

    st.markdown(f"**{labels['search_entries']}**")
    group_labels = {
        "official": "官方政策入口",
        "bilibili": "B站视频入口",
        "course": "课程平台入口",
        "auxiliary": "辅助资料入口",
    }
    for group in ["official", "bilibili", "course", "auxiliary"]:
        items = [item for item in result.get("search_entries", []) if item.get("group") == group]
        if items:
            render_search_entry_group(group_labels[group], items)

    st.subheader(labels["candidate_result"])
    candidate_results = result.get("candidate_results", [])
    if candidate_results:
        for item in candidate_results:
            display_title = item.get("verified_title") or item.get("user_title") or item.get("title")
            st.markdown(f"**标题**：{display_title}")
            st.write(f"{labels['source_type']}：{item.get('source_label')}")
            st.write(f"{labels['can_open']}：{candidate_open_text(item.get('can_open'))}")
            st.write(f"核验状态：{item.get('verification_status')}")
            st.write(f"用户填写标题：{item.get('user_title') or '未填写'}")
            st.write(f"系统核验标题：{item.get('verified_title') or '未获取到'}")
            st.write(f"{labels['score']}：{item.get('score', 0)}")
            st.write(f"{labels['stage_fit']}：{item.get('stage_fit')}")
            if item.get("matched_keywords"):
                st.write(f"{labels['matched']}：{', '.join(item['matched_keywords'])}")
            st.write(f"{labels['reason']}：{item.get('reason')}")
            st.code(sanitize_url_value(item.get("url") or ""))
            preview = clean_text(item.get("preview") or "")
            if preview:
                st.text_area(
                    f"资料说明 #{sanitize_url_value(item.get('url') or '')}",
                    value=preview[:MAX_PREVIEW_LENGTH],
                    height=150,
                    disabled=True,
                    key=f"china_candidate_preview_upgrade_{sanitize_url_value(item.get('url') or '')}",
                )
            elif item.get("source_type") == "bilibili":
                st.info("B站限制自动读取，未获取到可靠正文。")
            st.divider()
    else:
        st.info("当前还没有经过验证的资料链接，请先从上方搜索入口找到资料后粘贴回来验证。")

    st.subheader(labels["prompt"])
    st.caption(labels["prompt_hint"])
    st.text_area(
        labels["prompt"],
        value=st.session_state.get("china_learning_coach_prompt_output", ""),
        height=420,
        key="china_learning_prompt_display",
    )


def is_reliable_bilibili_title(title: str, url: str = "") -> bool:
    title = clean_text(title or "")
    if not title:
        return False

    lowered = title.lower()
    invalid_fragments = [
        "未命名",
        "未获取到",
        "读取失败",
        "自动读取失败",
        "b站限制自动读取",
        "未获取到可靠正文",
        "none",
        "null",
        "untitled",
        "bilibili.com/video",
    ]
    if any(fragment in lowered for fragment in invalid_fragments):
        return False
    if url and sanitize_url_value(url).lower() in lowered:
        return False

    generic_titles = {
        "bilibili",
        "哔哩哔哩",
        "哔哩哔哩_bilibili",
        "bilibili 哔哩哔哩",
    }
    normalized = lowered.replace(" ", "").replace("-", "").replace("_", "")
    if normalized in {item.replace(" ", "").replace("-", "").replace("_", "") for item in generic_titles}:
        return False
    return True


def evaluate_domestic_candidate(raw_url: str, project_input: dict, lang: str, candidate_info: dict | None = None) -> dict:
    normalized_url = sanitize_url_value(raw_url)
    normalized_url, _fragment = urldefrag(normalized_url)
    candidate_info = candidate_info or {}

    source_type, base_score, source_reason = classify_domestic_source(normalized_url)
    manual_title = clean_text(candidate_info.get("manual_title") or "")
    manual_source = clean_text(candidate_info.get("manual_source") or "")
    manual_description = clean_text(candidate_info.get("manual_description") or "")
    manual_preview = build_manual_preview(candidate_info)
    is_bv_video = is_bilibili_video_url(normalized_url)

    result = {
        "title": manual_title or normalized_url,
        "url": normalized_url,
        "score": 0,
        "status": "低质量",
        "source_type": source_type,
        "source_label": domestic_source_label(source_type),
        "can_open": False,
        "stage_fit": "不适合当前阶段",
        "reason": source_reason,
        "preview": "",
        "matched_keywords": [],
        "user_title": manual_title,
        "verified_title": "",
        "verification_status": "未核验",
        "note_only": manual_preview,
        "user_source": manual_source,
    }

    if not is_valid_web_url(normalized_url):
        result["reason"] = "URL 不完整或格式不对"
        return result
    if source_type == "foreign":
        return result
    if any(normalized_url.lower().endswith(ext) for ext in NON_HTML_FILE_HINTS):
        result["reason"] = "不是 HTML 文档页"
        return result

    def finalize_unverified() -> dict:
        combined_note = f"{normalized_url} {manual_title} {manual_source} {manual_description}".lower()
        keywords = split_domestic_keywords(project_input["keywords"])
        matched_keywords = [token for token in keywords if token in combined_note]
        score = 60 + min(5, len(matched_keywords) * 2)

        province = clean_text(project_input.get("province") or "")
        if province and province in combined_note:
            score += 1

        stage_hints = {
            "beginner": ["零基础", "基础", "入门"],
            "intermediate": ["进阶", "提高", "强化"],
            "sprint": ["冲刺", "真题", "复习"],
        }
        stage_matches = [hint for hint in stage_hints.get(project_input.get("stage_key"), []) if hint in combined_note]
        if stage_matches:
            score += 1

        score = min(65, max(60, score))
        reason_bits = ["系统未能获取 B站真实标题，用户填写信息仅作备注，不能作为强推荐依据。"]
        reason_bits.append("该链接是 B站具体视频链接，但需要人工打开确认标题和内容。")
        if matched_keywords:
            reason_bits.append("用户备注命中关键词：" + "、".join(matched_keywords))
        if province and province in combined_note:
            reason_bits.append(f"用户备注提到省份：{province}")
        if stage_matches:
            reason_bits.append("用户备注提到阶段：" + "、".join(stage_matches))

        result.update(
            {
                "title": manual_title or normalized_url,
                "score": score,
                "status": "待人工确认",
                "source_type": "bilibili",
                "source_label": "B站视频",
                "can_open": "可能可用，需人工确认",
                "stage_fit": "需要结合真实标题人工确认",
                "reason": "；".join(reason_bits),
                "preview": "B站限制自动读取，未获取到可靠正文。",
                "matched_keywords": matched_keywords,
                "verified_title": "",
                "verification_status": "未核验真实标题",
            }
        )
        return result

    def finalize_verified(verified_title: str, reliable_preview: str) -> dict:
        title_for_score = clean_text(verified_title)
        if is_bv_video and not is_reliable_bilibili_title(title_for_score, normalized_url):
            return finalize_unverified()

        preview_for_score = clean_text(reliable_preview)
        score, status, reason, stage_fit = score_domestic_link(normalized_url, title_for_score, preview_for_score, project_input)
        matched_keywords = [
            token
            for token in split_domestic_keywords(project_input["keywords"])
            if token in f"{normalized_url} {title_for_score} {preview_for_score}".lower()
        ]

        mismatch = False
        if manual_title and manual_title.lower() != title_for_score.lower():
            mismatch = True
            reason += "；人工填写标题可能与真实视频标题不一致，请人工确认。"

        result.update(
            {
                "title": title_for_score,
                "score": score,
                "status": status,
                "source_type": "bilibili" if is_bv_video else source_type,
                "source_label": "B站视频" if is_bv_video else domestic_source_label(source_type),
                "can_open": "可能可用，需人工确认" if is_bv_video else True,
                "stage_fit": stage_fit,
                "reason": reason,
                "preview": preview_for_score if preview_for_score else ("B站限制自动读取，未获取到可靠正文。" if is_bv_video else ""),
                "matched_keywords": matched_keywords,
                "verified_title": title_for_score,
                "verification_status": "已核验真实标题，但与人工填写可能不一致" if mismatch else "已核验真实标题",
            }
        )
        return result

    if is_bv_video:
        try:
            page_title, content_preview = extract_page_preview(normalized_url, lang)
        except ValueError:
            return finalize_unverified()

        verified_title = clean_text(page_title)
        if not is_reliable_bilibili_title(verified_title, normalized_url):
            return finalize_unverified()

        reliable_preview = ""
        if content_preview and content_preview != "B站限制自动读取，未获取到可靠正文。" and not is_unreadable_text(content_preview):
            reliable_preview = clean_text(content_preview)[:MAX_PREVIEW_LENGTH]
        return finalize_verified(verified_title, reliable_preview)

    try:
        page_title, content_preview = extract_page_preview(normalized_url, lang)
    except ValueError:
        result["score"] = max(0, base_score - 30)
        result["status"] = "无法打开"
        result["reason"] = get_blocked_site_hint(lang)
        return result

    if is_unreadable_text(content_preview):
        content_preview = ""
    unusable, unusable_reason = is_bad_learning_page(page_title, content_preview, normalized_url)
    if unusable:
        result.update(
            {
                "title": clean_text(page_title) or normalized_url,
                "preview": manual_preview,
                "score": max(0, base_score // 2),
                "status": "低质量",
                "reason": unusable_reason,
                "verified_title": clean_text(page_title) or "",
                "verification_status": "已核验真实标题" if clean_text(page_title) else "未核验",
            }
        )
        return result
    return finalize_verified(page_title, content_preview)


def render_public_product_styles() -> None:
    st.markdown(
        """
        <style>
        .block-container {
            max-width: 1180px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }
        .product-hero {
            border: 1px solid rgba(120, 120, 120, 0.24);
            border-radius: 14px;
            padding: 1.35rem 1.45rem;
            margin-bottom: 1.2rem;
            background:
                linear-gradient(135deg, rgba(33, 150, 136, 0.14), rgba(255, 193, 7, 0.10)),
                linear-gradient(180deg, rgba(255, 255, 255, 0.05), rgba(255, 255, 255, 0.02));
        }
        .product-hero h1 {
            margin: 0 0 0.45rem 0;
            font-size: 2.15rem;
            line-height: 1.18;
            letter-spacing: 0;
        }
        .product-hero p {
            margin: 0;
            opacity: 0.82;
            font-size: 1.02rem;
            line-height: 1.65;
        }
        .result-panel {
            border: 1px solid rgba(120, 120, 120, 0.22);
            border-radius: 10px;
            padding: 1rem 1.1rem;
            margin: 0.65rem 0;
            background: rgba(255, 255, 255, 0.035);
        }
        .muted-small {
            opacity: 0.72;
            font-size: 0.92rem;
            line-height: 1.55;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def build_public_keywords(theme: str, province: str, subjects: list[str], stage: str) -> str:
    parts = [theme, province, stage, "政策", "备考计划"]
    parts.extend(subjects)
    return " ".join(clean_text(part) for part in parts if clean_text(part))


def build_public_learning_plan(project_input: dict, candidate_results: list[dict]) -> str:
    subjects = project_input.get("subjects") or ["英语", "高数"]
    province = project_input.get("province") or "本省"
    stage = project_input.get("stage_label") or "零基础"

    verified = [
        item for item in candidate_results
        if str(item.get("verification_status", "")).startswith("已核验") and item.get("score", 0) >= 45
    ]
    unverified = [
        item for item in candidate_results
        if "未核验" in str(item.get("verification_status", "")) and item.get("score", 0) >= 45
    ]

    subject_guides = {
        "英语": "先补词汇和语法，再做阅读、翻译和真题；每天固定背词和错题复盘。",
        "高数": "先补函数、极限、导数、积分这些基础模块，再进入例题和真题训练。",
        "语文": "先整理文学常识、阅读题型和作文模板，再做真题限时练习。",
        "专业课": "先确认目标院校考试大纲，再按章节做知识点清单和题型训练。",
    }
    subject_lines = "\n".join(
        f"- {subject}：{subject_guides.get(subject, '先确认考试大纲，再按章节学习和练题。')}"
        for subject in subjects
    )

    verified_lines = "\n".join(
        f"- {item.get('verified_title') or item.get('title')}：{item.get('url')}"
        for item in verified[:3]
    ) or "- 当前还没有已核验资料，先从下方搜索入口找官方政策和具体课程链接。"

    unverified_lines = "\n".join(
        f"- 待确认：{item.get('user_title') or item.get('url')}（{item.get('url')}）"
        for item in unverified[:3]
    ) or "- 暂无待确认视频。"

    return f"""### 你的专升本学习方案

**第一步：先核对官方政策**

- 先搜索并查看：`{province} 专升本 教育考试院`
- 再查看：`{province} 专升本 教育厅`
- 最后补充：招生政策、报名时间、考试科目、目标院校招生简章

**第二步：按阶段安排**

- 当前阶段：`{stage}`
- 零基础：先补基础，不急着刷难题
- 已学一点：按科目整理薄弱模块，开始小规模真题
- 冲刺：以真题、错题、模拟卷和政策节点为主

**第三步：科目路径**

{subject_lines}

**已核验资料**

{verified_lines}

**待确认视频**

{unverified_lines}

未核验 B站视频只能作为候选。打开确认真实标题、UP主和内容后，再决定是否加入主学习清单。

**4 周行动安排**

- 第 1 周：核对政策，确定考试科目和目标院校，补齐基础资料
- 第 2 周：按科目建立章节清单，每天完成一小节学习和练习
- 第 3 周：开始真题和错题整理，筛掉低质量视频和重复资料
- 第 4 周：做一轮模拟复盘，形成下一阶段学习计划

**今天先做**

- 打开省教育考试院或教育厅，确认最新政策
- 从 B站搜索入口找 2 到 3 个具体视频链接
- 把视频标题、UP主和简介粘贴回来评分
"""


def render_search_entries_block(search_entries: list[dict]) -> None:
    group_labels = {
        "official": "官方政策入口",
        "bilibili": "B站视频入口",
        "course": "课程平台入口",
        "auxiliary": "辅助资料入口",
    }
    for group in ["official", "bilibili", "course", "auxiliary"]:
        items = [item for item in search_entries if item.get("group") == group]
        if items:
            render_search_entry_group(group_labels[group], items)


def render_candidate_results_block(candidate_results: list[dict]) -> None:
    if not candidate_results:
        st.info("当前还没有经过评分的候选链接。先从搜索入口找资料，再把具体链接粘贴回来。")
        return

    for item in candidate_results:
        display_title = item.get("verified_title") or item.get("user_title") or item.get("title")
        st.markdown(f"**{display_title}**")
        st.write(f"来源类型：{item.get('source_label')}")
        st.write(f"核验状态：{item.get('verification_status')}")
        st.write(f"用户填写标题：{item.get('user_title') or '未填写'}")
        st.write(f"系统核验标题：{item.get('verified_title') or '未获取到'}")
        st.write(f"推荐分数：{item.get('score', 0)}")
        st.write(f"是否可打开：{candidate_open_text(item.get('can_open'))}")
        st.write(f"推荐理由：{item.get('reason')}")
        st.code(sanitize_url_value(item.get("url") or ""))
        if item.get("preview"):
            st.text_area(
                "资料说明",
                value=clean_text(item.get("preview") or "")[:MAX_PREVIEW_LENGTH],
                height=120,
                disabled=True,
                key=f"public_candidate_preview_{sanitize_url_value(item.get('url') or '')}",
            )
        st.divider()


def render_public_generator() -> None:
    with st.form("public_exam_plan_form"):
        left_col, right_col = st.columns([1, 1])
        with left_col:
            theme = st.text_input("你要考什么", value="专升本")
            province = st.text_input("省份", placeholder="例如：山东、河南、浙江")
            stage = st.selectbox("当前阶段", ["零基础", "已学一点", "冲刺"])
        with right_col:
            subjects = st.multiselect(
                "科目",
                ["英语", "高数", "语文", "专业课"],
                default=["英语", "高数"],
            )
            platform = st.selectbox("资料来源", ["综合", "官方政策", "B站", "中国大学MOOC", "学堂在线"])
            goal = st.text_area("学习目标", value="想知道怎么准备专升本", height=120)

        with st.expander("我已经找到一些资料链接", expanded=False):
            st.caption("候选链接一行一个；候选资料说明可按“链接 | 标题 | UP主/来源 | 简介/你看到的描述”填写。")
            candidate_links_raw = st.text_area(
                "候选链接",
                placeholder="https://www.bilibili.com/video/BVxxxx",
                height=90,
            )
            candidate_info_raw = st.text_area(
                "候选资料说明",
                placeholder="https://www.bilibili.com/video/BVxxxx | 山东专升本英语零基础课程 | B站UP主 | 适合零基础，讲英语基础和备考方法",
                height=120,
            )

        submitted = st.form_submit_button("生成我的专升本学习方案", type="primary")

    if not submitted:
        return

    if not clean_text(theme) or not clean_text(province) or not clean_text(goal) or not subjects:
        st.warning("请至少填写考试、省份、科目和学习目标。")
        return

    platform_keys = {
        "综合": "mixed",
        "官方政策": "policy",
        "B站": "bilibili",
        "中国大学MOOC": "mooc",
        "学堂在线": "xuetangx",
    }
    stage_keys = {"零基础": "beginner", "已学一点": "intermediate", "冲刺": "sprint"}
    keywords = build_public_keywords(theme, province, subjects, stage)
    project_input = {
        "topic": clean_text(theme),
        "platform_label": platform,
        "platform_key": platform_keys[platform],
        "keywords": keywords,
        "province": clean_text(province),
        "stage_label": stage,
        "stage_key": stage_keys[stage],
        "goal": clean_text(goal),
        "exam_mode": "专升本" in f"{theme} {keywords}".lower(),
        "subjects": subjects,
    }

    result = run_china_learning_coach(project_input, candidate_links_raw, candidate_info_raw, "zh")
    result["project_input"] = project_input
    result["learning_plan"] = build_public_learning_plan(project_input, result.get("candidate_results", []))
    st.session_state["public_exam_result"] = result


def render_public_result() -> None:
    result = st.session_state.get("public_exam_result")
    if not result:
        st.markdown(
            """
            <div class="result-panel">
                <div class="muted-small">生成后这里会出现：官方政策入口、候选视频评分、可复制学习方案和 AI 提示词。</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    messages = result.get("messages", [])
    for message in messages:
        st.warning(message)

    c1, c2, c3 = st.columns(3)
    c1.metric("候选链接", result.get("candidate_count", 0))
    c2.metric("可参考链接", result.get("usable_count", 0))
    c3.metric("官方链接", result.get("official_count", 0))

    st.subheader("你的学习方案")
    st.markdown(result.get("learning_plan") or "")

    with st.expander("搜索入口", expanded=True):
        render_search_entries_block(result.get("search_entries", []))

    with st.expander("候选链接评分结果", expanded=True):
        render_candidate_results_block(result.get("candidate_results", []))

    with st.expander("复制给任意 AI 的提示词", expanded=False):
        st.text_area(
            "AI 提示词",
            value=result.get("prompt", ""),
            height=360,
        )


def render_manual_tools() -> None:
    with st.expander("高级功能", expanded=False):
        st.subheader("手动添加资料")
        with st.form("public_manual_resource_form"):
            url = st.text_input("网址", key="public_manual_url")
            keywords = st.text_input("关键词", key="public_manual_keywords")
            note = st.text_area("备注", key="public_manual_note", height=90)
            submitted = st.form_submit_button("读取并保存到知识库")
        if submitted:
            if not is_valid_web_url(url):
                st.warning("请输入完整网址，例如 https://example.com")
            else:
                try:
                    title, preview = extract_page_preview(url, "zh")
                    db.add_resource(title, sanitize_url_value(url), keywords.strip(), preview, note.strip())
                    st.success("已保存到知识库。")
                except ValueError as exc:
                    st.error(str(exc))

        st.subheader("知识库")
        resources = db.fetch_resources()
        if not resources:
            st.info("当前还没有保存资料。")
            return

        for item in resources[:8]:
            st.markdown(f"**{item.get('title') or '未命名'}**")
            st.code(sanitize_url_value(item.get("url") or ""))
            preview = clean_text(item.get("content_preview") or "")
            if preview:
                st.caption(preview[:220])
            st.divider()


COLLEGE_SCENES = ["期末复习", "考证备考", "专升本", "考研", "技能学习", "论文作业"]
COLLEGE_PLATFORMS = ["综合", "官方政策", "B站", "中国大学MOOC", "学堂在线"]
COLLEGE_STAGE_KEYS = {"零基础": "beginner", "已学一点": "intermediate", "冲刺": "sprint"}
COLLEGE_PLATFORM_KEYS = {
    "综合": "mixed",
    "官方政策": "policy",
    "B站": "bilibili",
    "中国大学MOOC": "mooc",
    "学堂在线": "xuetangx",
}


def normalize_college_start_source(value: str) -> tuple[str, str]:
    source = clean_text(value)
    if not source:
        return "", ""
    if not re.match(r"^https?://", source, flags=re.I):
        if "." in source and " " not in source:
            source = "https://" + source.strip("/")
        else:
            return "", "起始网址或资料域名不是完整网址，已只用于生成搜索建议。"
    source = sanitize_url_value(source)
    source, _fragment = urldefrag(source)
    if not is_valid_web_url(source):
        return "", "起始网址或资料域名格式不正确，已只用于生成搜索建议。"
    return source, f"已把起始网址加入候选资料：{source}"


def is_policy_first_scene(scene: str, topic: str, keywords: str) -> bool:
    combined = f"{scene} {topic} {keywords}"
    return any(token in combined for token in ["专升本", "考研", "考证", "报名", "考试", "证书"])


def build_college_keywords(scene: str, topic: str, keywords: str, school_scope: str, stage: str) -> str:
    parts = [scene, topic, keywords, school_scope, stage]
    return " ".join(clean_text(part) for part in parts if clean_text(part))


def build_college_search_entries(project_input: dict) -> list[dict]:
    scene = project_input["scene_label"]
    topic = project_input["topic"]
    keywords = project_input["keywords"]
    school_scope = project_input.get("school_scope") or ""
    stage = project_input["stage_label"]
    platform_key = project_input["platform_key"]
    source_url = project_input.get("start_url") or ""
    source_domain = urlparse(source_url).netloc if source_url else ""
    prefix = f"{school_scope} " if school_scope else ""
    base_query = clean_text(f"{prefix}{topic} {keywords}")
    entries: list[dict] = []

    def add(group: str, label: str, query: str, reason: str, url: str | None = None) -> None:
        entries.append({
            "group": group,
            "label": label,
            "query": query,
            "url": url or build_baidu_search_url(query),
            "reason": reason,
        })

    if source_url:
        source_type, _score, source_reason = classify_domestic_source(source_url)
        group = "official" if source_type == "official" else "auxiliary"
        add(group, "打开你提供的起始资料", source_url, f"先核对你指定的资料来源。来源判断：{source_reason}", source_url)
        if source_domain:
            add(group, f"限定站内搜索：{source_domain}", f"site:{source_domain} {topic} {keywords}", "只在你提供的域名里找相关资料，减少无关结果。")

    if platform_key in {"policy", "mixed"} or project_input.get("policy_first"):
        add("official", f"官方资料：{base_query} 官方 通知", f"{base_query} 官方 通知", "优先找学校官网、教育考试院、教育厅、课程官网等正式来源。")
        add("official", f"学校/政策：{prefix}{topic} 教务处", clean_text(f"{prefix}{topic} 教务处"), "适合找期末安排、培养方案、考试通知和课程要求。")
        add("official", f"考试政策：{prefix}{topic} 教育考试院", clean_text(f"{prefix}{topic} 教育考试院"), "专升本、考研、考证等场景要先核对官方政策。")

    if platform_key in {"bilibili", "mixed"}:
        video_queries = [
            f"{base_query} {stage}",
            f"{topic} 入门 教程",
            f"{topic} 系统课",
            f"{topic} 复习 重点",
        ]
        if scene == "期末复习":
            video_queries.append(f"{topic} 期末 速成 重点")
        if scene == "技能学习":
            video_queries.append(f"{topic} 项目实战")
        for query in dict.fromkeys(clean_text(q) for q in video_queries if clean_text(q)):
            add(
                "bilibili",
                f"B站搜索：{query}",
                query,
                "先打开搜索结果，再把具体视频链接、标题、UP主和简介粘贴回来评分。",
                url=f"https://search.bilibili.com/all?keyword={quote_plus(query)}",
            )

    if platform_key in {"mooc", "xuetangx", "mixed"}:
        add("course", f"中国大学MOOC：{topic}", f"site:icourse163.org {topic} {keywords}", "优先找高校课程、章节目录和系统课。")
        add("course", f"学堂在线：{topic}", f"site:xuetangx.com {topic} {keywords}", "适合找系统课程和大学课程资源。")
        add("course", f"国家智慧教育平台：{topic}", f"site:smartedu.cn {topic} {keywords}", "适合找官方课程、教材配套和公共学习资源。")

    add("auxiliary", f"经验资料：{base_query} 经验", f"{base_query} 经验", "经验内容只能辅助判断，不能替代官方资料和课程内容。")
    return entries


def collect_college_candidate_urls(start_url: str, candidate_links_raw: str, candidate_info_raw: str) -> tuple[list[str], dict[str, dict]]:
    candidate_info_map = parse_candidate_info_lines(candidate_info_raw)
    urls: list[str] = []
    seen: set[str] = set()

    def add_url(url: str) -> None:
        clean_url = sanitize_url_value(url)
        clean_url, _fragment = urldefrag(clean_url)
        if not is_valid_web_url(clean_url) or clean_url in seen:
            return
        seen.add(clean_url)
        urls.append(clean_url)

    if start_url:
        add_url(start_url)
    for url in extract_candidate_urls(candidate_links_raw):
        add_url(url)
    for url in candidate_info_map:
        add_url(url)
    return urls, candidate_info_map


def format_college_materials(items: list[dict], verified: bool) -> str:
    if not items:
        return "暂无。"
    lines = []
    for index, item in enumerate(items[:6], start=1):
        title = item.get("verified_title") if verified else item.get("user_title")
        title = title or item.get("title") or item.get("url")
        lines.append(
            f"{index}. {title}\n"
            f"   URL：{item.get('url')}\n"
            f"   来源：{item.get('source_label')}；分数：{item.get('score', 0)}；状态：{item.get('verification_status')}\n"
            f"   理由：{item.get('reason')}"
        )
    return "\n".join(lines)


def build_college_learning_plan(project_input: dict, candidate_results: list[dict]) -> str:
    scene = project_input["scene_label"]
    topic = project_input["topic"]
    stage = project_input["stage_label"]
    deadline = project_input.get("deadline") or "未填写"
    school_scope = project_input.get("school_scope") or "未填写"
    goal = project_input["goal"]
    verified = [
        item for item in candidate_results
        if str(item.get("verification_status", "")).startswith("已核验") and item.get("score", 0) >= 45
    ]
    unverified = [
        item for item in candidate_results
        if "未核验" in str(item.get("verification_status", "")) and item.get("score", 0) >= 45
    ]

    scene_guides = {
        "期末复习": "先找课程大纲、老师课件、历年题和章节重点，再按章节复习和刷题。",
        "考证备考": "先核对官方报名条件、考试大纲和时间，再选择系统课程和题库。",
        "专升本": "先核对省教育考试院 / 教育厅政策，再看招生院校通知，视频和课程只作辅助。",
        "考研": "先确认目标院校招生简章、考试科目和参考书，再安排公共课与专业课。",
        "技能学习": "先找系统教程和项目案例，再用小项目检验是否真正学会。",
        "论文作业": "先确认老师要求和学校规范，再找教材、论文、案例和可引用来源。",
    }
    stage_guides = {
        "零基础": "先补概念和基础例题，不急着刷难题。",
        "已学一点": "先找薄弱章节，边学边做题或做小项目。",
        "冲刺": "优先真题、错题、重点清单和时间安排。",
    }

    return f"""### 学习分支和计划

**你的目标**

- 学习场景：{scene}
- 学习主题：{topic}
- 学校 / 省份 / 专业：{school_scope}
- 当前基础：{stage}
- 截止时间或考试时间：{deadline}
- 学习目标：{goal}

**资料整理顺序**

1. 官方/学校资料：先确认规则、范围、时间、考试或作业要求。
2. 系统课程资料：再找课程目录、章节讲解、教材配套资源。
3. 视频/经验资料：只作为辅助，B站未核验视频必须先人工确认标题和内容。
4. 练习/实践资料：最后安排题目、项目、复盘和输出成果。

**场景建议**

- {scene_guides.get(scene, "先确认学习要求，再筛选课程和练习资料。")}
- {stage_guides.get(stage, "按当前基础安排学习节奏。")}

**资料分支**

- 政策/要求分支：学校官网、教育考试院、教育厅、课程官网、老师通知。
- 基础知识分支：教材、MOOC、学堂在线、国家智慧教育平台。
- 视频课程分支：B站具体视频链接，未核验标题前只作为待确认候选。
- 练习任务分支：真题、章节练习、错题整理、小项目或作业输出。
- 复习分支：每周复盘资料质量，删掉低质量、重复和营销内容。

**已核验资料**

{format_college_materials(verified, True)}

**待确认资料**

{format_college_materials(unverified, False)}

**第一周建议**

- 第 1 天：先看官方/学校要求，整理必须完成的范围和截止时间。
- 第 2-3 天：按章节或模块建立学习清单，找 2 到 3 个高质量资料。
- 第 4-5 天：开始学习核心章节，每天输出一页重点和错题。
- 第 6 天：完成一组练习题、真题或小项目。
- 第 7 天：复盘哪些资料真正有用，把待确认资料筛掉一批。
"""


POLICY_DETAIL_SCENES = {"专升本", "考研", "考证备考"}


def parse_video_candidate_lines(raw: str) -> list[dict]:
    videos: list[dict] = []
    seen: set[str] = set()
    for line in (raw or "").splitlines():
        line = line.strip()
        if not line:
            continue
        parts = [part.strip() for part in line.split("|")]
        url = sanitize_url_value(parts[0] if parts else "")
        url, _fragment = urldefrag(url)
        if not is_valid_web_url(url) or url in seen:
            continue
        seen.add(url)
        videos.append({
            "url": url,
            "title": parts[1] if len(parts) > 1 else "",
            "creator": parts[2] if len(parts) > 2 else "",
            "views": parts[3] if len(parts) > 3 else "",
            "likes_or_favorites": parts[4] if len(parts) > 4 else "",
            "description": parts[5] if len(parts) > 5 else "",
        })
    return videos


def parse_chinese_count(value: str) -> float:
    text = clean_text(value).lower()
    match = re.search(r"(\d+(?:\.\d+)?)", text)
    if not match:
        return 0.0
    number = float(match.group(1))
    if "亿" in text:
        number *= 100000000
    elif "万" in text or "w" in text:
        number *= 10000
    return number


def score_video_recommendation(video: dict, project_input: dict) -> dict:
    url = video["url"]
    title = clean_text(video.get("title") or "")
    creator = clean_text(video.get("creator") or "")
    description = clean_text(video.get("description") or "")
    combined = f"{title} {creator} {description} {url}".lower()
    keywords = split_domestic_keywords(project_input.get("keywords") or "")
    matched_keywords = [token for token in keywords if token and token.lower() in combined]
    stage = project_input.get("stage_label") or ""
    scope = clean_text(project_input.get("school_scope") or "")
    is_bilibili_video = is_bilibili_video_url(url)

    score = 35
    reasons: list[str] = []
    risks: list[str] = []

    if is_bilibili_video:
        score += 18
        reasons.append("这是 B站具体视频链接")
    elif "bilibili.com" in urlparse(url).netloc.lower():
        score += 6
        risks.append("不是具体 BV 视频链接，可能只是搜索页或空间页")
    else:
        risks.append("不是 B站视频链接，视频推荐可信度较低")

    if matched_keywords:
        score += min(24, len(matched_keywords) * 6)
        reasons.append("匹配关键词：" + "、".join(matched_keywords[:5]))
    else:
        score -= 18
        risks.append("标题和简介与关键词匹配不足")

    if scope and scope in combined:
        score += 8
        reasons.append(f"包含地区/学校/专业信息：{scope}")

    stage_hints = {
        "零基础": ["零基础", "基础", "入门", "小白"],
        "已学一点": ["进阶", "强化", "提高", "系统"],
        "冲刺": ["冲刺", "真题", "押题", "模考", "复习"],
    }
    if any(hint in combined for hint in stage_hints.get(stage, [])):
        score += 10
        reasons.append(f"适合当前阶段：{stage}")

    good_signals = ["系统课", "真题", "基础", "复习计划", "课程", "例题", "章节", "全程班", "知识点"]
    found_good = [token for token in good_signals if token in combined]
    if found_good:
        score += min(14, len(found_good) * 3)
        reasons.append("有课程质量信号：" + "、".join(found_good[:4]))

    views = parse_chinese_count(video.get("views") or "")
    favorites = parse_chinese_count(video.get("likes_or_favorites") or "")
    popularity_bonus = 0
    if views >= 100000:
        popularity_bonus += 4
    elif views >= 10000:
        popularity_bonus += 2
    if favorites >= 10000:
        popularity_bonus += 5
    elif favorites >= 1000:
        popularity_bonus += 3
    elif favorites > 0:
        popularity_bonus += 1
    if popularity_bonus:
        score += min(8, popularity_bonus)
        reasons.append("播放/收藏数据有一定参考价值")

    bad_signals = ["广告", "引流", "加群", "私信", "卖课", "领取资料", "免费领", "标题党", "速成保过", "包过"]
    found_bad = [token for token in bad_signals if token in combined]
    if found_bad:
        score -= 24
        risks.append("存在广告或引流风险：" + "、".join(found_bad[:3]))

    if not title or not creator:
        score -= 12
        risks.append("视频标题或 UP主信息不完整")

    score = max(0, min(88, score))
    if score >= 80:
        advice = "建议先看"
        stage_fit = "适合当前阶段"
    elif score >= 65:
        advice = "建议后看"
        stage_fit = "基本适合，建议先看更官方或更系统的资料"
    elif score >= 45:
        advice = "仅作参考"
        stage_fit = "需要人工确认是否适合"
    else:
        advice = "待确认"
        stage_fit = "信息不足或匹配度低"

    if not reasons:
        reasons.append("信息不足，暂时不能强推荐")
    risks.append("该评分基于用户粘贴信息，仍需人工打开视频确认真实标题、UP主和内容")

    return {
        "url": url,
        "title": title or "未填写标题",
        "creator": creator or "未填写 UP主",
        "views": clean_text(video.get("views") or "未填写"),
        "likes_or_favorites": clean_text(video.get("likes_or_favorites") or "未填写"),
        "description": description or "未填写简介",
        "score": score,
        "reason": "；".join(reasons),
        "stage_fit": stage_fit,
        "advice": advice,
        "risk": "；".join(risks),
    }


def build_video_recommendations(video_info_raw: str, project_input: dict) -> list[dict]:
    videos = parse_video_candidate_lines(video_info_raw)
    results = [score_video_recommendation(video, project_input) for video in videos[:12]]
    return sorted(results, key=lambda item: (-item["score"], item["url"]))


def policy_details_enabled(project_input: dict) -> bool:
    return project_input.get("scene_label") in POLICY_DETAIL_SCENES


def build_policy_exam_details(project_input: dict) -> dict:
    if not policy_details_enabled(project_input):
        return {"enabled": False, "entries": [], "checklist": [], "note": "期末复习等非考试政策场景不显示政策核对模块。"}

    scene = project_input["scene_label"]
    topic = project_input["topic"]
    scope = clean_text(project_input.get("school_scope") or "")
    prefix = f"{scope} " if scope else ""
    queries = [
        ("国家教育部", "https://www.moe.gov.cn/", "核对国家层面的教育政策和通知。"),
        ("中国教育考试网", "https://www.neea.edu.cn/", "核对全国考试、证书考试、报名和成绩相关信息。"),
        (f"{scope or '省份'} 教育考试院", build_baidu_search_url(f"{prefix}{topic} 教育考试院"), "核对报名、考试时间、考试科目、成绩查询等官方信息。"),
        (f"{scope or '省份'} 教育厅", build_baidu_search_url(f"{prefix}{topic} 教育厅"), "核对省级政策、通知和解释文件。"),
        ("招生院校官网", build_baidu_search_url(f"{prefix}{topic} 招生简章 院校官网"), "核对招生简章、招生计划、专业要求和录取规则。"),
    ]
    checklist = ["报名时间", "考试时间", "报名条件", "考试科目", "考试大纲", "招生计划", "志愿填报", "准考证", "成绩查询", "录取规则"]
    return {
        "enabled": True,
        "scene": scene,
        "entries": [{"label": label, "url": url, "reason": reason} for label, url, reason in queries],
        "checklist": checklist,
        "note": "不要凭经验判断政策，以官方最新通知为准；如果没有粘贴官方链接，所有政策细节都标记为待核对。",
    }


def format_video_recommendations_for_prompt(video_recommendations: list[dict]) -> str:
    if not video_recommendations:
        return "暂无用户粘贴的视频 / UP主信息。"
    lines = []
    for index, item in enumerate(video_recommendations[:6], start=1):
        lines.append(
            f"{index}. {item['title']}（{item['creator']}）\n"
            f"   URL：{item['url']}\n"
            f"   分数：{item['score']}；建议：{item['advice']}；适合阶段：{item['stage_fit']}\n"
            f"   推荐理由：{item['reason']}\n"
            f"   风险提示：{item['risk']}"
        )
    return "\n".join(lines)


def format_policy_details_for_prompt(policy_details: dict) -> str:
    if not policy_details.get("enabled"):
        return "当前学习场景不需要政策与考试细节模块。"
    entries = "\n".join(
        f"- {item['label']}：{item['url']}；{item['reason']}"
        for item in policy_details.get("entries", [])
    )
    checklist = "、".join(policy_details.get("checklist", []))
    return f"""官方核对入口：
{entries}

考试细节待核对项：
{checklist}

提醒：{policy_details.get("note")}"""


def build_college_ai_prompt(
    project_input: dict,
    search_entries: list[dict],
    candidate_results: list[dict],
    video_recommendations: list[dict] | None = None,
    policy_details: dict | None = None,
) -> str:
    verified = [
        item for item in candidate_results
        if str(item.get("verification_status", "")).startswith("已核验") and item.get("score", 0) >= 45
    ]
    unverified = [
        item for item in candidate_results
        if "未核验" in str(item.get("verification_status", "")) and item.get("score", 0) >= 45
    ]
    video_recommendations = video_recommendations or []
    policy_details = policy_details or {"enabled": False}
    video_text = format_video_recommendations_for_prompt(video_recommendations)
    policy_text = format_policy_details_for_prompt(policy_details)
    search_text = "\n".join(
        f"- {item.get('label')}\n  URL：{item.get('url')}\n  说明：{item.get('reason')}"
        for item in search_entries[:12]
    )
    policy_note = "如果是专升本、考研、考证或其他考试场景，必须先核对官方政策、学校通知和考试大纲。"
    if project_input.get("scene_label") == "专升本":
        policy_note = "专升本必须先核对省教育考试院 / 教育厅政策，视频和课程只能作为学习辅助。"

    return f"""你是一个面向大学生的学习资料整合教练。请根据用户输入、搜索入口和候选资料，生成一份可执行的学习方案。

用户输入：
- 学习场景：{project_input["scene_label"]}
- 学习主题：{project_input["topic"]}
- 关键词：{project_input["keywords"]}
- 起始网址或资料域名：{project_input.get("start_source") or "未填写"}
- 学校 / 省份 / 专业：{project_input.get("school_scope") or "未填写"}
- 当前基础：{project_input["stage_label"]}
- 截止时间或考试时间：{project_input.get("deadline") or "未填写"}
- 学习目标：{project_input["goal"]}

已核验资料：
{format_college_materials(verified, True)}

待确认资料：
{format_college_materials(unverified, False)}

视频 / UP主推荐：
{video_text}

政策与考试细节：
{policy_text}

搜索入口建议：
{search_text}

请输出固定格式：
1. 资料优先级清单：官方/学校资料、课程资料、视频资料、辅助经验资料。
2. 推荐优先看的视频 / UP主，以及为什么推荐。
3. 哪些视频只作辅助，哪些必须先人工确认。
4. 政策与考试细节：当前地区必须核对哪些官方信息。
5. 学习分支：政策/要求、基础知识、章节重点、练习任务、实践任务。
6. 先学什么，后学什么。
7. 每周学习计划。
8. 每阶段重点。
9. 课后练习和复习任务。
10. 当前阶段注意事项。

重要规则：
- {policy_note}
- 未核验 B站视频只能放在“待确认视频”，不能当成强推荐。
- 视频播放量和收藏量只能作为辅助，不能替代“是否适合当前学习目标”的判断。
- 政策和考试细节必须以官方最新通知为准，不能编造近期政策。
- 不要编造资料标题、UP主、政策时间或学校通知。
- 不要把完整网页全文放进方案，只使用标题、链接、摘要和评分理由。
"""


def run_college_resource_coach(
    project_input: dict,
    candidate_links_raw: str,
    candidate_info_raw: str,
    video_info_raw: str = "",
) -> dict:
    messages: list[str] = []
    start_url, start_message = normalize_college_start_source(project_input.get("start_source") or "")
    if start_message:
        messages.append(start_message)
    project_input["start_url"] = start_url

    if project_input.get("policy_first"):
        messages.append("考试、考证或政策相关场景请先看官方/学校资料，视频和经验内容只作辅助。")

    search_entries = build_college_search_entries(project_input)
    candidate_urls, candidate_info_map = collect_college_candidate_urls(start_url, candidate_links_raw, candidate_info_raw)
    candidate_results = [
        evaluate_domestic_candidate(url, project_input, "zh", candidate_info_map.get(url, {}))
        for url in candidate_urls[:12]
    ]
    candidate_results = sorted(candidate_results, key=lambda item: (-item.get("score", 0), item.get("url", "")))
    video_recommendations = build_video_recommendations(video_info_raw, project_input)
    policy_details = build_policy_exam_details(project_input)

    if not candidate_urls:
        messages.append("未提供候选链接，系统仍然会生成学习方案提示词。")
    elif not any(item.get("score", 0) >= 45 for item in candidate_results):
        messages.append("当前候选资料质量较低，建议换一个起始网址，或补充更具体的官方资料、课程页、B站视频标题和简介。")

    return {
        "messages": messages,
        "search_entries": search_entries,
        "candidate_results": candidate_results,
        "candidate_count": len(candidate_urls),
        "usable_count": sum(1 for item in candidate_results if item.get("score", 0) >= 45),
        "official_count": sum(1 for item in candidate_results if item.get("source_type") == "official" and item.get("score", 0) >= 45),
        "learning_plan": build_college_learning_plan(project_input, candidate_results),
        "video_recommendations": video_recommendations,
        "policy_details": policy_details,
        "video_count": len(video_recommendations),
        "prompt": build_college_ai_prompt(project_input, search_entries, candidate_results, video_recommendations, policy_details),
    }


def render_college_generator() -> None:
    with st.form("college_resource_coach_form"):
        left_col, middle_col, right_col = st.columns(3)
        with left_col:
            scene = st.selectbox("学习场景", COLLEGE_SCENES, key="college_scene")
            topic = st.text_input("学习主题", placeholder="例如：高等数学期末复习、Python 入门、专升本英语", key="college_topic")
            keywords = st.text_input("关键词", placeholder="例如：英语 高数 政策 零基础", key="college_keywords")
        with middle_col:
            start_source = st.text_input("起始网址或资料域名", placeholder="例如：https://www.xxx.edu.cn 或 bilibili.com", key="college_start_source")
            school_scope = st.text_input("学校 / 省份 / 专业（选填）", placeholder="例如：山东、某某大学、计算机专业", key="college_school_scope")
            platform = st.selectbox("资料来源", COLLEGE_PLATFORMS, key="college_platform")
        with right_col:
            stage = st.selectbox("当前基础", list(COLLEGE_STAGE_KEYS.keys()), key="college_stage")
            deadline = st.text_input("截止时间或考试时间（选填）", placeholder="例如：两周后、2026年9月", key="college_deadline")
            goal = st.text_area("学习目标", placeholder="例如：想知道怎么准备、先学什么、找哪些资料、每周怎么安排", height=120, key="college_goal")

        with st.expander("我已经找到一些资料链接（可选）", expanded=False):
            st.caption("候选链接一行一个；资料说明可按“链接 | 标题 | UP主/来源 | 简介/你看到的描述”填写。人工说明只作为备注，B站视频仍需核验真实标题。")
            candidate_links_raw = st.text_area(
                "候选链接，一行一个",
                placeholder="https://www.bilibili.com/video/BVxxxx\nhttps://www.xxx.edu.cn/notice/xxx",
                height=90,
                key="college_candidate_links",
            )
            candidate_info_raw = st.text_area(
                "候选资料说明",
                placeholder="https://www.bilibili.com/video/BVxxxx | 高等数学零基础课程 | B站UP主 | 适合零基础，讲基础概念和例题",
                height=110,
                key="college_candidate_info",
            )
            video_info_raw = st.text_area(
                "粘贴候选视频 / UP主信息",
                placeholder="https://www.bilibili.com/video/BVxxxx | 山东专升本高数零基础 | 某某UP主 | 20万播放 | 1.2万收藏 | 系统讲基础和真题",
                height=120,
                key="college_video_info",
            )

        submitted = st.form_submit_button("开始整理资料并生成学习方案", type="primary")

    if not submitted:
        return

    if not clean_text(topic) or not clean_text(keywords) or not clean_text(goal):
        st.warning("请至少填写学习主题、关键词和学习目标。")
        return

    all_keywords = build_college_keywords(scene, topic, keywords, school_scope, stage)
    project_input = {
        "scene_label": scene,
        "topic": clean_text(topic),
        "platform_label": platform,
        "platform_key": COLLEGE_PLATFORM_KEYS[platform],
        "keywords": all_keywords,
        "start_source": clean_text(start_source),
        "school_scope": clean_text(school_scope),
        "province": clean_text(school_scope),
        "stage_label": stage,
        "stage_key": COLLEGE_STAGE_KEYS[stage],
        "deadline": clean_text(deadline),
        "goal": clean_text(goal),
        "exam_mode": "专升本" in f"{scene} {topic} {keywords}",
        "policy_first": is_policy_first_scene(scene, topic, keywords),
    }
    st.session_state["college_resource_coach_result"] = run_college_resource_coach(
        project_input,
        candidate_links_raw,
        candidate_info_raw,
        video_info_raw,
    )


def render_video_recommendations_block(video_recommendations: list[dict]) -> None:
    if not video_recommendations:
        st.info("当前还没有视频 / UP主推荐结果。你可以在上方折叠区粘贴 B站视频信息后再生成。")
        return

    for item in video_recommendations:
        st.markdown(f"**{item.get('title')}**")
        st.write(f"UP主名称：{item.get('creator')}")
        st.write(f"推荐分数：{item.get('score', 0)}")
        st.write(f"适合阶段：{item.get('stage_fit')}")
        st.write(f"建议：{item.get('advice')}")
        st.write(f"推荐理由：{item.get('reason')}")
        st.write(f"风险提示：{item.get('risk')}")
        st.write(f"播放量：{item.get('views')}；点赞/收藏：{item.get('likes_or_favorites')}")
        st.code(sanitize_url_value(item.get("url") or ""))
        if item.get("description"):
            st.caption(f"简介：{item.get('description')}")
        st.divider()


def render_policy_details_block(policy_details: dict) -> None:
    if not policy_details.get("enabled"):
        return

    st.markdown("**官方政策核对入口**")
    for item in policy_details.get("entries", []):
        label = escape(clean_text(item.get("label") or ""))
        url = escape(sanitize_url_value(item.get("url") or ""), quote=True)
        reason = escape(clean_text(item.get("reason") or ""))
        st.markdown(
            f"""
<div style="padding:0.72rem 0.9rem;border:1px solid rgba(49,51,63,0.18);border-radius:10px;margin:0.35rem 0 0.7rem 0;">
  <div><a href="{url}" target="_blank" rel="noreferrer noopener">{label}</a></div>
  <div style="font-size:0.9rem;opacity:0.8;margin-top:0.25rem;">{reason}</div>
</div>
""",
            unsafe_allow_html=True,
        )

    st.markdown("**考试细节待核对清单**")
    st.write("、".join(policy_details.get("checklist", [])))
    st.warning(policy_details.get("note", "政策和考试细节必须以官方最新通知为准。"))


def render_college_result() -> None:
    result = st.session_state.get("college_resource_coach_result")
    if not result:
        st.markdown(
            """
            <div class="result-panel">
                <div class="muted-small">生成后这里会出现：资料整理结果、学习分支和计划、可复制给任意 AI 的提示词。</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    st.subheader("1. 资料整理结果")
    for message in result.get("messages", []):
        st.info(message)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("候选资料", result.get("candidate_count", 0))
    c2.metric("可参考资料", result.get("usable_count", 0))
    c3.metric("官方/学校资料", result.get("official_count", 0))
    c4.metric("视频推荐", result.get("video_count", 0))

    with st.expander("国内搜索入口建议", expanded=True):
        render_search_entries_block(result.get("search_entries", []))

    with st.expander("候选链接评分结果", expanded=True):
        render_candidate_results_block(result.get("candidate_results", []))

    with st.expander("视频推荐结果", expanded=True):
        render_video_recommendations_block(result.get("video_recommendations", []))

    if result.get("policy_details", {}).get("enabled"):
        with st.expander("政策与考试细节", expanded=True):
            render_policy_details_block(result.get("policy_details", {}))

    st.subheader("2. 学习分支和计划")
    st.markdown(result.get("learning_plan") or "")

    st.subheader("3. 可复制的 AI 学习方案提示词")
    st.caption("复制到 ChatGPT、Claude、Gemini、DeepSeek、Kimi、通义或本地 Ollama 都可以。本网站不会自动调用 AI。")
    st.text_area("学习方案提示词", value=result.get("prompt", ""), height=420)


def main() -> None:
    db.init_db()
    st.set_page_config(page_title="大学生学习资料整合教练", page_icon="📚", layout="wide")
    render_public_product_styles()

    st.markdown(
        """
        <div class="product-hero">
            <h1>大学生学习资料整合教练</h1>
            <p>输入学习主题、关键词和起始资料来源，系统帮你整理官方资料、课程视频、经验资料和待确认链接，再生成学习分支、重点和计划。</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.subheader("使用顺序")
        st.write("1. 选择学习场景")
        st.write("2. 填学习主题、关键词和目标")
        st.write("3. 粘贴你找到的资料链接，可选")
        st.write("4. 生成资料整理和学习方案")
        st.caption("不接 AI API，不下载视频，不绕过登录限制，不做全网爬虫。")

    render_college_generator()
    render_college_result()
    render_manual_tools()


if __name__ == "__main__":
    main()
