"""
Questionnaire Processing Module
Handles extraction and aggregation of questionnaire responses by section.
Supports 26 common + gender-specific sections (Female: 4, Male: 1+).
"""

from typing import Dict, List, Optional
import re

# Score scale: 1 (Rarely/Never), 3 (At times/Mild), 7 (Often/Moderate), 10 (Frequently/Severe)
VALID_SCORES = {1, 3, 7, 10}
QUESTIONS_PER_SECTION = 5
MAX_SCORE_PER_SECTION = 50  # 5 questions x max 10

# Threshold bands for chart coloring (from graph template)
THRESHOLDS = {
    "green": (0, 13),      # Low concern
    "amber": (13, 24),     # Moderate concern
    "red": (24, 50),       # High concern
}

# All common sections (26) - in questionnaire order
COMMON_SECTIONS = [
    {
        "name": "Immunity",
        "questions": ["Swollen glands", "Long colds/flu's", "Cold sores", "Repeated infections", "Poor Sleep"]
    },
    {
        "name": "Autoimmunity",
        "questions": ["Rheumatoid Arthritis", "Psoriasis", "Food allergies", "Autoimmune conditions", "Aches & pains"]
    },
    {
        "name": "Allergies",
        "questions": ["Hayfever/Sinusitis", "Asthma", "Irritable bowel", "Eczema", "Excessive mucous"]
    },
    {
        "name": "Adrenals",
        "questions": ["Dizzy upon standing", "Stressed", "Salt cravings", "Easily irritable", "Tire easily"]
    },
    {
        "name": "Bones",
        "questions": ["Joint pain", "Back pain", "Bursitis/Tendonitis", "Arthritis", "Neck ache"]
    },
    {
        "name": "Muscles",
        "questions": ["Cramps/spasms", "Trembling/twitching", "Ticklish", "Poor flexibility", "Tension headaches"]
    },
    {
        "name": "Thyroid",
        "questions": ["Hashimoto's/Graves'", "Low sex drive", "Feeling cold", "Bulging eyes", "Peeling nails"]
    },
    {
        "name": "Insulin Regulation",
        "questions": ["Crave sweets", "Headache relieved by food", "Sleepy after lunch", "Dull headaches in the morning", "Pre-Diabetic/Diabetic"]
    },
    {
        "name": "Sinus/Nasal",
        "questions": ["Hayfever", "Post Nasal Drip", "Constant mucous", "Sinus pains", "Throat clearing"]
    },
    {
        "name": "Lungs",
        "questions": ["Asthma", "Difficulty breathing", "Chronic cough", "Deep phlegm", "Bronchitis"]
    },
    {
        "name": "Cardiac",
        "questions": ["Angina", "Left chest pains", "Irregular heartbeat", "High triglycerides", "Heart medications"]
    },
    {
        "name": "Circulation",
        "questions": ["Cold hands/feet", "High blood pressure", "Dizziness", "Varicose/spider veins", "Blood Pressure medications"]
    },
    {
        "name": "Liver",
        "questions": ["Hormone issues", "Headaches", "Disturbed sleep", "Headaches after food", "Skin conditions"]
    },
    {
        "name": "Gall Bladder",
        "questions": ["Abdominal pains 1hr after food", "Trouble with fatty foods", "Awaken at 3am", "Bile type reflux", "Gall bladder issues"]
    },
    {
        "name": "Digestion",
        "questions": ["Arthritis", "Flaking nails", "Burping", "Reflux", "Upper abdominal pain"]
    },
    {
        "name": "Stomach",
        "questions": ["Pains after eating", "Heartburn", "Stomach ulcers", "Antacids", "Stomach medications"]
    },
    {
        "name": "Small Intestine",
        "questions": ["Food allergies", "Bloating/fullness", "Diarrhoea/constipation", "Smelly stools", "Fatigue after food"]
    },
    {
        "name": "Bowel",
        "questions": ["Lower abdominal pains", "Antibiotic use", "Flatulence", "Bloating", "Bowel conditions"]
    },
    {
        "name": "Kidneys",
        "questions": ["Poor water intake", "Strong body odour", "Low back pains", "Cramps/twitches", "Fluid retention"]
    },
    {
        "name": "Bladder",
        "questions": ["Cystitis", "Frequent urination", "Post urination leak/drip", "Lack of full emptying", "Poor control"]
    },
    {
        "name": "Neuralgia",
        "questions": ["Headaches", "Migraines", "Nerve pains", "Pain medications", "Chronic Muscular Pain"]
    },
    {
        "name": "Brain Integrity",
        "questions": ["Stress/Anxiety", "Concentration/Focus issues", "Irritable/Emotional", "Tremors/tics/twitches", "Vague/Brain fog"]
    },
    {
        "name": "Anxiety",
        "questions": ["Panic attacks", "Self agitated", "Worried/Tummy knots", "Fearing performance", "Not coping"]
    },
    {
        "name": "Depression",
        "questions": ["Depressive", "Low enthusiasm", "Unwilling to participate", "Pessimistic", "Negative self talk"]
    },
    {
        "name": "Sleep",
        "questions": ["Can't fall to sleep", "Disturbed sleep", "Light sleep", "Awoken easily", "Excessive sleep"]
    },
    {
        "name": "Sleep Quality",
        "questions": ["Awakening tired", "Restless sleep", "Intense dreams", "Wakeful periods esp. 3am", "Snoring"]
    },
]

