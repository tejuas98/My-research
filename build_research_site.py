import os
import re

def md_to_html(text):
    if not text:
        return ""
    # Bold: **text** -> <strong class="font-semibold text-gray-900">text</strong>
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong class="font-semibold text-gray-900">\1</strong>', text)
    # Inline code: `code` -> <code class="font-mono text-xs bg-gray-200 px-1 py-0.5 rounded">code</code>
    text = re.sub(r'`(.+?)`', r'<code class="font-mono text-xs bg-gray-200 px-1 py-0.5 rounded">\1</code>', text)
    # Links: ++[text](url)++ or [text](url) -> <a href="url" class="text-blue-600 hover:underline" target="_blank">text</a>
    text = re.sub(r'\+\+\[(.+?)\]\((.+?)\)\+\+', r'<a href="\2" class="text-blue-600 hover:underline" target="_blank">\1</a>', text)
    text = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2" class="text-blue-600 hover:underline" target="_blank">\1</a>', text)
    return text

def markdown_to_html(md_text):
    html_lines = []
    lines = md_text.split('\n')
    in_code = False
    in_list = False
    in_p = False
    code_content = []

    for line in lines:
        stripped = line.strip()

        # Handle Code Blocks
        if stripped.startswith('```'):
            if in_code:
                in_code = False
                code_text = '\n'.join(code_content)
                code_text = code_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                html_lines.append(f'<pre class="font-mono text-[13px] bg-[#F3F2EA] border border-[#E0DFD5] p-5 my-6 overflow-x-auto rounded"><code>{code_text}</code></pre>')
                code_content = []
            else:
                in_code = True
            continue

        if in_code:
            code_content.append(line)
            continue

        # Handle horizontal divider
        if stripped == '---':
            if in_list:
                html_lines.append('</ul>')
                in_list = False
            if in_p:
                html_lines.append('</p>')
                in_p = False
            html_lines.append('<hr class="my-10 border-[#E0DFD5]"/>')
            continue

        # Handle Headings
        if stripped.startswith('# '):
            if in_list: html_lines.append('</ul>'); in_list = False
            if in_p: html_lines.append('</p>'); in_p = False
            title = stripped[2:]
            html_lines.append(f'<h1 class="text-3xl sm:text-4xl font-bold text-gray-900 mb-4 font-serif mt-12">{title}</h1>')
            continue
        elif stripped.startswith('## '):
            if in_list: html_lines.append('</ul>'); in_list = False
            if in_p: html_lines.append('</p>'); in_p = False
            title = stripped[3:]
            html_lines.append(f'<h2 class="text-2xl font-bold text-gray-900 mt-10 mb-5 border-b border-[#E0DFD5] pb-2 font-serif">{title}</h2>')
            continue
        elif stripped.startswith('### '):
            if in_list: html_lines.append('</ul>'); in_list = False
            if in_p: html_lines.append('</p>'); in_p = False
            title = stripped[4:]
            html_lines.append(f'<h3 class="text-xl font-bold text-gray-900 mt-6 mb-3 font-serif">{title}</h3>')
            continue

        # Handle List Items
        is_bullet = stripped.startswith('- ') or stripped.startswith('* ')
        is_numbered = re.match(r'^\d+\.\s', stripped)

        if is_bullet or is_numbered:
            if in_p:
                html_lines.append('</p>')
                in_p = False
            if not in_list:
                list_class = "list-decimal pl-6 my-4 space-y-2.5 text-gray-700" if is_numbered else "list-disc pl-6 my-4 space-y-2.5 text-gray-700"
                html_lines.append(f'<ul class="{list_class}">')
                in_list = True
            
            content = stripped[2:] if is_bullet else re.sub(r'^\d+\.\s', '', stripped)
            content = md_to_html(content)
            html_lines.append(f'<li>{content}</li>')
            continue

        # Empty line closes lists and paragraphs
        if not stripped:
            if in_list:
                html_lines.append('</ul>')
                in_list = False
            if in_p:
                html_lines.append('</p>')
                in_p = False
            continue

        # Standard Paragraph
        if in_list:
            html_lines.append('</ul>')
            in_list = False

        formatted_line = md_to_html(line)
        if not in_p:
            html_lines.append(f'<p class="text-[16px] leading-relaxed text-gray-700 mb-6">{formatted_line}')
            in_p = True
        else:
            html_lines.append(' ' + formatted_line)

    if in_list: html_lines.append('</ul>')
    if in_p: html_lines.append('</p>')

    return '\n'.join(html_lines)

def build_homepage():
    html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8"/>
    <meta name="viewport" content="width=device-width, initial-scale=1"/>
    <title>My Research</title>
    <link rel="stylesheet" href="styles.css"/>
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    fontFamily: {
                        sans: ['"Inter"', 'sans-serif'],
                        mono: ['"Space Mono"', 'monospace'],
                        serif: ['"Playfair Display"', 'serif'],
                    }
                }
            }
        }
    </script>
