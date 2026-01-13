from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from pathlib import Path


REPORTS_DIR = Path(__file__).parent / 'reports'
REPORTS_DIR.mkdir(exist_ok=True)


def generate_individual_pdf(speaker_id, analysis):
    filename = REPORTS_DIR / f"report_{speaker_id}.pdf"
    c = canvas.Canvas(str(filename), pagesize=letter)

    # Set margins
    left_margin = 70
    right_margin = 70
    top_margin = 750
    bottom_margin = 50

    # Header
    c.setFont('Helvetica-Bold', 16)
    c.drawString(left_margin, top_margin, f"Individual Performance Report - {speaker_id}")
    c.setFont('Helvetica', 10)
    c.drawString(left_margin, top_margin - 20, f"Generated on: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    y = 700
    
    # Topic and Speaker Info
    c.setFont('Helvetica-Bold', 12)
    c.drawString(left_margin, y, "Discussion Details:")
    y -= 20
    c.setFont('Helvetica', 10)
    c.drawString(left_margin + 20, y, f"Topic: {analysis.get('topic', 'N/A')}")
    y -= 15
    c.drawString(left_margin + 20, y, f"Speaking Time: {analysis.get('speaking_time_sec', 0):.1f} seconds")
    y -= 30

    # Performance Scores
    c.setFont('Helvetica-Bold', 12)
    c.drawString(left_margin, y, "Performance Scores (0-10):")
    y -= 20
    c.setFont('Helvetica', 10)

    scores = analysis.get('scores', {})
    score_items = [
        ('Relevance to Topic', scores.get('relevance', 0)),
        ('Contribution Quality', scores.get('contribution', 0)),
        ('Communication Clarity', scores.get('clarity', 0)),
        ('Teamwork Skills', scores.get('teamwork', 0)),
        ('Leadership Potential', scores.get('leadership', 0)),
        ('Domain Knowledge', scores.get('domain_depth', 0))
    ]

    for label, score in score_items:
        c.drawString(left_margin + 20, y, f"{label}: {score}/10")
        y -= 15
    y -= 20

    # Ideas and Contributions
    c.setFont('Helvetica-Bold', 12)
    c.drawString(left_margin, y, "Key Contributions:")
    y -= 20
    c.setFont('Helvetica', 10)

    ideas = analysis.get('ideas_proposed', [])
    if ideas:
        for i, idea in enumerate(ideas[:5], 1):  # Limit to 5 ideas
            c.drawString(left_margin + 20, y, f"{i}. {idea}")
            y -= 15
    else:
        c.drawString(left_margin + 20, y, "No specific ideas documented")
        y -= 15
    y -= 20

    # Strengths
    c.setFont('Helvetica-Bold', 12)
    c.drawString(left_margin, y, "Strengths:")
    y -= 20
    c.setFont('Helvetica', 10)

    strengths = analysis.get('strengths', [])
    if strengths:
        for i, strength in enumerate(strengths[:4], 1):  # Limit to 4 strengths
            c.drawString(left_margin + 20, y, f"• {strength}")
            y -= 15
    else:
        c.drawString(left_margin + 20, y, "No specific strengths identified")
        y -= 15
    y -= 20

    # Areas for Improvement
    c.setFont('Helvetica-Bold', 12)
    c.drawString(left_margin, y, "Areas for Improvement:")
    y -= 20
    c.setFont('Helvetica', 10)

    improvements = analysis.get('improvements', [])
    if improvements:
        for i, improvement in enumerate(improvements[:4], 1):  # Limit to 4 improvements
            c.drawString(left_margin + 20, y, f"• {improvement}")
            y -= 15
    else:
        c.drawString(left_margin + 20, y, "No specific improvements identified")
        y -= 15
    y -= 30

    # HR Recommendation
    c.setFont('Helvetica-Bold', 12)
    c.drawString(left_margin, y, "HR Recommendation:")
    y -= 20
    c.setFont('Helvetica', 10)
    recommendation = analysis.get('hr_recommendation', 'No recommendation available')
    # Wrap long text
    words = recommendation.split()
    lines = []
    current_line = []
    for word in words:
        if len(' '.join(current_line + [word])) < 80:
            current_line.append(word)
        else:
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]
    if current_line:
        lines.append(' '.join(current_line))

    for line in lines[:3]:  # Limit to 3 lines
        c.drawString(left_margin + 20, y, line)
        y -= 15
    y -= 20

    # Summary
    c.setFont('Helvetica-Bold', 12)
    c.drawString(left_margin, y, "Summary:")
    y -= 20
    c.setFont('Helvetica', 10)
    summary = analysis.get('summary', 'No summary available')
    # Wrap summary text
    words = summary.split()
    lines = []
    current_line = []
    for word in words:
        if len(' '.join(current_line + [word])) < 80:
            current_line.append(word)
        else:
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]
    if current_line:
        lines.append(' '.join(current_line))

    for line in lines[:4]:  # Limit to 4 lines
        c.drawString(left_margin + 20, y, line)
        y -= 15
    
    c.save()
    return str(filename.name)