# Female-specific sections (4)
FEMALE_SECTIONS = [
    {
        "name": "Estrogen",
        "questions": ["Moody/testy", "Pain/cramping", "Migraines", "Breast bumps + lumps", "Fluid retention"]
    },
    {
        "name": "Hormonal Regulation",
        "questions": ["Polycystic Ovaries", "Emotional before period", "Period of more than 5 days", "Crying/teary for no reason", "Hirsutism/facial hair"]
    },
    {
        "name": "Female Menses",
        "questions": ["Fatigue with period", "Heavy flow/clots", "Nausea with period", "Period pain/cramping", "Headache/migraine with period"]
    },
    {
        "name": "Cycle Regulation",
        "questions": ["Irregular/delayed periods", "Tender breasts before period", "PMT", "Endometriosis", "Long total cycle >30 days"]
    },
]

# Male-specific sections (2)
MALE_SECTIONS = [
    {
        "name": "Male",
        "questions": []
    },
    {
        "name": "Male P",
        "questions": []
    },
]


def get_sections_for_gender(gender: str) -> List[Dict]:
    """Get the full ordered list of sections for a given gender."""
    gender = gender.lower().strip()
    if gender == "female":
        return COMMON_SECTIONS + FEMALE_SECTIONS
    elif gender == "male":
        return COMMON_SECTIONS + MALE_SECTIONS
    else:
        return COMMON_SECTIONS


def get_all_section_names(gender: str) -> List[str]:
    """Get ordered list of section names for a gender."""
    return [s["name"] for s in get_sections_for_gender(gender)]


def get_threshold_color(score: int) -> str:
    """Determine the color band for a given score."""
    if score <= THRESHOLDS["green"][1]:
        return "green"
    elif score <= THRESHOLDS["amber"][1]:
        return "amber"
    else:
        return "red"


def extract_scores_from_text(text: str, gender: str) -> Dict[str, List[int]]:
    """
    Extract scores from OCR markdown text, organized by section.

    Strategy: The questionnaire always lists sections in a fixed order.
    Each section ends with a "Score Obtained/Total ... N / 50" line.
    We collect all such scores in order and map them positionally
    to the expected section list — this is robust against OCR mangling
    section headers (e.g. "Sleep Quality" rendered as just "Sleep").
    """
    section_names = get_all_section_names(gender)
    scores_by_section = {name: [] for name in section_names}

    # Collect all "N / 50" scores in document order
    ordered_scores = [int(m) for m in re.findall(r'Score Obtained/Total\s+(\d+)\s*/\s*50', text)]

    # Map scores to sections positionally
    for i, score in enumerate(ordered_scores):
        if i < len(section_names):
            scores_by_section[section_names[i]] = [score]

    return scores_by_section


def calculate_section_totals(scores_by_section: Dict[str, List[int]]) -> Dict[str, int]:
    """Calculate total score for each section."""
    totals = {}
    for section, scores in scores_by_section.items():
        totals[section] = scores[0] if scores else 0
    return totals


def detect_gender_from_text(text: str) -> Optional[str]:
    """Detect gender selection from OCR text."""
    # Look for "☑ Female" or "☑ Male" checkbox markers
    if re.search(r'☑\s*Female', text):
        return 'female'
    if re.search(r'☑\s*Male', text):
        return 'male'

    # Fallback: presence of female/male-specific sections
    text_lower = text.lower()
    if 'estrogen' in text_lower or 'female menses' in text_lower:
        return 'female'
    if 'testosterone' in text_lower or 'prostate' in text_lower:
        return 'male'

    return None


