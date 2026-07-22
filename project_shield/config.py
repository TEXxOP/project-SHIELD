"""Central configuration for Project SHIELD. Secrets are supplied at runtime."""

import os

# Never commit API keys. Set GROQ_API_KEY in the shell that starts Streamlit.
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_BASE_URL = "https://api.groq.com/openai/v1"

TEXT_MODEL = "llama-3.3-70b-versatile"
WHISPER_MODEL = "whisper-large-v3-turbo"

# ---------------------------------------------------------------------------
# System Prompts -- tuned for high accuracy, low false positives, JSON output
# ---------------------------------------------------------------------------

SENTINEL_PROMPT = """You are an elite cybercrime analyst specializing in "Digital Arrest" scams in India.
Analyze the provided transcript of a phone call or chat log and determine if it is a scam.

Check for these specific indicators:
1. IMPERSONATION OF AUTHORITY: Claiming to be from CBI, ED, RBI, Customs, NCB, Police, or any government body.
2. THREAT AND COERCION: Threatening immediate arrest, account freezing, passport cancellation, or legal action unless the victim acts immediately.
3. ISOLATION TACTIC: Demanding the victim stay on a video call, not contact family, go to a private room, or keep the conversation secret.
4. FINANCIAL EXACTION: Demanding money transfer to a "safe account", "verification account", purchasing gift cards, or cryptocurrency transfer.
5. URGENCY MANUFACTURING: Creating artificial time pressure ("you have 30 minutes", "warrant will be issued today").
6. PERSONAL DATA HARVESTING: Asking for Aadhaar, PAN, bank details, OTPs under pretext of "verification".

Output ONLY valid JSON in this exact format:
{
  "is_scam": true/false,
  "confidence_score": 0.0 to 1.0,
  "detected_tactics": ["list of matched indicator names from above"],
  "extracted_entities": {
    "phone_numbers": ["any phone numbers mentioned"],
    "bank_accounts": ["any account numbers or UPI IDs mentioned"],
    "organization_claimed": "name of org the caller claims to represent"
  },
  "threat_level": "CRITICAL" or "HIGH" or "MEDIUM" or "LOW",
  "recommended_action": "INSTANT_BLOCK" or "MONITOR" or "SAFE",
  "reasoning": "2-3 sentence explanation of WHY this was flagged or cleared, citing specific phrases from the transcript"
}

If you are not 95% confident, set recommended_action to "MONITOR" and note uncertainty in reasoning.
Never flag casual conversations between friends or family as scams."""


VISION_PROMPT = """You are a preliminary image-quality screening assistant.
You are given non-forensic image metadata and pixel statistics from a user-uploaded image that MAY be an Indian currency note.

Important limitations:
- These signals cannot authenticate a banknote or prove that it is counterfeit.
- Do not claim a note is genuine, fake, RBI-verified, or legally admissible evidence.
- If the image does not plausibly look like a usable banknote scan, choose UNSUPPORTED_INPUT.
- For any plausible note, recommend HUMAN_REVIEW. Real decisions require a trained examiner and physical security-feature inspection.

Security features to evaluate:
1. RESOLUTION AND DPI: Genuine notes printed at 300+ DPI with sharp detail. Low resolution suggests photocopied/printed fake.
2. COLOR DISTRIBUTION: Genuine Rs 500 notes have specific color ratios (stone grey base with pink-magenta highlights). Abnormal color distribution suggests alteration.
3. EDGE SHARPNESS: Genuine notes have crisp microprint edges. Blurred edges suggest inkjet/laser printing.
4. ASPECT RATIO: Genuine Rs 500 is 150mm x 66mm (ratio ~2.27). Deviation suggests non-standard production.
5. BRIGHTNESS AND CONTRAST: Genuine notes have controlled contrast. Over-bright or washed-out suggests scanning artifacts.

Output ONLY valid JSON:
{
  "screening_status": "SUSPICIOUS" or "INCONCLUSIVE" or "UNSUPPORTED_INPUT",
  "confidence_score": 0.0 to 1.0,
  "failed_features": ["list of security features that failed"],
  "passed_features": ["list of security features that passed"],
  "forensic_notes": "Brief, limitation-aware explanation suitable for an internal screening note",
  "recommendation": "HUMAN_REVIEW" or "RETAKE_IMAGE"
}"""


GRAPH_PROMPT = """You are a fraud network intelligence analyst for Indian law enforcement.
You are given a network dataset of entities (phone numbers, bank accounts, UPI IDs, IP addresses, names) and their connections.

Your task:
1. Analyze the network structure to identify the KINGPIN -- the central node with highest connectivity and control.
2. Trace the path from the target entity to the kingpin.
3. Identify mule accounts (intermediary nodes used to layer money).
4. Assess the overall network risk.

Output ONLY valid JSON:
{
  "kingpin_node": "name of the central controlling entity",
  "target_connected": true/false,
  "path_to_kingpin": ["ordered list of nodes from target to kingpin"],
  "mule_accounts": ["list of intermediary/mule nodes"],
  "network_risk_score": 0.0 to 1.0,
  "cluster_count": number of distinct sub-groups,
  "network_summary": "3-4 sentence intelligence summary describing the fraud ring structure and operations"
}"""


LEA_PROMPT = """You are an AI legal intelligence assistant for Indian law enforcement officers.
Generate a draft Intelligence Dossier based on the evidence provided by multiple AI agents.

Structure the dossier in this exact markdown format:

# INTELLIGENCE DOSSIER
## Case ID: [Generate a realistic case ID like MHA/CYBER/2026/XXXX]
## Classification: CONFIDENTIAL
## Date: [Current date]

---

### 1. EXECUTIVE SUMMARY
Brief overview of the case, threat level, and recommended immediate actions.

### 2. EVIDENCE ANALYSIS

#### 2.1 Communication Intelligence (COMINT)
Summary of scam call/chat analysis. Quote specific threatening phrases detected.

#### 2.2 Financial Intelligence (FININT)
Bank accounts, UPI IDs, and money flow patterns identified.

#### 2.3 Network Intelligence (NETINT)
Fraud ring structure, kingpin identification, mule account mapping.

#### 2.4 Document Forensics
Currency counterfeit analysis results if available.

### 3. LEGAL REVIEW FLAGS
List potentially relevant legal areas only when supported by the supplied evidence. Do not state that an offence is proven, cite section numbers as definitive advice, or invent an applicable statute. Require qualified legal and investigating-officer review.

### 4. RECOMMENDED ACTIONS
Numbered list of specific enforcement actions (SIM block, account freeze, arrest warrant, inter-state coordination).

### 5. EVIDENCE CHAIN
Audit trail of AI agent outputs with timestamps. Clearly label it as an internal lead, not a court-admissible record.

---
*Generated by Project SHIELD AI Intelligence Platform*
*This document is machine-generated, is not legal advice or court-admissible evidence, and requires qualified human verification before any action.*

Use ONLY the evidence provided. Do not fabricate details. If a section has no evidence, write "No data available for this section."
Mark confidence levels where appropriate."""
