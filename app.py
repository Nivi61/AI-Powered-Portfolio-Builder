from flask import Flask, render_template, request, jsonify
from groq import Groq
import json

app = Flask(__name__)

GROQ_API_KEY = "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"

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/builder')
def builder():
    return render_template('builder.html')

@app.route('/generate', methods=['POST'])
def generate():
    try:
        print("\n========== GENERATE REQUEST ==========")

        data = request.get_json(force=True, silent=True)
        if not data:
            print("ERROR: Could not parse JSON")
            return jsonify({'error': 'Could not parse request data'}), 400

        user_data = data.get('userData', {})
        if not user_data:
            print("ERROR: No userData in request")
            return jsonify({'error': 'No user data received'}), 400

        print(f"Generating for: {user_data.get('name')} | {user_data.get('title')}")

        name       = user_data.get('name', 'Professional') or 'Professional'
        title      = user_data.get('title', 'Developer') or 'Developer'
        bio        = user_data.get('bio', 'A passionate professional.') or 'A passionate professional.'
        email      = user_data.get('email', '') or ''
        phone      = user_data.get('phone', '') or ''
        location   = user_data.get('location', '') or ''
        github     = user_data.get('github', '') or ''
        linkedin   = user_data.get('linkedin', '') or ''
        photo      = user_data.get('photo', '') or ''
        skills     = user_data.get('skills', []) or []
        experience = user_data.get('experience', []) or []
        education  = user_data.get('education', []) or []
        projects   = user_data.get('projects', []) or []

        print(f"Name: {name}")
        print(f"Skills count: {len(skills)}")
        print(f"Photo: {'YES' if photo else 'NO'}")

        # Build avatar HTML — embed photo directly so it works in downloaded file
        if photo:
            avatar_html = f'<img src="{photo}" alt="{name}" style="width:120px;height:120px;border-radius:50%;object-fit:cover;border:3px solid #2563eb;display:block;">'
        else:
            initials = ''.join([w[0].upper() for w in name.split()[:2]]) if name else 'P'
            avatar_html = f'<div style="width:120px;height:120px;border-radius:50%;background:#111111;border:3px solid #2563eb;display:flex;align-items:center;justify-content:center;font-size:2.5rem;font-weight:700;color:#2563eb;font-family:Syne,sans-serif;">{initials}</div>'

        # Format data cleanly
        skills_str = ', '.join(skills) if skills else 'Not provided'

        exp_str = ''
        for e in experience:
            exp_str += f"\n  - {e.get('role','')} at {e.get('company','')} ({e.get('start','')} to {e.get('end','')}): {e.get('description','')}"
        if not exp_str:
            exp_str = ' Not provided'

        edu_str = ''
        for e in education:
            edu_str += f"\n  - {e.get('degree','')} in {e.get('field','')} from {e.get('school','')} ({e.get('end','')})"
        if not edu_str:
            edu_str = ' Not provided'

        proj_str = ''
        for p in projects:
            proj_str += f"\n  - {p.get('name','')}: {p.get('desc','')} | Tech: {p.get('tech','')} | Live: {p.get('link','')} | GitHub: {p.get('github','')}"
        if not proj_str:
            proj_str = ' Not provided'

        prompt = (
            "You are a senior frontend developer. Build a clean, professional, single-file HTML portfolio website.\n\n"

            "=== PERSON DATA ===\n"
            f"Name: {name}\n"
            f"Role: {title}\n"
            f"Bio: {bio}\n"
            f"Email: {email}\n"
            f"Phone: {phone}\n"
            f"Location: {location}\n"
            f"GitHub: {github}\n"
            f"LinkedIn: {linkedin}\n"
            f"Skills: {skills_str}\n"
            f"Experience: {exp_str}\n"
            f"Education: {edu_str}\n"
            f"Projects: {proj_str}\n\n"

            "=== AVATAR HTML (paste this exactly where the profile photo goes) ===\n"
            f"AVATAR_PLACEHOLDER = {avatar_html}\n\n"

            "=== COLOR RULES — ONLY THESE COLORS ===\n"
            "Background: #0a0a0a\n"
            "Cards: #111111\n"
            "Borders: #1f1f1f\n"
            "Primary text: #ffffff\n"
            "Muted text: #6b7280\n"
            "Accent blue: #2563eb\n"
            "Use NO other colors. No purple, pink, cyan, rainbow.\n\n"

            "=== PAGE STRUCTURE (top to bottom, no zigzag) ===\n"
            "1. Fixed Navbar\n"
            "2. Hero Section\n"
            "3. About Section\n"
            "4. Education Section\n"
            "5. Skills Section\n"
            "6. Experience Section\n"
            "7. Projects Section\n"
            "8. Contact Section\n"
            "9. Footer\n\n"

            "=== NAVBAR ===\n"
            "- Fixed top, background #0a0a0a, border-bottom 1px solid #1f1f1f\n"
            f"- Left: {name} in white font-weight 600\n"
            "- Right: About, Education, Skills, Experience, Projects, Contact links\n"
            "- Link color #6b7280, hover #ffffff\n"
            "- Active link color #2563eb\n"
            "- Mobile hamburger menu\n\n"

            "=== HERO SECTION ===\n"
            "- Full viewport height, flex column centered\n"
            "- Background #0a0a0a\n"
            "- IMPORTANT: paste the AVATAR_PLACEHOLDER html exactly here for the profile photo\n"
            f"- Name: {name} in white, font-size clamp(2.5rem,6vw,4.5rem), font-weight 700, Syne font\n"
            f"- Role: {title} in #2563eb, font-size 1.2rem\n"
            f"- Bio: {bio} in #6b7280, max-width 560px, centered\n"
            "- Two buttons: View GitHub (#2563eb bg) and LinkedIn (transparent border #2563eb)\n"
            f"- GitHub button href: {github} target _blank\n"
            f"- LinkedIn button href: {linkedin} target _blank\n"
            "- Fade in animation on load\n\n"

            "=== ABOUT SECTION ===\n"
            "- id='about', padding 5rem 0\n"
            "- Section title: About Me, white, Syne, 2rem, blue 3px underline bar\n"
            f"- Bio paragraph: {bio}\n"
            f"- Stats row: 3 boxes showing Skills ({len(skills)}), Experience ({len(experience)} roles), Projects ({len(projects)} built)\n"
            "- Stat box: #111111 bg, #1f1f1f border, border-radius 12px\n\n"

            "=== EDUCATION SECTION ===\n"
            "- id='education', padding 5rem 0\n"
            "- Section title same style\n"
            "- Each entry: #111111 card, border-left 3px solid #2563eb, institution white bold, degree gray, year blue badge\n"
            "- Hover: border-color #2563eb\n\n"

            "=== SKILLS SECTION ===\n"
            "- id='skills', padding 5rem 0\n"
            "- Section title same style\n"
            "- All skills as pill tags: #111111 bg, #1f1f1f border, white text, border-radius 999px\n"
            "- Hover: border-color #2563eb, color #2563eb\n\n"

            "=== EXPERIENCE SECTION ===\n"
            "- id='experience', padding 5rem 0\n"
            "- Section title same style\n"
            "- Each entry: #111111 card, border-left 3px solid #2563eb, company white bold, role #2563eb, dates gray, description gray\n"
            "- Hover: border-color brighter\n\n"

            "=== PROJECTS SECTION ===\n"
            "- id='projects', padding 5rem 0\n"
            "- Section title same style\n"
            "- 2 column grid desktop, 1 column mobile\n"
            "- Each card: #111111 bg, #1f1f1f border, border-radius 12px, padding 1.5rem\n"
            "- Project name white bold, description gray, tech badges small pills\n"
            "- Links: Live Site and GitHub in #2563eb\n"
            "- Hover: border-color #2563eb, translateY -4px\n\n"

            "=== CONTACT SECTION ===\n"
            "- id='contact', padding 5rem 0\n"
            "- Title: Get In Touch\n"
            f"- Email row: href mailto:{email}\n"
            f"- Phone row: href tel:{phone}\n"
            f"- Location row: {location}\n"
            f"- GitHub row: href {github} target _blank\n"
            f"- LinkedIn row: href {linkedin} target _blank\n"
            f"- Big blue button: Send Email href mailto:{email}\n\n"

            "=== FOOTER ===\n"
            f"- #0a0a0a bg, border-top #1f1f1f, centered, Built by {name}, gray text\n\n"

            "=== ANIMATIONS ===\n"
            "- Simple fade-in on page load\n"
            "- Scroll reveal: IntersectionObserver, sections fade+slide up gently\n"
            "- Hover transitions 0.2s ease on cards\n"
            "- NO particles, NO blobs, NO spinning\n\n"

            "=== LINK RULES ===\n"
            f"- GitHub: href='{github}' target='_blank'\n"
            f"- LinkedIn: href='{linkedin}' target='_blank'\n"
            f"- Email: href='mailto:{email}'\n"
            f"- Phone: href='tel:{phone}'\n"
            "- NEVER use # or placeholder URLs\n\n"

            "=== CODE RULES ===\n"
            "- Single HTML file\n"
            "- All CSS in one style tag\n"
            "- All JS in one script tag at end of body\n"
            "- Import Syne and Inter from Google Fonts\n"
            "- No external JS libraries\n"
            "- Mobile responsive with media queries\n"
            "- Use ALL real data provided\n"
            "- IMPORTANT: In the hero section, paste the exact AVATAR_PLACEHOLDER html provided above\n\n"

            "OUTPUT RULES:\n"
            "Return ONLY raw HTML.\n"
            "No markdown. No backticks. No explanation.\n"
            "Start with exactly: <!DOCTYPE html>"
        )

        print("Calling Groq API...")
        client = Groq(api_key=GROQ_API_KEY)
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=8000,
            temperature=0.3
        )

        html_content = completion.choices[0].message.content
        print(f"Got {len(html_content)} characters from Groq")

        # Clean markdown if wrapped
        if "```html" in html_content:
            html_content = html_content.split("```html")[1].split("```")[0].strip()
        elif "```" in html_content:
            html_content = html_content.split("```")[1].split("```")[0].strip()
            if html_content.startswith("html"):
                html_content = html_content[4:].strip()

        html_content = html_content.strip()

        # Inject avatar directly into HTML
        if 'AVATAR_PLACEHOLDER' in html_content:
            html_content = html_content.replace('AVATAR_PLACEHOLDER', avatar_html)
        
        # If AI didn't use the placeholder, inject after body tag
        elif photo and 'data:image' not in html_content:
            inject = f'<div style="text-align:center;padding-top:2rem;">{avatar_html}</div>'
            html_content = html_content.replace('<section id="hero">', f'<section id="hero">{inject}', 1)

        # Fix placeholder links
        if github:
            html_content = html_content.replace('href="https://github.com/username"', f'href="{github}"')
        if linkedin:
            html_content = html_content.replace('href="https://linkedin.com/in/username"', f'href="{linkedin}"')
        if email:
            html_content = html_content.replace('href="mailto:your@email.com"', f'href="mailto:{email}"')
            html_content = html_content.replace('href="mailto:user@example.com"', f'href="mailto:{email}"')

        print("SUCCESS - Portfolio generated!")
        return jsonify({'html': html_content})

    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    # Increase max content length for photo uploads
    app.config['MAX_CONTENT_LENGTH'] = 20 * 1024 * 1024  # 20MB
    print("\n" + "="*50)
    print("  PortfolioCraft — Powered by Groq AI")
    print("="*50)
    if "paste-your-key" in GROQ_API_KEY:
        print("  API Key: NOT SET — paste your Groq key in app.py")
    else:
        print(f"  API Key: {GROQ_API_KEY[:12]}... ✓")
    print("  URL: http://localhost:5000")
    print("="*50 + "\n")
    app.run(debug=True, port=5000)