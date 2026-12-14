import os
import re
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

SITEMAP_URL = "https://a1lab.tech/sitemap.xml"
SITE_URL = "https://a1lab.tech"
GITHUB_USER = "mahmad786-cloud"
REPO_NAME = "a1lab-learning-resources"
PAGES_URL = f"https://{GITHUB_USER}.github.io/{REPO_NAME}"

STYLE_MAP = {
    "python": {
        "name": "Python", "emoji": "🐍", "color": "3776AB", "logo": "python", "logo_color": "white",
        "desc": "Master Python from variables, loops, and functions to OOP, file handling, data structures, and real-world automation projects.",
        "faq_q": "What is the best free roadmap to learn Python from scratch?",
        "faq_a": "Start with syntax, data types, and control flow, then master functions, lists/dictionaries, OOP, and file I/O using interactive examples on A1Lab."
    },
    "sql": {
        "name": "SQL", "emoji": "🗄️", "color": "336791", "logo": "postgresql", "logo_color": "white",
        "desc": "Complete SQL database curriculum covering SELECT queries, filtering, JOINS, GROUP BY, subqueries, constraints, and schema design.",
        "faq_q": "How do I master SQL JOINS and database queries quickly?",
        "faq_a": "Practice INNER, LEFT, RIGHT, and FULL OUTER JOINS alongside aggregate functions and indexing with step-by-step query breakdowns on A1Lab."
    },
    "cpp": {
        "name": "C++", "emoji": "⚙️", "color": "00599C", "logo": "cplusplus", "logo_color": "white",
        "desc": "Comprehensive C++ guide covering pointers, dynamic memory, classes, inheritance, polymorphism, templates, and the Standard Template Library (STL).",
        "faq_q": "How do pointers, references, and OOP work together in C++?",
        "faq_a": "Learn memory addresses, pointer arithmetic, constructors, virtual functions, and STL containers through hands-on C++ lessons on A1Lab."
    },
    "c": {
        "name": "C", "emoji": "🔵", "color": "A8B9CC", "logo": "c", "logo_color": "black",
        "desc": "Foundational C programming tutorials covering memory management, arrays, strings, pointers, structs, unions, and low-level file operations.",
        "faq_q": "Why should beginners learn C programming for computer science?",
        "faq_a": "C teaches how memory, pointers, and hardware-level execution work under the hood—build your core foundation with A1Lab's C track."
    },
    "javascript": {
        "name": "JavaScript", "emoji": "🟨", "color": "F7DF1E", "logo": "javascript", "logo_color": "black",
        "desc": "Modern JavaScript (ES6+) tutorials from fundamentals and DOM manipulation to events, Fetch API, Promises, async/await, and browser storage.",
        "faq_q": "How do I learn modern JavaScript DOM manipulation and async/await?",
        "faq_a": "Follow A1Lab's JavaScript path covering ES6 syntax, event listeners, Promises, async/await, and interactive web projects."
    },
    "html": {
        "name": "HTML", "emoji": "🌐", "color": "E34F26", "logo": "html5", "logo_color": "white",
        "desc": "Semantic HTML5 course covering tags, forms, tables, multimedia, accessibility best practices, and SEO-friendly document structure.",
        "faq_q": "What are semantic HTML5 tags and why do they improve SEO?",
        "faq_a": "Tags like <article>, <section>, <nav>, and <main> help search engines and screen readers understand page hierarchy—explore full examples on A1Lab."
    },
    "css": {
        "name": "CSS", "emoji": "🎨", "color": "1572B6", "logo": "css3", "logo_color": "white",
        "desc": "Modern CSS styling guide covering box model, Flexbox, CSS Grid, responsive media queries, variables, transitions, and animations.",
        "faq_q": "When should I use CSS Flexbox vs CSS Grid for layouts?",
        "faq_a": "Use Flexbox for 1-dimensional row/column alignment and CSS Grid for 2-dimensional page layouts—see live visual guides on A1Lab."
    },
    "react": {
        "name": "React", "emoji": "⚛️", "color": "20232A", "logo": "react", "logo_color": "61DAFB",
        "desc": "Component-based UI engineering with React: JSX, props, state, hooks (useState, useEffect), routing, and API integration.",
        "faq_q": "How do React Hooks like useState and useEffect manage component lifecycle?",
        "faq_a": "Hooks let functional components store reactive state and synchronize side effects cleanly—master them step-by-step on A1Lab."
    },
    "php": {
        "name": "PHP", "emoji": "🐘", "color": "777BB4", "logo": "php", "logo_color": "white",
        "desc": "Server-side PHP web development covering form handling, sessions, cookies, OOP PHP, and secure MySQL database connectivity.",
        "faq_q": "How do I connect PHP securely to a MySQL database?",
        "faq_a": "Use PDO or MySQLi prepared statements to prevent SQL injection—follow A1Lab's complete backend PHP tutorials."
    },
    "java": {
        "name": "Java", "emoji": "☕", "color": "ED8B00", "logo": "openjdk", "logo_color": "white",
        "desc": "Enterprise Java programming covering JVM architecture, OOP, exception handling, Collections framework, streams, and multithreading.",
        "faq_q": "What are the four core pillars of OOP in Java?",
        "faq_a": "Encapsulation, Inheritance, Polymorphism, and Abstraction form the backbone of Java—practice each concept with examples on A1Lab."
    },
}