def extract_patient_info(text: str) -> Dict[str, str]:
    """Extract patient name and metadata from OCR text.

    Handles three formats:
    1. pdfplumber: "First Name Isobel\nLast Name Noonan\n..."
    2. Markdown table (old Docling): "| First Name | Isobel |"
    3. Flat text (force_backend_text): all text on one line
    """
    info = {
        "first_name": "",
        "last_name": "",
        "email": "",
        "address": "",
        "mobile_phone": "",
        "contact_person": "",
        "reason_for_consult": "",
        "medical_history": "",
        "medications": "",
        "family_history": "",
        "total_score": "",
        "total_possible": "",
        "percentage": "",
    }

    # --- Format 1: pdfplumber (label and value on same line) ---
    first_match = re.search(r'First Name\s+(\S+)', text)
    if first_match:
        info["first_name"] = first_match.group(1).strip()

    last_match = re.search(r'Last Name\s+(\S+)', text)
    if last_match:
        info["last_name"] = last_match.group(1).strip()

    email_match = re.search(r'Email\s+(\S+@\S+)', text)
    if email_match:
        info["email"] = email_match.group(1).strip()

    # Score Obtained 523.00 out of 1,500.00 (34.87%)
    score_match = re.search(
        r'Score Obtained\s+([\d,.]+)\s+out of\s+([\d,.]+)\s+\(([\d.]+)%\)',
        text
    )
    if score_match:
        info["total_score"] = score_match.group(1)
        info["total_possible"] = score_match.group(2)
        info["percentage"] = score_match.group(3)

    # Address: lines between second "Last Name" block and the DOB
    addr_match = re.search(
        r'Last Name\s+\S+\s*\n\s*(\d+[^\n]*\n[^\n]*\n[^\n]*\n\d{4})',
        text
    )
    if addr_match:
        info["address"] = ' '.join(addr_match.group(1).split())

    # Mobile phone
    mobile_match = re.search(r'Mobile Phone\s*\n\s*(\S+)', text)
    if mobile_match:
        info["mobile_phone"] = mobile_match.group(1).strip()

    # Contact person
    contact_match = re.search(r'Contact person\s*\n\s*(\S+(?:\s+\S+)?)', text)
    if contact_match:
        info["contact_person"] = contact_match.group(1).strip()

    # Known section headers that delimit patient info fields.
    # Using ALL headers as stop points makes extraction robust against
    # questionnaires that order sections differently.
    _SECTION_HEADERS = [
        "Reason for Consult",
        "Medical History",
        "Medications or Supplements",
        "Family History",
        "Immunity",
    ]
    # Alternation of escaped headers, longest-first so e.g. "Medications or
    # Supplements" is tried before any shorter prefix match.
    _hdr_alt = "|".join(
        sorted((re.escape(h) for h in _SECTION_HEADERS), key=len, reverse=True)
    )

    # Reason for Consult
    reason_match = re.search(
        r'Reason for Consult\s*\n\s*(.+?)(?=\n\s*(?:' + _hdr_alt + r'|\Z))',
        text, re.DOTALL)
    if reason_match:
        info["reason_for_consult"] = reason_match.group(1).strip()

    # Medical History
    medhist_match = re.search(
        r'Medical History\s*\n\s*(.+?)(?=\n\s*(?:' + _hdr_alt + r'|\Z))',
        text, re.DOTALL)
    if medhist_match:
        info["medical_history"] = medhist_match.group(1).strip()

    # Medications or Supplements
    meds_match = re.search(
        r'Medications or Supplements\s*\n\s*(.+?)(?=\n\s*(?:' + _hdr_alt + r'|\Z))',
        text, re.DOTALL)
    if meds_match:
        info["medications"] = meds_match.group(1).strip()

    # Family History
    fam_match = re.search(
        r'Family History\s*\n\s*(.+?)(?=\n\s*(?:' + _hdr_alt + r'|\Z))',
        text, re.DOTALL)
    if fam_match:
        info["family_history"] = fam_match.group(1).strip()

    # --- Format 2: Markdown table (old Docling) ---
    if not info["first_name"]:
        m = re.search(r'\|\s*First Name\s*\|\s*(\S+)', text)
        if m:
            info["first_name"] = m.group(1).strip().rstrip('|').strip()

    if not info["last_name"]:
        m = re.search(r'\|\s*Last Name\s*\|\s*(\S+)', text)
        if m:
            info["last_name"] = m.group(1).strip().rstrip('|').strip()

    if not info["email"]:
        m = re.search(r'\|\s*Email\s*\|\s*(\S+@\S+)', text)
        if m:
            info["email"] = m.group(1).strip().rstrip('|').strip()

    if not info["total_score"]:
        m = re.search(r'Score Obtained\s*\|\s*([\d,.]+)\s+out of\s+([\d,.]+)\s+\(([\d.]+)%\)', text)
        if m:
            info["total_score"] = m.group(1)
            info["total_possible"] = m.group(2)
            info["percentage"] = m.group(3)

    # --- Format 3: Flat text (force_backend_text, all on one line) ---
    if not info["first_name"] and not info["last_name"]:
        m = re.search(r'Contact person\s+(\S+)\s+(\S+)', text)
        if m:
            info["first_name"] = m.group(1)
            info["last_name"] = m.group(2)

    if not info["email"]:
        m = re.search(r'(\S+@\S+)', text)
        if m:
            info["email"] = m.group(1)

    if not info["total_score"]:
        m = re.search(r'Obtained\s+([\d,.]+)\s+out of\s+([\d,.]+)\s+\(([\d.]+)%\)', text)
        if m:
            info["total_score"] = m.group(1)
            info["total_possible"] = m.group(2)
            info["percentage"] = m.group(3)

    if not info["address"]:
        m = re.search(r'carefully\s+([A-Za-z0-9].*?)\s+\d{2}\.\d{2}\.\d{4}', text)
        if m:
            info["address"] = m.group(1).strip()

    if not info["mobile_phone"]:
        m = re.search(r'Mobile Phone\s+(\S+)', text)
        if m:
            info["mobile_phone"] = m.group(1)

    if not info["contact_person"]:
        m = re.search(r'Contact person\s+(\S+(?:\s+\S+)?)', text)
        if m:
            info["contact_person"] = m.group(1).strip()

    if not info["reason_for_consult"]:
        m = re.search(r'Reason for Consult\s+(.+?)(?:Medical History|$)', text)
        if m:
            info["reason_for_consult"] = m.group(1).strip().rstrip('-').strip()

    if not info["medical_history"]:
        m = re.search(r'Medical History\s+(.+?)(?:Medications or Supplements|$)', text)
        if m:
            info["medical_history"] = m.group(1).strip().rstrip('-').strip()

    if not info["medications"]:
        m = re.search(r'Medications or Supplements\s+(.+?)(?:Family History|$)', text)
        if m:
            info["medications"] = m.group(1).strip().rstrip('-').strip()

    if not info["family_history"]:
        m = re.search(r'Family History\s+(.+?)(?:Immunity|$)', text)
        if m:
            info["family_history"] = m.group(1).strip().rstrip('-').strip()

    return info


