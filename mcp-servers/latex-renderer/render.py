import sys
import json
import re

# Simple ATS-Friendly Latex Template
LATEX_TEMPLATE = r"""
\documentclass[letterpaper,11pt]{article}
\usepackage{latexsym}
\usepackage[empty]{fullpage}
\usepackage{titlesec}
\usepackage{marvosym}
\usepackage[usenames,dvipsnames]{color}
\usepackage{verbatim}
\usepackage{enumitem}
\usepackage[hidelinks]{hyperref}
\usepackage{fancyhdr}
\usepackage[english]{babel}
\usepackage{tabularx}

\pagestyle{fancy}
\fancyhf{} 
\fancyfoot{}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0pt}

\addtolength{\oddsidemargin}{-0.5in}
\addtolength{\evensidemargin}{-0.5in}
\addtolength{\textwidth}{1in}
\addtolength{\topmargin}{-.5in}
\addtolength{\textheight}{1.0in}

\urlstyle{same}

\raggedbottom
\raggedright
\setlength{\tabcolsep}{0in}

\titleformat{\section}{
  \vspace{-10pt}\scshape\raggedright\large
}{}{0em}{}[\color{black}\titlerule \vspace{-5pt}]

\newcommand{\resumeItem}[2]{
  \item\small{
    {#1}{#2 \vspace{-2pt}}
  }
}

\begin{document}

%----------HEADING-----------------
\begin{center}
    \textbf{{\Large {{name_contact}} }}
\end{center}

%-----------SUMMARY-----------------
\section{Summary}
{{summary}}

%-----------EDUCATION-----------------
\section{Education}
{{education}}

%-----------EXPERIENCE-----------------
\section{Experience}
{{experience}}

%-----------PROJECTS-----------------
\section{Projects}
{{projects}}

%-----------RESEARCH-----------------
\section{Research Work}
{{research}}

%-----------SKILLS-----------------
\section{Technical Skills}
{{skills}}

%-----------INTERESTS-----------------
\section{Area of Interests}
{{interests}}

%-----------ACHIEVEMENTS-----------------
\section{Achievements}
{{achievements}}

%-----------COMMUNITY-----------------
\section{Community Outreach}
{{community}}

%-----------LANGUAGES-----------------
\section{Language Proficiency}
{{languages}}

\end{document}
"""

def escape_latex(text):
    if not isinstance(text, str): return ""
    chars = {
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
        "\\": r"\textbackslash{}",
    }
    return "".join(chars.get(c, c) for c in text)

def format_section(text):
    """
    Converts raw text into Latex itemize list if it has newlines.
    """
    if not text or not text.strip():
        return ""
    
    escaped = escape_latex(text)
    lines = [l.strip() for l in escaped.split('\n') if l.strip()]
    
    if len(lines) == 1:
        return lines[0]
        
    latex_list = "\\begin{itemize}[leftmargin=*]\n"
    for line in lines:
        latex_list += f"  \\item {line}\n"
    latex_list += "\\end{itemize}\n"
    return latex_list

def render_latex(data):
    latex = LATEX_TEMPLATE
    
    # Header logic (name_contact might be multi-line)
    # We'll just dump it as is (escaped) but centered in template
    latex = latex.replace("{{name_contact}}", escape_latex(data.get("name_contact", "Name")))
    
    # Sections
    sections = [
        "summary", "education", "experience", "projects", "research", 
        "skills", "interests", "achievements", "community", "languages"
    ]
    
    for sec in sections:
        content = format_section(data.get(sec, ""))
        if not content:
            # If empty, we might want to hide the section header too?
            # For simplicity, we assume generic template. 
            # Ideally we regex replace the \section{...} block if empty.
            pass
            
        latex = latex.replace(f"{{{{{sec}}}}}", content)
    
    # Clean up empty sections? (Advanced: Regex remove empty sections)
    # For now, let's keep it simple.
    
    return latex

if __name__ == "__main__":
    try:
        input_data = sys.stdin.read()
        data = json.loads(input_data)
        
        output_latex = render_latex(data)
        print(output_latex)
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
