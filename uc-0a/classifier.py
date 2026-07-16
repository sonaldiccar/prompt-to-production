"""
UC-0A — Complaint Classifier
Classifies citizen complaints into categories with priority, reason, and flags.
"""
import argparse
import csv
import sys

ALLOWED_CATEGORIES = [
    "Pothole", "Flooding", "Streetlight", "Waste", "Noise",
    "Road Damage", "Heritage Damage", "Heat Hazard", "Drain Blockage", "Other"
]

SEVERITY_KEYWORDS = [
    "injury", "child", "school", "hospital", "ambulance",
    "fire", "hazard", "fell", "collapse"
]

LOW_IMPACT_KEYWORDS = [
    "smell", "nuisance", "annoying", "minor", "slight", "aesthetic"
]

CATEGORY_KEYWORDS = {
    "Pothole": ["pothole", "potholes", "hole in road", "holes in road", "pit"],
    "Flooding": ["flood", "flooding", "water logging", "waterlogged", "submerged", "waterlogging"],
    "Streetlight": ["street light", "streetlight", "lamp", "lighting", "no light", "dark", "broken light"],
    "Waste": ["garbage", "waste", "trash", "litter", "dump", "debris", "refuse"],
    "Noise": ["noise", "loud", "honking", "music", "sound", "cacophony"],
    "Road Damage": ["road damage", "road crack", "cracked road", "broken road", "damaged road", "asphalt"],
    "Heritage Damage": ["heritage", "monument", "historical", "ancient", "temple", "church", "mosque"],
    "Heat Hazard": ["heat", "heatwave", "sunstroke", "hot", "temperature", "scorching"],
    "Drain Blockage": ["drain", "sewage", "clog", "blockage", "overflow", "gutter", "sewer"],
}


def classify_complaint(row: dict) -> dict:
    complaint_id = row.get("complaint_id", "")
    description = row.get("description", "").strip().lower()
    flag = ""
    category = "Other"
    priority = "Low"
    reason = ""

    if not description:
        return {
            "complaint_id": complaint_id,
            "category": "Other",
            "priority": "Low",
            "reason": "Unable to classify — description missing.",
            "flag": "NEEDS_REVIEW",
        }

    # Category classification
    best_category = None
    best_score = 0
    for cat, keywords in CATEGORY_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in description)
        if score > best_score:
            best_score = score
            best_category = cat

    if best_category and best_score > 0:
        category = best_category
    else:
        category = "Other"
        flag = "NEEDS_REVIEW"

    # Priority classification
    if any(kw in description for kw in SEVERITY_KEYWORDS):
        priority = "Urgent"
    elif any(kw in description for kw in LOW_IMPACT_KEYWORDS):
        priority = "Low"
    else:
        priority = "Standard"

    # Build reason citing specific words from description
    matched_words = []
    for cat_check, keywords in CATEGORY_KEYWORDS.items():
        if cat_check == category:
            matched_words = [kw for kw in keywords if kw in description]
            break

    if matched_words:
        cited = matched_words[0]
        reason = f"Classified as {category} based on mention of \"{cited}\" in the description."
    else:
        words = description.split()[:10]
        cited = " ".join(words)
        reason = f"Classified as {category}. Description: \"{cited}\"."

    return {
        "complaint_id": complaint_id,
        "category": category,
        "priority": priority,
        "reason": reason,
        "flag": flag,
    }


def batch_classify(input_path: str, output_path: str):
    results = []
    try:
        with open(input_path, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader, start=1):
                try:
                    result = classify_complaint(row)
                    results.append(result)
                except Exception as e:
                    print(f"Warning: Row {i} failed — {e}", file=sys.stderr)
                    results.append({
                        "complaint_id": row.get("complaint_id", str(i)),
                        "category": "Other",
                        "priority": "Low",
                        "reason": f"Classification failed: {e}",
                        "flag": "NEEDS_REVIEW",
                    })
    except FileNotFoundError:
        print(f"Error: Input file not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["complaint_id", "category", "priority", "reason", "flag"])
        writer.writeheader()
        writer.writerows(results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UC-0A Complaint Classifier")
    parser.add_argument("--input",  required=True, help="Path to test_[city].csv")
    parser.add_argument("--output", required=True, help="Path to write results CSV")
    args = parser.parse_args()
    batch_classify(args.input, args.output)
    print(f"Done. Results written to {args.output}")