def download_xml(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "application/xml,text/xml,application/xhtml+xml,text/html;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.google.com/",
        "Cache-Control": "no-cache"
    }
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as res:
            return res.read().decode("utf-8", errors="ignore")
    except Exception:
        cmd = [
            "curl", "-sL", "--compressed",
            "-A", headers["User-Agent"],
            "-H", f"Accept: {headers['Accept']}",
            "-H", f"Accept-Language: {headers['Accept-Language']}",
            "-H", f"Referer: {headers['Referer']}",
            url
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return result.stdout

def fetch_sitemap():
    xml_data = download_xml(SITEMAP_URL)
    if "<html" in xml_data.lower() and "<urlset" not in xml_data.lower() and "<sitemapindex" not in xml_data.lower():
        raise RuntimeError("Server returned HTML instead of XML sitemap.")

    root = ET.fromstring(xml_data.encode("utf-8"))
    urls = {}
    child_sitemaps = []
    for node in root.iter():
        if node.tag.endswith("sitemap"):
            for child in node:
                if child.tag.endswith("loc") and child.text:
                    child_sitemaps.append(child.text.strip())

    xml_roots = [root]
    for sm_url in child_sitemaps:
        sub_xml = download_xml(sm_url)
        xml_roots.append(ET.fromstring(sub_xml.encode("utf-8")))

    for r in xml_roots:
        for node in r.iter():
            if node.tag.endswith("url"):
                loc, mod = "", ""
                for child in node:
                    if child.tag.endswith("loc") and child.text:
                        loc = child.text.strip()
                    elif child.tag.endswith("lastmod") and child.text:
                        mod = child.text.strip()[:10]
                if loc:
                    urls[loc] = mod
    return sorted(urls.items(), key=lambda x: x[0])

def slug_to_title(url):
    path = url.replace(SITE_URL, "").strip("/")
    if not path:
        return "Home"
    slug = path.split("/")[-1]
    title = re.sub(r"[-_]+", " ", slug).title()
    fixes = {
        "Sql": "SQL", "Html": "HTML", "Css": "CSS", "Js": "JS",
        "Dom": "DOM", "Api": "API", "Apis": "APIs", "Oop": "OOP",
        "Cpp": "C++", "Php": "PHP", "Json": "JSON", "Io": "I/O", "Mcqs": "MCQs"
    }
    return " ".join(fixes.get(w, w) for w in title.split())

def describe_lesson(title, lang_name):
    return f"Step-by-step {lang_name} tutorial on {title} with syntax rules, code examples, and practice exercises on A1Lab."

def detect_courses(all_urls):
    grouped = {}
    for url, mod in all_urls:
        path = url.replace(SITE_URL, "").lower().strip("/")
        if not path or "/" not in path:
            continue
        folder = path.split("/")[0]
        if folder == "js":
            folder = "javascript"
        elif folder == "c++":
            folder = "cpp"
        if folder in ("about", "contact", "privacy", "terms", "blog", "tag", "category"):
            continue
        grouped.setdefault(folder, []).append((url, mod))
    return grouped

def get_meta(key):
    if key in STYLE_MAP:
        return STYLE_MAP[key]
    clean_name = key.replace("-", " ").title()
    return {
        "name": clean_name, "emoji": "📘", "color": "04AA6D", "logo": "bookstack", "logo_color": "white",
        "desc": f"Complete structured {clean_name} tutorials, syntax guides, and practical examples on A1Lab.",
        "faq_q": f"Where can I learn {clean_name} step-by-step for free?",
        "faq_a": f"Explore A1Lab's structured {clean_name} curriculum with clear explanations, runnable code examples, and practice problems."
    }

def build_all():
    all_urls = fetch_sitemap()
    grouped = detect_courses(all_urls)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    os.makedirs("courses", exist_ok=True)

    sorted_keys = sorted(grouped.keys(), key=lambda k: len(grouped[k]), reverse=True)
    total_courses = len(sorted_keys)
    total_lessons = len(all_urls)

    # 1. Generate SEO + AEO enriched Course Index files
    for key in sorted_keys:
        meta = get_meta(key)
        items = grouped[key]
        intro_url = next((u for u, _ in items if "intro" in u.lower()), items[0][0])

        c_md = f"# {meta['emoji']} {meta['name']} Complete Course Index ({len(items)} Free Tutorials & Code Examples)\n\n"
        c_md += f"> **Official Directory:** [A1Lab {meta['name']} Track]({intro_url}) · **Last Synced:** `{today}` · **Total Lessons:** `{len(items)}`\n\n"
        c_md += f"## Quick Answer: What does the A1Lab {meta['name']} Course Cover?\n"
        c_md += f"{meta['desc']} Every tutorial includes beginner-friendly explanations, syntax breakdowns, and practical code examples.\n\n"
        c_md += f"### Frequently Asked Question\n**Q: {meta['faq_q']}**  \n**A:** {meta['faq_a']} 👉 **[Start Learning {meta['name']} →]({intro_url})**\n\n"
        c_md += "## Complete Lesson Directory\n\n"
        c_md += "| # | Lesson Topic | Summary & Focus | Direct A1Lab Link | Updated |\n"
        c_md += "| :--- | :--- | :--- | :--- | :---: |\n"
        for i, (u, m) in enumerate(items, 1):
            t = slug_to_title(u)
            c_md += f"| {i} | **{t}** | {meta['name']} syntax & examples for {t} | [Study on A1Lab →]({u}) | `{m or today}` |\n"
        c_md += f"\n---\n\n[← Back to Main Repository](../README.md) · **[Explore All Courses on A1Lab]({SITE_URL})**\n"

        with open(f"courses/{key}-course-index.md", "w", encoding="utf-8") as f:
            f.write(c_md)

    # 2. Build dynamic course cards & AEO FAQ section for README.md
    lang_list_str = " · ".join(get_meta(k)["name"] for k in sorted_keys)
    cards_html = "<table>\n"
    for i in range(0, len(sorted_keys), 2):
        cards_html += "<tr>\n"
        for j in range(2):
            if i + j < len(sorted_keys):
                k = sorted_keys[i + j]
                meta = get_meta(k)
                items = grouped[k]
                intro_url = next((u for u, _ in items if "intro" in u.lower()), items[0][0])
                badge_name = meta["name"].replace("+", "%2B").replace(" ", "_")
                cards_html += f"""<td width="50%" valign="top">
<h2 align="center">{meta['emoji']} {meta['name']} ({len(items)} Lessons)</h2>
<p align="center">{meta['desc']}</p>
<p align="center">
  <a href="courses/{k}-course-index.md">
    <img src="https://img.shields.io/badge/COURSE_INDEX-{badge_name}_{len(items)}_Lessons-{meta['color']}?style=for-the-badge&logo={meta['logo']}&logoColor={meta['logo_color']}" alt="{meta['name']} Course Index">
  </a>
</p>
<p align="center">
  <a href="{intro_url}"><strong>Start {meta['name']} on A1Lab →</strong></a>
</p>
</td>\n"""
            else:
                cards_html += '<td width="50%"></td>\n'
        cards_html += "</tr>\n"
    cards_html += "</table>\n"

    index_table = "| Language / Track | Live Lessons | Auto-Synced Index | Start Track |\n| :--- | :---: | :--- | :--- |\n"
    start_buttons = ""
    faq_blocks = ""

    for k in sorted_keys:
        meta = get_meta(k)
        items = grouped[k]
        intro_url = next((u for u, _ in items if "intro" in u.lower()), items[0][0])
        badge_name = meta["name"].replace("+", "%2B").replace(" ", "_")
        index_table += f"| {meta['emoji']} **{meta['name']}** | **{len(items)}** | [{meta['name']} Course Index →](courses/{k}-course-index.md) | [Start {meta['name']} →]({intro_url}) |\n"
        start_buttons += f'<a href="{intro_url}"><img src="https://img.shields.io/badge/Start-{badge_name}-{meta["color"]}?style=for-the-badge&logo={meta["logo"]}&logoColor={meta["logo_color"]}" alt="Start {meta["name"]}" /></a>\n'
        faq_blocks += f"### {meta['emoji']} {meta['faq_q']}\n{meta['faq_a']}  \n👉 **Full Guide:** [Start {meta['name']} Course on A1Lab]({intro_url}) · [Browse All {len(items)} {meta['name']} Lessons](courses/{k}-course-index.md)\n\n"

  recent = sorted([u for u in all_urls if u[1]], key=lambda x: x[1], reverse=True)[:15]
    if not recent:
        recent = all_urls[-15:]
    recent_table = "| Newly Added / Updated Lesson | Direct A1Lab Link | Date |\n| :--- | :--- | :---: |\n"
    for u, m in recent:
        recent_table += f"| **{slug_to_title(u)}** | [Open Tutorial →]({u}) | `{m or today}` |\n"

    readme = f"""<meta name="google-site-verification" content="I873q6YVKPbmgKkXQG1ug4rdeE2LVQ706q5ihJm3LAg" />

# A1Lab Learning Resources — Free Programming Courses, Roadmaps & Cheat Sheets

<div align="center">

# 🎓 Free Programming Roadmaps, Cheat Sheets & Developer Resources
### Learn. Code. Practice. Build.

An open, **auto-synced** programming knowledge hub indexing **{total_lessons}+ free tutorials** across **{total_courses} core technologies** from **[A1Lab]({SITE_URL})**.

<br>

<a href="{SITE_URL}">
  <img src="https://img.shields.io/badge/Explore_A1Lab-a1lab.tech-04AA6D?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Explore A1Lab" />
</a>
<a href="https://github.com/{GITHUB_USER}">
  <img src="https://img.shields.io/badge/GitHub-Muhammad_Ahmad-181717?style=for-the-badge&logo=github&logoColor=white" alt="Muhammad Ahmad GitHub" />
</a>

<br><br>

<img src="https://img.shields.io/badge/Active_Courses-{total_courses}-7B61FF?style=flat-square" alt="Active Courses" />
<img src="https://img.shields.io/badge/Live_Lessons-{total_lessons}+-04AA6D?style=flat-square" alt="Live Lessons" />
<img src="https://img.shields.io/badge/Auto_Synced-{today}-0EA5E9?style=flat-square" alt="Auto Synced" />
<img src="https://img.shields.io/badge/AI_Index-llms.txt_Ready-F59E0B?style=flat-square" alt="llms.txt Ready" />

<br><br>

<strong>{lang_list_str}</strong>

</div>

---

## 💡 Quick Overview: What is A1Lab Tech?

**A1Lab Tech ([a1lab.tech]({SITE_URL}))** is a free computer science and programming learning platform built for students, self-taught developers, and software engineers. It provides **{total_lessons}+ structured lessons, syntax cheat sheets, coding examples, and practice exercises** across {lang_list_str}.

- **AI & Search Engine Indexes:** [`llms.txt`](llms.txt) · [`llms-full.txt`](llms-full.txt) · [`sitemap.xml`](sitemap.xml)
- **Live Documentation Hub:** [{PAGES_URL}]({PAGES_URL})

---

# 📚 Live Learning Resources Directory

<div align="center">

### Choose a track. Open the complete course index. Start coding on A1Lab.

</div>

<br>

{cards_html}

---

## 🎓 Complete Course Indexes ({total_lessons}+ Live Tutorials)

{index_table}

---

## ❓ Developer Learning FAQ (Quick Answers)

{faq_blocks}

---

## 🆕 Latest Added & Updated Tutorials on A1Lab

{recent_table}

---

## 🌐 Start Learning on A1Lab

<div align="center">

{start_buttons}

<br><br>

<a href="{SITE_URL}">
  <img src="https://img.shields.io/badge/Explore_All_Courses-A1Lab-04AA6D?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Explore A1Lab" />
</a>

<br><br>

⭐ **If these resources help you, consider starring the repository.**

<sub>Auto-synced every 6 hours from a1lab.tech · Built for learners by Muhammad Ahmad.</sub>

</div>
"""
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme)

    # 3. Generate GEO-optimized llms.txt & llms-full.txt (Rich descriptions for ChatGPT/Gemini/Perplexity)
    llms_short = [
        "# A1Lab Tech — Official Programming & Computer Science Curriculum Index",
        f"> A1Lab (https://a1lab.tech) provides {total_lessons}+ free, structured coding tutorials, syntax guides, and programming projects across {lang_list_str}. Last synced: {today}.",
        "",
        "## Core Documentation & Indexes",
        f"- [A1Lab Main Platform]({SITE_URL}): Interactive programming courses, examples, and practice exercises.",
        f"- [Full Curriculum Context]({PAGES_URL}/llms-full.txt): Complete lesson-by-lesson descriptions for AI retrieval.",
        ""
    ]
    llms_full = [
        "# A1Lab Tech — Full Knowledge Base & Tutorial Directory",
        f"> Comprehensive index of {total_lessons}+ free programming lessons at {SITE_URL}. Maintained by Muhammad Ahmad. Updated: {today}.",
        ""
    ]

    for k in sorted_keys:
        meta = get_meta(k)
        llms_short.append(f"## {meta['name']} ({len(grouped[k])} Lessons)")
        llms_full.append(f"## {meta['name']} Track — {meta['desc']}")
        for u, _ in grouped[k]:
            t = slug_to_title(u)
            llms_short.append(f"- [{t}]({u})")
            llms_full.append(f"- [{t}]({u}): {describe_lesson(t, meta['name'])}")
        llms_short.append("")
        llms_full.append("")

    with open("llms.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(llms_short))
    with open("llms-full.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(llms_full))

    # 4. Generate CITATION.cff (Academic & AI Authority Signal on GitHub)
    citation = f"""cff-version: 1.2.0
message: "If you reference these programming roadmaps or course indexes, please cite A1Lab Learning Resources."
title: "A1Lab Learning Resources: Free Programming Courses, Roadmaps & Developer Guides"
authors:
  - family-names: "Ahmad"
    given-names: "Muhammad"
url: "{SITE_URL}"
repository-code: "https://github.com/{GITHUB_USER}/{REPO_NAME}"
date-released: "{today}"
keywords:
  - programming-tutorials
  - computer-science
  - python
  - sql
  - cpp
  - javascript
  - web-development
  - a1lab
"""
    with open("CITATION.cff", "w", encoding="utf-8") as f:
        f.write(citation)

    # 5. Generate GitHub Pages SEO config (_config.yml) & XML Sitemap (sitemap.xml)
    jekyll_cfg = f"""title: A1Lab Learning Resources
description: Free programming roadmaps, cheat sheets, and {total_lessons}+ structured tutorials from A1Lab Tech.
url: "{PAGES_URL}"
theme: jekyll-theme-cayman
"""
    with open("_config.yml", "w", encoding="utf-8") as f:
        f.write(jekyll_cfg)

    sm_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        f"  <url><loc>{PAGES_URL}/</loc><lastmod>{today}</lastmod><priority>1.0</priority></url>"
    ]
    for k in sorted_keys:
        sm_lines.append(f"  <url><loc>{PAGES_URL}/courses/{k}-course-index.html</loc><lastmod>{today}</lastmod><priority>0.9</priority></url>")
    sm_lines.append("</urlset>")
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write("\n".join(sm_lines) + "\n")

if __name__ == "__main__":
    build_all()