def process_questionnaire(ocr_input, gender: Optional[str] = None) -> Dict:
    """
    Process complete questionnaire from OCR text.

    Args:
        ocr_input: Either a string (legacy) or a dict with "flat" and "markdown" keys
        gender: Optional gender override ('male' or 'female')

    Returns:
        Dict containing all processed data for chart display
    """
    # Support both legacy string and new dict format
    if isinstance(ocr_input, str):
        flat_text = ocr_input
        markdown_text = ocr_input
    else:
        flat_text = ocr_input.get("flat", "")
        markdown_text = ocr_input.get("markdown", "")

    # Use markdown text for patient info (richer structure), flat text for scores
    text_for_info = markdown_text or flat_text

    if not gender:
        gender = detect_gender_from_text(text_for_info) or "female"

    patient_info = extract_patient_info(text_for_info)
    scores_by_section = extract_scores_from_text(flat_text, gender)
    section_totals = calculate_section_totals(scores_by_section)
    chart_data = format_chart_data(section_totals, gender)

    return {
        "patient_info": patient_info,
        "gender": gender,
        "scores_by_section": {k: v for k, v in scores_by_section.items()},
        "section_totals": section_totals,
        "chart_data": chart_data,
        "total_all_sections": sum(section_totals.values()),
        "max_possible": len(section_totals) * MAX_SCORE_PER_SECTION,
        "thresholds": THRESHOLDS,
    }


def format_chart_data(section_totals: Dict[str, int], gender: str) -> List[Dict]:
    """
    Format section totals for chart display (Recharts format).
    Includes threshold color for each bar.
    """
    section_order = get_all_section_names(gender)

    result = []
    for section_name in section_order:
        score = section_totals.get(section_name, 0)
        result.append({
            "name": section_name,
            "score": score,
            "maxScore": MAX_SCORE_PER_SECTION,
            "color": get_threshold_color(score),
        })

    return result
