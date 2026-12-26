import re
import difflib
import logging
from typing import List, Dict, Any, Tuple, Optional
import spacy

logger = logging.getLogger(__name__)

# Regex patterns for specialized intelligence identifiers
PATTERNS = {
    "CASE": r"\bCASE-\d{4}-\d{3,4}\b",
    "PHONE": r"(?:\+\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{4}\b|\bPH\d{3,4}\b",
    "VEHICLE": r"\bREG-[A-Z0-9]{2,4}-[A-Z0-9]{1,3}\b|\bREG\s+[A-Z0-9]{2,4}\s+[A-Z0-9]{1,3}\b|\b[A-Z]{1,3}-\d{3,4}\b|\b\d{3}-[A-Z]{3,4}\b|\bVIN:[A-HJ-NPR-Z0-9]{17}\b|\bV\d{3,4}\b",
    "ACCOUNT": r"\bACC-\d{4,8}\b|\bUS-BANK-\d{4,8}\b|\b(?:US|GB|DE|FR)\d{2}[A-Z0-9]{12,20}\b|\bACC\d{3}\b",
    "EVENT": r"\bEVT-\d{4,6}\b|\bOPERATION-[A-Z0-9_-]+\b|\bINCIDENT-\d{4,6}\b",
    "DATE": r"\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}\b|\b\d{4}-\d{2}-\d{2}\b|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4}\b"
}

RELATIONSHIP_TRIGGERS = [
    ("CALLED", [r"\b(?:called|contacted|phoned|dialed|outbound call|inbound call)\b"]),
    ("TRANSFERRED", [r"\b(?:transferred|sent|wired|remitted|paid|wire remittance|payment of)\b"]),
    ("VISITED", [r"\b(?:visited|attended|seen at|arrived at|travelled to|entering|entered|observed at|present at)\b"]),
    ("USED", [r"\b(?:drove|operated|used|rented|travelled in|operating vehicle|driving)\b"]),
    ("MET", [r"\b(?:met with|conferred with|rendezvous with|spoke with|meeting with)\b"]),
    ("ASSOCIATED_WITH", [r"\b(?:associated with|implicated in|connected to|linked to|affiliate of)\b"]),
    ("WORKED_FOR", [r"\b(?:employed by|works for|director at|officer of|agent for)\b"]),
    ("OWNED", [r"\b(?:owns|registered owner of|proprietor of|owner of)\b"]),
    ("LOCATED_AT", [r"\b(?:located at|based at|situated at|headquartered at)\b"]),
    ("PART_OF_CASE", [r"\b(?:part of case|documented under|investigated in case|case reference)\b"]),
]

HONORIFICS = ["mr.", "mrs.", "ms.", "dr.", "prof.", "capt.", "officer", "agent", "subject", "suspect"]


