# skills.md

skills:
  - name: classify_complaint
    description: Classifies a single citizen complaint into category, priority, reason, and flag.
    input: A dict with keys: complaint_id (str), description (str), location (str), date (str).
    output: A dict with keys: complaint_id (str), category (str), priority (str), reason (str), flag (str).
    error_handling: If description is empty or unreadable, set category to Other, priority to Low, reason to "Unable to classify — description missing", and flag to NEEDS_REVIEW.

  - name: batch_classify
    description: Reads an input CSV of complaints, applies classify_complaint to each row, and writes the classified results to an output CSV.
    input: File path to a CSV with columns: complaint_id, description, location, date.
    output: File path to a CSV with columns: complaint_id, category, priority, reason, flag.
    error_handling: If a row cannot be classified, log a warning, assign Other/NEEDS_REVIEW, and continue processing remaining rows. Never crash on bad rows.