</head>
<body class="antialiased min-h-screen pb-24">
    <div class="max-w-[850px] mx-auto px-6 pt-16">
        
        <!-- Header -->
        <header class="mb-16">
            <h1 class="text-4xl sm:text-5xl font-bold text-black mb-4 tracking-tight">My Research</h1>
            <p class="text-xl text-gray-700 leading-relaxed font-serif mb-6">
                A public archive of my research notes, guides, experiments, paper summaries, visual explanations, and original writing.
            </p>
            <div class="text-[14px] text-gray-500 border-l-2 border-[#E0DFD5] pl-4 py-1.5 italic mb-8">
                This is a personal research archive. Some pages are original work, some are notes or summaries of public research, and sources should be credited wherever used.
            </div>
        </header>

        <!-- Main Content Grid -->
        <main class="space-y-12">
            
            <!-- Section A: Research Guides -->
            <section class="border-t border-[#E0DFD5] pt-8">
                <h2 class="text-2xl font-bold text-gray-900 mb-6 font-serif">Research Guides</h2>
                <div class="space-y-6">
                    <div class="py-4 group">
                        <div class="flex justify-between items-start mb-2">
                            <h3 class="font-bold text-gray-900 font-serif text-[22px] leading-tight">
                                <a href="guides/micro-tool-ai-workflows.html" class="hover:text-blue-600 transition-colors">Micro-Tool AI Workflows</a>
                            </h3>
                            <a href="guides/micro-tool-ai-workflows.html" class="text-sm text-gray-500 group-hover:text-black transition-colors flex items-center gap-1 shrink-0 no-underline font-medium">
                                Read guide
                                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path></svg>
                            </a>
                        </div>
                        <p class="text-[15px] text-gray-600 mb-3 leading-relaxed pr-12">
                            A practical guide to building, validating, optimizing, and deploying SEO-focused utility websites and micro-tools with AI assistance.
                        </p>
                        <div class="flex gap-3 text-xs font-mono">
                            <span class="px-2 py-0.5 bg-blue-50 text-blue-800 border border-blue-200">Research Guide</span>
                            <span class="px-2 py-0.5 bg-green-50 text-green-800 border border-green-200">Published</span>
                        </div>
                    </div>
                </div>
            </section>

            <!-- Section B: Publications / Papers -->
            <section class="border-t border-[#E0DFD5] pt-8">
                <h2 class="text-2xl font-bold text-gray-900 mb-4 font-serif">Publications & Papers</h2>
                <div class="bg-gray-50 p-6 border border-[#E0DFD5] text-sm text-gray-500 italic font-serif">
                    Publications will be added here as they are written or released.
                </div>
            </section>

            <!-- Section C: Experiments & Diagrams -->
            <section class="border-t border-[#E0DFD5] pt-8">
                <h2 class="text-2xl font-bold text-gray-900 mb-4 font-serif">Experiments & System Diagrams</h2>
                <div class="bg-gray-50 p-6 border border-[#E0DFD5] text-sm text-gray-500 italic font-serif">
                    Paper summaries, reading notes, AI/ML experiments, and system diagrams will be added here over time.
                </div>
            </section>

            <!-- Section D: Changelog -->
            <section class="border-t border-[#E0DFD5] pt-8">
                <h2 class="text-2xl font-bold text-gray-900 mb-6 font-serif">Changelog</h2>
                <div class="space-y-4 font-sans text-sm text-gray-700">
                    <div class="flex gap-4">
                        <span class="font-mono text-gray-400 shrink-0">2026-06-17</span>
                        <div>
                            <strong class="font-semibold text-gray-900">Initial Release:</strong> Launched the research website and published the first guide: <a href="guides/micro-tool-ai-workflows.html" class="text-blue-600 hover:underline">Micro-Tool AI Workflows</a>.
                        </div>
                    </div>
                </div>
            </section>

        </main>
        
        <!-- Footer -->
        <footer class="mt-24 pt-8 border-t border-[#E0DFD5] text-xs text-gray-400 font-mono flex justify-between items-center">
            <span>Created by Tejas Jaware</span>
            <span>Personal Research Archive</span>
        </footer>

    </div>
</body>
</html>
"""
    with open("index.html", "w", encoding='utf-8') as f:
        f.write(html)

def build_guide_page():
    md_path = "/Users/toru/Downloads/youtube_video_useful_guide.md"
    if not os.path.exists(md_path):
        print(f"Error: {md_path} does not exist.")
        return

    with open(md_path, 'r', encoding='utf-8') as f:
        md_content = f.read()

    body_html = markdown_to_html(md_content)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8"/>
    <meta name="viewport" content="width=device-width, initial-scale=1"/>
    <title>Micro-Tool AI Workflows — My Research</title>
    <link rel="stylesheet" href="../styles.css"/>
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {{
            theme: {{
                extend: {{
                    fontFamily: {{
                        sans: ['"Inter"', 'sans-serif'],
                        mono: ['"Space Mono"', 'monospace'],
                        serif: ['"Playfair Display"', 'serif'],
                    }}
                }}
            }}
        }}
    </script>
</head>
<body class="antialiased min-h-screen pb-24">
    <div class="max-w-[800px] mx-auto px-6 pt-16">
        
        <!-- Back Link -->
        <a href="../index.html" class="inline-flex mb-8 items-center gap-2 text-sm text-gray-500 hover:text-black transition-colors group no-underline font-medium">
            <svg class="w-4 h-4 group-hover:-translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"></path></svg>
            Back to Research Home
        </a>
        
        <!-- Main Content -->
        <main class="prose prose-gray max-w-none">
            {body_html}
        </main>

        <!-- Prev/Next Navigation Placer -->
        <div class="flex justify-between items-center mt-16 pt-8 border-t border-[#E0DFD5]">
            <div></div>
            <div></div>
        </div>

    </div>
</body>
</html>
"""
    os.makedirs("guides", exist_ok=True)
    with open("guides/micro-tool-ai-workflows.html", "w", encoding='utf-8') as f:
        f.write(html)

def main():
    build_homepage()
    print("Homepage (index.html) generated.")
    build_guide_page()
    print("Guide page (guides/micro-tool-ai-workflows.html) generated.")

if __name__ == "__main__":
    main()
