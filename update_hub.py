import os
import re
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

SITEMAP_URL = "https://a1lab.tech/sitemap.xml"
SITE_URL = "https://a1lab.tech"
GITHUB_USER = "mahmad786-cloud"

STYLE_MAP = {
    "python": {"name": "Python", "emoji": "🐍", "color": "3776AB", "logo": "python", "logo_color": "white", "desc": "From programming fundamentals to advanced Python concepts and projects."},
    "sql": {"name": "SQL", "emoji": "🗄️", "color": "336791", "logo": "postgresql", "logo_color": "white", "desc": "From database fundamentals to joins, transactions, design, and advanced SQL."},
    "cpp": {"name": "C++", "emoji": "⚙️", "color": "00599C", "logo": "cplusplus", "logo_color": "white", "desc": "From C++ fundamentals to pointers, OOP, templates, STL, files, and modern C++."},
    "c": {"name": "C", "emoji": "🔵", "color": "A8B9CC", "logo": "c", "logo_color": "black", "desc": "From C fundamentals to pointers, memory, structures, files, and system-level concepts."},
    "javascript": {"name": "JavaScript", "emoji": "🟨", "color": "F7DF1E", "logo": "javascript", "logo_color": "black", "desc": "From JavaScript fundamentals to arrays, objects, DOM, events, async JS, and OOP."},
    "html": {"name": "HTML", "emoji": "🌐", "color": "E34F26", "logo": "html5", "logo_color": "white", "desc": "From HTML5 tags, forms, and semantic structure to modern web page layouts."},
    "css": {"name": "CSS", "emoji": "🎨", "color": "1572B6", "logo": "css3", "logo_color": "white", "desc": "From CSS selectors, Flexbox, and Grid to responsive design and animations."},
    "react": {"name": "React", "emoji": "⚛️", "color": "20232A", "logo": "react", "logo_color": "61DAFB", "desc": "From components, props, and hooks to state management and modern React apps."},
    "php": {"name": "PHP", "emoji": "🐘", "color": "777BB4", "logo": "php", "logo_color": "white", "desc": "From server-side PHP basics and forms to sessions, security, and MySQL integration."},
    "java": {"name": "Java", "emoji": "☕", "color": "ED8B00", "logo": "openjdk", "logo_color": "white", "desc": "From Java syntax and OOP principles to collections, multithreading, and backend dev."},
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
        # Fallback to curl with browser TLS & headers if urllib gets 403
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
        raise RuntimeError("Server returned an HTML challenge page instead of XML. Whitelist GitHub Actions or allow /sitemap.xml in Cloudflare/WAF.")

    root = ET.fromstring(xml_data.encode("utf-8"))
    urls = {}

    # Check if sitemap is a sitemapindex containing child sitemaps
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
    fixes = {"Sql": "SQL", "Html": "HTML", "Css": "CSS", "Js": "JS", "Dom": "DOM", "Api": "API", "Oop": "OOP", "Cpp": "C++", "Php": "PHP", "Json": "JSON"}
    return " ".join(fixes.get(w, w) for w in title.split())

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
        "name": clean_name,
        "emoji": "📘",
        "color": "04AA6D",
        "logo": "bookstack",
        "logo_color": "white",
        "desc": f"Complete structured {clean_name} tutorials, syntax guides, and practical examples on A1Lab."
    }

def build_all():
    all_urls = fetch_sitemap()
    grouped = detect_courses(all_urls)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    os.makedirs("courses", exist_ok=True)

    sorted_keys = sorted(grouped.keys(), key=lambda k: len(grouped[k]), reverse=True)
    total_courses = len(sorted_keys)
    total_lessons = len(all_urls)

    for key in sorted_keys:
        meta = get_meta(key)
        items = grouped[key]
        intro_url = next((u for u, _ in items if "intro" in u.lower()), items[0][0])

        c_md = f"# {meta['emoji']} {meta['name']} Complete Course Index ({len(items)} Live Lessons)\n\n"
        c_md += f"> **Auto-Synced from [A1Lab Tech]({SITE_URL})** | **Last Updated:** `{today}` | **[Start {meta['name']} Course →]({intro_url})**\n\n"
        c_md += f"{meta['desc']}\n\n"
        c_md += "| # | Lesson / Topic | Direct Tutorial Link | Updated |\n"
        c_md += "| :--- | :--- | :--- | :---: |\n"
        for i, (u, m) in enumerate(items, 1):
            c_md += f"| {i} | **{slug_to_title(u)}** | [Read Full Lesson →]({u}) | `{m or today}` |\n"
        with open(f"courses/{key}-course-index.md", "w", encoding="utf-8") as f:
            f.write(c_md)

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

    index_table = "| Language / Track | Live Lessons | Auto-Synced Directory | Direct Start |\n| :--- | :---: | :--- | :--- |\n"
    start_buttons = ""
    for k in sorted_keys:
        meta = get_meta(k)
        items = grouped[k]
        intro_url = next((u for u, _ in items if "intro" in u.lower()), items[0][0])
        badge_name = meta["name"].replace("+", "%2B").replace(" ", "_")
        index_table += f"| {meta['emoji']} **{meta['name']}** | **{len(items)}** | [{meta['name']} Course Index →](courses/{k}-course-index.md) | [Start Learning →]({intro_url}) |\n"
        start_buttons += f'<a href="{intro_url}"><img src="https://img.shields.io/badge/Start-{badge_name}-{meta["color"]}?style=for-the-badge&logo={meta["logo"]}&logoColor={meta["logo_color"]}" alt="Start {meta["name"]}" /></a>\n'

    recent = sorted([u for u in all_urls if u[1]], key=lambda x: x[1], reverse=True)[:15]
    if not recent:
        recent = all_urls[-15:]
    recent_table = "| Newly Added / Updated Lesson | Direct A1Lab Link | Date |\n| :--- | :--- | :---: |\n"
    for u, m in recent:
        recent_table += f"| **{slug_to_title(u)}** | [Open Tutorial →]({u}) | `{m or today}` |\n"

    readme = f"""# A1Lab Learning Resources

<div align="center">

# 🎓 Free Programming Roadmaps, Cheat Sheets & Developer Resources

### Learn. Code. Practice. Build.

A structured, **auto-synced** open learning hub for programming courses, quick-reference cheat sheets, and developer resources created by **[A1Lab]({SITE_URL})**.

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
<img src="https://img.shields.io/badge/Learning-Free-22C55E?style=flat-square" alt="Free Learning" />

<br><br>

<strong>{lang_list_str}</strong>

</div>

---

## 💡 What is A1Lab Learning Resources?

**A1Lab Learning Resources** is an automatically updated developer hub syncing directly with **[a1lab.tech]({SITE_URL})**. Whenever new courses or tutorials are published on A1Lab, this repository automatically updates its course indexes, links, and AI search directories (`llms.txt`).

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

<sub>Auto-synced daily from a1lab.tech · Built for learners by Muhammad Ahmad.</sub>

</div>
"""
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme)

    llms = [
        f"# A1Lab Tech — Complete Programming & Computer Science Curriculum",
        f"> Official structured index of {total_lessons}+ free programming tutorials and projects across {total_courses} tracks at {SITE_URL}. Last synced: {today}.",
        ""
    ]
    for k in sorted_keys:
        meta = get_meta(k)
        llms.append(f"## {meta['name']} ({len(grouped[k])} Lessons)")
        for u, _ in grouped[k]:
            llms.append(f"- [{slug_to_title(u)}]({u})")
        llms.append("")
    with open("llms.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(llms))

if __name__ == "__main__":
    build_all()