def generate_group_pdf(group_analysis):
    if group_analysis is None:
        group_analysis = {}

    filename = REPORTS_DIR / "group_report.pdf"
    c = canvas.Canvas(str(filename), pagesize=letter)

    # Set margins
    left_margin = 70
    right_margin = 70
    top_margin = 750
    bottom_margin = 50

    # Header
    c.setFont('Helvetica-Bold', 16)
    c.drawString(left_margin, top_margin, "Group Discussion Analysis Report")
    c.setFont('Helvetica', 10)
    c.drawString(left_margin, top_margin - 20, f"Generated on: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    y = 700

    # Topic and Overview
    c.setFont('Helvetica-Bold', 12)
    c.drawString(left_margin, y, "Discussion Overview:")
    y -= 20
    c.setFont('Helvetica', 10)
    c.drawString(left_margin + 20, y, f"Topic: {group_analysis.get('topic', 'N/A')}")
    y -= 15
    c.drawString(left_margin + 20, y, f"Discussion Flow: {group_analysis.get('discussion_flow', 'N/A')}")
    y -= 15
    c.drawString(left_margin + 20, y, f"Collaboration Score: {group_analysis.get('collaboration_score', 'N/A')}/10")
    y -= 30

    # Key Themes
    c.setFont('Helvetica-Bold', 12)
    c.drawString(left_margin, y, "Key Themes Discussed:")
    y -= 20
    c.setFont('Helvetica', 10)

    themes = group_analysis.get('key_themes', [])
    if themes:
        for i, theme in enumerate(themes[:5], 1):  # Limit to 5 themes
            c.drawString(left_margin + 20, y, f"{i}. {theme}")
            y -= 15
    else:
        c.drawString(left_margin + 20, y, "No specific themes identified")
        y -= 15
    y -= 20

    # Leadership Analysis
    c.setFont('Helvetica-Bold', 12)
    c.drawString(left_margin, y, "Leadership Analysis:")
    y -= 20
    c.setFont('Helvetica', 10)

    leadership = group_analysis.get('leadership', [])
    if leadership:
        for leader in leadership[:3]:  # Limit to 3 leaders
            speaker = leader.get('speaker', 'Unknown')
            evidence = leader.get('evidence', [])
            c.drawString(left_margin + 20, y, f"• {speaker}: {', '.join(evidence[:2])}")
            y -= 15
    else:
        c.drawString(left_margin + 20, y, "No clear leadership patterns identified")
        y -= 15
    y -= 20

    # Most Active Participant
    c.setFont('Helvetica-Bold', 12)
    c.drawString(left_margin, y, "Most Active Participant:")
    y -= 20
    c.setFont('Helvetica', 10)
    most_active = group_analysis.get('most_active', 'N/A')
    c.drawString(left_margin + 20, y, f"{most_active}")
    y -= 30

    # Participation Summary
    c.setFont('Helvetica-Bold', 12)
    c.drawString(left_margin, y, "Participation Summary:")
    y -= 20
    c.setFont('Helvetica', 10)

    participation = group_analysis.get('participation_summary', [])
    if participation:
        for participant in participation[:4]:  # Limit to 4 participants
            speaker = participant.get('speaker', 'Unknown')
            speaking_time = participant.get('speaking_time_sec', 0)
            ideas = participant.get('ideas', [])
            c.drawString(left_margin + 20, y, f"{speaker}: {speaking_time:.1f}s speaking time")
            y -= 15
            if ideas:
                c.drawString(left_margin + 40, y, f"Key ideas: {', '.join(ideas[:2])}")
                y -= 15
    else:
        c.drawString(left_margin + 20, y, "No participation data available")
        y -= 15
    y -= 30

    # Conflicts and Issues
    c.setFont('Helvetica-Bold', 12)
    c.drawString(left_margin, y, "Conflicts and Issues:")
    y -= 20
    c.setFont('Helvetica', 10)

    conflicts = group_analysis.get('conflicts', [])
    if conflicts:
        for i, conflict in enumerate(conflicts[:3], 1):  # Limit to 3 conflicts
            c.drawString(left_margin + 20, y, f"{i}. {conflict}")
            y -= 15
    else:
        c.drawString(left_margin + 20, y, "No significant conflicts identified")
        y -= 15
    y -= 30

    # HR Recommendations
    c.setFont('Helvetica-Bold', 12)
    c.drawString(left_margin, y, "HR Recommendations:")
    y -= 20
    c.setFont('Helvetica', 10)

    recommendations = group_analysis.get('hr_recommendations', [])
    if recommendations:
        for i, rec in enumerate(recommendations[:4], 1):  # Limit to 4 recommendations
            c.drawString(left_margin + 20, y, f"{i}. {rec}")
            y -= 15
    else:
        c.drawString(left_margin + 20, y, "No specific recommendations available")
        y -= 15
    y -= 30

    # Summary
    c.setFont('Helvetica-Bold', 12)
    c.drawString(left_margin, y, "Overall Summary:")
    y -= 20
    c.setFont('Helvetica', 10)
    summary = group_analysis.get('summary', 'No summary available')
    # Wrap summary text
    words = summary.split()
    lines = []
    current_line = []
    for word in words:
        if len(' '.join(current_line + [word])) < 80:
            current_line.append(word)
        else:
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]
    if current_line:
        lines.append(' '.join(current_line))

    for line in lines[:6]:  # Limit to 6 lines
        c.drawString(left_margin + 20, y, line)
        y -= 15

    c.save()
    return str(filename.name)