class NLPPipeline:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
            logger.info("spaCy loaded with 'en_core_web_sm' model.")
        except Exception as e:
            logger.warning(f"Could not load en_core_web_sm ({e}), falling back to blank 'en' model.")
            self.nlp = spacy.blank("en")

    def clean_text(self, raw_content: str) -> str:
        """Text cleaning and normalization."""
        # Replace non-breaking spaces and carriage returns
        text = raw_content.replace("\r\n", "\n").replace("\r", "\n")
        text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
        # Collapse multiple spaces
        text = re.sub(r"[ \t]+", " ", text)
        return text.strip()

    def normalize_name(self, name: str) -> str:
        """Normalize person name by stripping honorifics, punctuation, and extra whitespace."""
        cleaned = name.strip().lower()
        for h in HONORIFICS:
            if cleaned.startswith(h + " "):
                cleaned = cleaned[len(h) + 1:].strip()
        cleaned = re.sub(r"[,.]", "", cleaned)
        return cleaned.strip()

    def normalize_phone(self, phone: str) -> str:
        """Normalize phone number to digits only (ignoring leading +)."""
        return re.sub(r"[^0-9]", "", phone)

    def normalize_vehicle(self, veh: str) -> str:
        """Normalize vehicle ID / registration plate to uppercase alphanumeric string."""
        return re.sub(r"[^A-Za-z0-9]", "", veh).upper()

    def normalize_location(self, loc: str) -> str:
        """Normalize location string."""
        cleaned = loc.strip().lower()
        cleaned = re.sub(r"\b(facility|terminal|depot|slipway|pier|wharf|hub|site)\b", "", cleaned)
        return re.sub(r"[^a-z0-9]", "", cleaned).strip()

    def normalize_org(self, org: str) -> str:
        """Normalize organization name."""
        cleaned = org.strip().lower()
        cleaned = re.sub(r"\b(ltd|inc|llc|corp|corporation|limited|co|company)\b", "", cleaned)
        return re.sub(r"[^a-z0-9]", "", cleaned).strip()

    def extract_pattern_entities(self, text: str, source_doc: str) -> List[Dict[str, Any]]:
        """Extract structured identifiers via regular expressions with high precision."""
        extracted = []
        for label, pattern in PATTERNS.items():
            for match in re.finditer(pattern, text, re.IGNORECASE):
                match_text = match.group(0).strip()
                extracted.append({
                    "text": match_text,
                    "label": label,
                    "start_char": match.start(),
                    "end_char": match.end(),
                    "confidence": 0.98 if label in ["CASE", "ACCOUNT", "EVENT"] else 0.95,
                    "source_document": source_doc,
                    "normalized_text": match_text.upper() if label in ["CASE", "ACCOUNT", "EVENT", "VEHICLE"] else match_text
                })
        return extracted

    def extract_named_entities(
        self,
        text: str,
        source_doc: str = "document.txt",
        existing_entities: Optional[List[Dict[str, Any]]] = None
    ) -> List[Dict[str, Any]]:
        """
        Extract entities across all 9 required types:
        PERSON, LOCATION, PHONE, VEHICLE, ORGANIZATION, ACCOUNT, CASE, EVENT, DATE.
        Uses spaCy NER combined with structured pattern extractors and known roster matching.
        """
        cleaned_text = self.clean_text(text)
        results: List[Dict[str, Any]] = []

        # 1. Pattern-based extractors (PHONE, VEHICLE, ACCOUNT, CASE, EVENT, DATE)
        pattern_entities = self.extract_pattern_entities(cleaned_text, source_doc)
        results.extend(pattern_entities)

        # 2. spaCy linguistic NER for PERSON, LOCATION, ORGANIZATION, DATE
        doc = self.nlp(cleaned_text)
        spacy_label_map = {
            "PERSON": "PERSON",
            "GPE": "LOCATION",
            "LOC": "LOCATION",
            "FAC": "LOCATION",
            "ORG": "ORGANIZATION",
            "DATE": "DATE"
        }

        for ent in doc.ents:
            if ent.label_ in spacy_label_map:
                mapped_label = spacy_label_map[ent.label_]
                # Filter out obvious false positives (e.g. single letters or punctuation)
                ent_text = ent.text.strip()
                if len(ent_text) >= 2 and not ent_text.isdigit():
                    results.append({
                        "text": ent_text,
                        "label": mapped_label,
                        "start_char": ent.start_char,
                        "end_char": ent.end_char,
                        "confidence": 0.93 if mapped_label == "PERSON" else 0.90,
                        "source_document": source_doc,
                        "normalized_text": self.normalize_name(ent_text) if mapped_label == "PERSON" else ent_text
                    })

        # 3. Known entity roster matching from database
        if existing_entities:
            for cand in existing_entities:
                cand_name = cand.get("name", "")
                cand_type = cand.get("type", "PERSON").upper()
                cand_id = cand.get("id", "")

                if cand_name and len(cand_name) >= 3:
                    for match in re.finditer(re.escape(cand_name), cleaned_text, re.IGNORECASE):
                        results.append({
                            "text": match.group(0),
                            "label": cand_type,
                            "start_char": match.start(),
                            "end_char": match.end(),
                            "confidence": 0.98,
                            "resolved_id": cand_id,
                            "resolved_name": cand_name,
                            "resolution_status": "EXACT MATCH",
                            "source_document": source_doc,
                            "normalized_text": cand_name
                        })

                # Also match direct IDs like P001, V001, L001, ORG001
                if cand_id and len(cand_id) >= 3:
                    for match in re.finditer(rf"\b{re.escape(cand_id)}\b", cleaned_text):
                        results.append({
                            "text": match.group(0),
                            "label": cand_type,
                            "start_char": match.start(),
                            "end_char": match.end(),
                            "confidence": 0.99,
                            "resolved_id": cand_id,
                            "resolved_name": cand_name,
                            "resolution_status": "EXACT MATCH",
                            "source_document": source_doc,
                            "normalized_text": cand_id
                        })

        # 4. Deduplicate overlapping spans, giving priority to longer or higher-confidence spans
        results.sort(key=lambda x: (x["start_char"], -(x["end_char"] - x["start_char"]), -x.get("confidence", 0.0)))
        deduped: List[Dict[str, Any]] = []
        last_end = -1
        for ent in results:
            if ent["start_char"] >= last_end:
                deduped.append(ent)
                last_end = ent["end_char"]
            elif ent.get("confidence", 0) > deduped[-1].get("confidence", 0) and (ent["end_char"] - ent["start_char"]) >= (deduped[-1]["end_char"] - deduped[-1]["start_char"]):
                deduped[-1] = ent
                last_end = ent["end_char"]

        return deduped

    def resolve_entity(
        self,
        raw_text: str,
        entity_type: str,
        candidate_pool: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Entity Resolution with exact, fuzzy, and similarity scoring.
        Strict Decision-Support Rule:
        - Exact Match (ratio >= 0.92 or exact ID): EXACT MATCH -> auto-links.
        - Moderate Match (0.65 <= ratio < 0.92): POSSIBLE ENTITY MATCH -> flagged for investigator review, NEVER silently auto-merged.
        - Low Match (ratio < 0.65): NEW ENTITY.
        """
        clean_text = raw_text.strip()
        type_norm = entity_type.upper()

        # Candidates matching the same entity type (or polymorphic if unspecified)
        relevant_candidates = [
            c for c in candidate_pool
            if not c.get("type") or c.get("type").upper() == type_norm
        ]
        if not relevant_candidates and type_norm in ["ACCOUNT", "CASE", "EVENT"]:
            relevant_candidates = candidate_pool

        # 1. Direct ID check
        for cand in candidate_pool:
            if cand.get("id") and cand.get("id").upper() == clean_text.upper():
                return {
                    "status": "EXACT MATCH",
                    "resolved_id": cand.get("id"),
                    "resolved_name": cand.get("name"),
                    "similarity_score": 1.0,
                    "confidence": 0.99,
                    "requires_review": False,
                    "candidate_matches": [cand]
                }

        best_cand = None
        best_score = 0.0
        candidate_rankings = []

        norm_input = clean_text.lower()
        if type_norm == "PERSON":
            norm_input = self.normalize_name(clean_text)
        elif type_norm == "PHONE":
            norm_input = self.normalize_phone(clean_text)
        elif type_norm == "VEHICLE":
            norm_input = self.normalize_vehicle(clean_text)
        elif type_norm == "LOCATION":
            norm_input = self.normalize_location(clean_text)
        elif type_norm == "ORGANIZATION":
            norm_input = self.normalize_org(clean_text)

        for cand in relevant_candidates:
            cand_name = cand.get("name", "")
            cand_norm = cand_name.lower()

            if type_norm == "PERSON":
                cand_norm = self.normalize_name(cand_name)
            elif type_norm == "PHONE":
                cand_norm = self.normalize_phone(cand.get("phone", cand_name))
            elif type_norm == "VEHICLE":
                cand_norm = self.normalize_vehicle(cand.get("license_plate", cand_name))
            elif type_norm == "LOCATION":
                cand_norm = self.normalize_location(cand_name)
            elif type_norm == "ORGANIZATION":
                cand_norm = self.normalize_org(cand_name)

            # Check exact normalized match
            if norm_input and cand_norm and norm_input == cand_norm:
                ratio = 1.0
            else:
                ratio = difflib.SequenceMatcher(None, norm_input, cand_norm).ratio()

                # Boost for token containment (e.g. "Marcus Vance" inside "Marcus Vance Jr" or "Ford F-150")
                input_tokens = set(norm_input.split())
                cand_tokens = set(cand_norm.split())
                if input_tokens and cand_tokens:
                    token_overlap = len(input_tokens.intersection(cand_tokens)) / max(len(input_tokens), len(cand_tokens))
                    ratio = max(ratio, 0.4 * ratio + 0.6 * token_overlap)

            if ratio > 0.50:
                candidate_rankings.append({
                    "id": cand.get("id"),
                    "name": cand.get("name"),
                    "type": cand.get("type"),
                    "similarity": round(ratio, 3)
                })

            if ratio > best_score:
                best_score = ratio
                best_cand = cand

        candidate_rankings.sort(key=lambda x: x["similarity"], reverse=True)

        # Apply Decision-Support Thresholds
        if best_score >= 0.92 and best_cand:
            return {
                "status": "EXACT MATCH",
                "resolved_id": best_cand.get("id"),
                "resolved_name": best_cand.get("name"),
                "similarity_score": round(best_score, 2),
                "confidence": round(min(0.98, best_score), 2),
                "requires_review": False,
                "candidate_matches": candidate_rankings[:3]
            }
        elif best_score >= 0.65 and best_cand:
            # Low / moderate confidence match: MUST SURFACE FOR REVIEW - NEVER AUTO-MERGE
            return {
                "status": "POSSIBLE ENTITY MATCH",
                "resolved_id": None,  # Kept unmerged until investigator confirms
                "resolved_name": None,
                "staged_candidate_id": best_cand.get("id"),
                "staged_candidate_name": best_cand.get("name"),
                "similarity_score": round(best_score, 2),
                "confidence": round(best_score, 2),
                "requires_review": True,
                "review_warning": (
                    f"Possible match with {best_cand.get('name')} ({best_cand.get('id')}) "
                    f"— Similarity: {int(best_score * 100)}%. Requires investigator review. Not auto-merged."
                ),
                "candidate_matches": candidate_rankings[:3]
            }
        else:
            return {
                "status": "NEW ENTITY",
                "resolved_id": None,
                "resolved_name": raw_text,
                "similarity_score": round(best_score, 2),
                "confidence": 0.50,
                "requires_review": False,
                "candidate_matches": candidate_rankings[:2]
            }

    def extract_relationships(
        self,
        text: str,
        entities: List[Dict[str, Any]],
        source_doc: str = "document.txt"
    ) -> List[Dict[str, Any]]:
        """
        Extract relationships based on linguistic co-occurrence, spaCy dependency structure,
        and intelligence verb triggers.
        """
        relationships = []
        # Split text into sentences
        doc = self.nlp(text)
        sentences = [sent.text.strip() for sent in doc.sents if len(sent.text.strip()) > 5]

        for sent in sentences:
            # Find entities appearing in this sentence
            sent_entities = []
            for e in entities:
                if e["text"] in sent:
                    sent_entities.append(e)

            if len(sent_entities) >= 2:
                # Detect relationship trigger
                detected_rel = "ASSOCIATED_WITH"
                matched_trigger_str = None
                for rel_type, trig_patterns in RELATIONSHIP_TRIGGERS:
                    for tp in trig_patterns:
                        m = re.search(tp, sent, re.IGNORECASE)
                        if m:
                            detected_rel = rel_type
                            matched_trigger_str = m.group(0)
                            break
                    if matched_trigger_str:
                        break

                # Relate entities in sentence
                for i in range(len(sent_entities) - 1):
                    src = sent_entities[i]
                    tgt = sent_entities[i + 1]

                    # Special type-based inference refinement
                    final_rel = detected_rel
                    if src["label"] == "PERSON" and tgt["label"] == "PHONE":
                        final_rel = "CALLED" if detected_rel in ["CALLED", "ASSOCIATED_WITH"] else detected_rel
                    elif src["label"] == "PERSON" and tgt["label"] == "VEHICLE":
                        final_rel = "USED"
                    elif src["label"] == "PERSON" and tgt["label"] == "LOCATION":
                        final_rel = "VISITED"
                    elif (src["label"] == "ACCOUNT" or tgt["label"] == "ACCOUNT") and detected_rel in ["TRANSFERRED", "ASSOCIATED_WITH"]:
                        final_rel = "TRANSFERRED"
                    elif src["label"] == "PERSON" and tgt["label"] == "PERSON" and detected_rel == "ASSOCIATED_WITH":
                        final_rel = "MET"
                    elif tgt["label"] == "CASE":
                        final_rel = "PART_OF_CASE"

                    relationships.append({
                        "relationship": final_rel,
                        "source_text": src["text"],
                        "source_label": src["label"],
                        "source_id": src.get("resolved_id"),
                        "target_text": tgt["text"],
                        "target_label": tgt["label"],
                        "target_id": tgt.get("resolved_id"),
                        "sentence_snippet": sent.strip()[:200],
                        "confidence": 0.94 if matched_trigger_str else 0.86,
                        "source_document": source_doc
                    })

        return relationships


_nlp_pipeline = None


def get_nlp_pipeline() -> NLPPipeline:
    global _nlp_pipeline
    if _nlp_pipeline is None:
        _nlp_pipeline = NLPPipeline()
    return _nlp_pipeline
