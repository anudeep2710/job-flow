import re
import json

# Expanded Header Dictionary with more variations
ALL_HEADERS = {
    "summary": [
        "Summary", "Professional Summary", "Career Summary", "Executive Summary", 
        "Objective", "Career Objective", "Profile", "About Me"
    ],
    "education": [
        "Education", "Educational Background", "Academic Qualification", 
        "Academic Background", "Education and Training", "Qualifications"
    ],
    "experience": [
        "Experience", "Work Experience", "Professional Experience", "Employment History", 
        "Work History", "Career History", "Internships", "Apprenticeships"
    ],
    "projects": [
        "Projects", "Key Projects", "Academic Projects", "Personal Projects", 
        "Project Experience", "Portfolio"
    ],
    "research": [
        "Research", "Research Work", "Publications", "Research and Publications", 
        "Papers", "Conference Proceedings"
    ],
    "skills": [
        "Skills", "Technical Skills", "Core Competencies", "Skills & Expertise", 
        "Technologies", "Tech Stack", "Tools", "Programming Languages"
    ],
    "interests": [
        "Interests", "Area of Interest", "Hobbies", "Activities", 
        "Extracurricular", "Extracurricular Activities", "Personal Interests"
    ],
    "achievements": [
        "Achievements", "Awards", "Honors", "Awards and Achievements", 
        "Honors and Awards", "Certifications", "Licenses", "Accomplishments"
    ],
    "community": [
        "Community", "Community Outreach", "Volunteering", "Volunteer Experience", 
        "Social Work", "Civic Engagement", "Leadership"
    ],
    "languages": [
        "Languages", "Language Proficiency", "Spoken Languages"
    ]
}

def clean_text(text):
    """Normalizes text for easier parsing."""
    # Replace common unicode bullets with standard hyphens
    text = re.sub(r'[\u2022\u2023\u25E6\u2043\u2219]', '-', text)
    return text

def parse_metadata(text):
    """
    Extracts Name, Email, Phone using robust regex.
    """
    data = {"name": "", "email": "", "phone": ""}
    
    # Email: Standard relaxed regex
    email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
    if email_match:
        data["email"] = email_match.group(0)
    
    # Phone: Matches +1-555-555-5555, (555) 555-5555, etc.
    phone_match = re.search(r'(?:(?:\+|00)[\d\s-]{1,5})?(?:\(?\d{3}\)?[\s.-]?)?\d{3}[\s.-]?\d{4}', text)
    if phone_match:
        data["phone"] = phone_match.group(0).strip()
    
    # Name: Heuristic - First non-empty line that isn't a header or email/phone
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    for line in lines[:5]: # Check first 5 lines
        if "@" in line or re.search(r'\d', line): 
            continue # Likely email/phone
        if len(line.split()) > 5: # Likely a sentence
            continue 
        data["name"] = line
        break
        
    return data

def parse_resume_text(text):
    """
    Parses resume text into 11 sections using a multi-pass heuristic.
    """
    text = clean_text(text)
    
    # 1. Metadata
    profile = parse_metadata(text)
    
    # 2. Identify Section Boundaries
    text_lines = text.split('\n')
    header_indices = []
    
    # Create a mapping of found headers to their canonical keys
    # We scan line by line to preserve order
    for idx, line in enumerate(text_lines):
        clean_line = line.strip().lower()
        # Header heuristics: 
        # - Short (< 5 words)
        # - Matches a known keyword
        # - Usually uppercase or title case (but we use lower for matching)
        
        if len(clean_line.split()) > 6: continue
        
        # Remove trailing colons
        match_line = clean_line.rstrip(':')
        
        found_key = None
        for key, synonyms in ALL_HEADERS.items():
            for syn in synonyms:
                if match_line == syn.lower():
                    found_key = key
                    break
            if found_key: break
            
        if found_key:
            header_indices.append({"idx": idx, "key": found_key, "original": line})

    # 3. Extract Content
    sections = {k: "" for k in ALL_HEADERS.keys()}
    
    for i, header in enumerate(header_indices):
        current_key = header["key"]
        start_line = header["idx"] + 1
        
        if i < len(header_indices) - 1:
            end_line = header_indices[i+1]["idx"]
        else:
            end_line = len(text_lines)
            
        # Get content lines
        content_block = []
        for l in text_lines[start_line:end_line]:
            if l.strip():
                content_block.append(l.strip())
        
        # Join with newlines
        joined_content = "\n".join(content_block)
        
        # Append logic (handling duplicate headers like 'Experience' appearing twice)
        if sections[current_key]:
            sections[current_key] += "\n\n" + joined_content
        else:
            sections[current_key] = joined_content

    # Fallback: If "summary" is empty, try to grab text between Name and First Header?
    if not sections["summary"] and header_indices:
        first_header_idx = header_indices[0]["idx"]
        # Assuming name is at top, maybe text between line 2 and first_header is summary
        pre_header_text = [l.strip() for l in text_lines[:first_header_idx] if l.strip()]
        # Filter out name/email
        filtered_pre = []
        for l in pre_header_text:
            if l == profile.get("name") or l == profile.get("email"): continue
            filtered_pre.append(l)
        if filtered_pre:
            sections["summary"] = "\n".join(filtered_pre)

    # Format Final Output
    return {
        "name_contact": f"{profile.get('name','')}\n{profile.get('email','')}\n{profile.get('phone','')}".strip(),
        "summary": sections["summary"],
        "education": sections["education"],
        "experience": sections["experience"],
        "projects": sections["projects"],
        "research": sections["research"],
        "skills": sections["skills"],
        "interests": sections["interests"],
        "achievements": sections["achievements"],
        "community": sections["community"],
        "languages": sections["languages"]
    }

if __name__ == "__main__":
    import sys
    from pypdf import PdfReader
    
    if len(sys.argv) < 2:
        print(json.dumps({"error": "No file path provided"}))
        sys.exit(1)
        
    file_path = sys.argv[1]
    try:
        reader = PdfReader(file_path)
        full_text = ""
        for page in reader.pages:
            full_text += page.extract_text() + "\n" # Add newline between pages
            
        parsed_data = parse_resume_text(full_text)
        print(json.dumps(parsed_data))
        
    except Exception as e:
        print(json.dumps({"error": str(e)}))
