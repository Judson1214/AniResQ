"""Deterministic, species- and severity-aware first aid guidance for animal rescue."""

SPECIES_FIRST_AID = {
    "DOG": {
        "title": "Dog Emergency Stabilization",
        "dos": [
            "Approach slowly from the side; speak in a calm, low voice and avoid direct eye contact.",
            "If bleeding, apply firm, gentle pressure with a clean cloth or sterile gauze for 3-5 minutes.",
            "Keep the dog warm and still; use a flat board or thick blanket as a stretcher if movement is unavoidable.",
        ],
        "donts": [
            "Never give human painkillers (paracetamol, ibuprofen, aspirin) — they are toxic to dogs.",
            "Do not muzzle a dog that is vomiting, having trouble breathing, or unconscious.",
            "Avoid pulling on limbs or lifting by the scruff if a road accident or spinal injury is suspected.",
        ],
    },
    "CAT": {
        "title": "Cat Emergency Stabilization",
        "dos": [
            "Dim lights and reduce noise; wrap the cat gently in a thick towel (burrito wrap) leaving the nose clear.",
            "Place in a ventilated carrier or sturdy cardboard box lined with a soft cloth while awaiting rescue.",
            "Apply gentle pressure with clean gauze to active bleeding without pressing on the chest.",
        ],
        "donts": [
            "Never give human medications or antiseptic creams (especially paracetamol/Dettol) to cats.",
            "Do not force water or food into an injured, shocked, or semiconscious cat.",
            "Do not chase a frightened injured cat into traffic; contain the perimeter first.",
        ],
    },
    "BIRD": {
        "title": "Bird Emergency Stabilization",
        "dos": [
            "Gently place a light cloth over the bird to calm it, then transfer to a dark, ventilated cardboard box.",
            "Keep the box in a quiet, warm place away from pets and direct sunlight.",
            "Handle minimally to prevent fatal stress shock.",
        ],
        "donts": [
            "Never drip water or food into a bird's beak — it can easily enter the windpipe and suffocate it.",
            "Do not attempt to tape or splint a broken wing yourself unless instructed by a vet.",
            "Avoid wire cages where thrashing wings can worsen fractures.",
        ],
    },
    "RABBIT": {
        "title": "Rabbit Emergency Stabilization",
        "dos": [
            "Support both the hindquarters and chest when lifting; rabbits can fracture their spine if they kick.",
            "Keep in a quiet, dim, temperature-controlled box lined with a towel.",
            "Check for heat stress (rapid breathing, hot ears) and move to shade immediately.",
        ],
        "donts": [
            "Never pick a rabbit up by its ears or scruff.",
            "Do not submerge an overheated rabbit in cold water — cool ears gently with a damp cloth.",
            "Avoid loud noises or dog/cat proximity, as rabbits can suffer fatal cardiac shock from fear.",
        ],
    },
    "OTHER": {
        "title": "General Wildlife & Animal Stabilization",
        "dos": [
            "Keep bystanders, vehicles, and other animals at a safe distance.",
            "If safe to approach, provide shade and quiet without cornering the animal.",
            "Note exact landmarks and any visible hazards (power lines, traffic, deep drains) for responders.",
        ],
        "donts": [
            "Do not handle venomous, wild, or aggressively defensive animals bare-handed.",
            "Never offer human food, milk, or medication.",
            "Do not crowd or take flash photos close to the injured animal.",
        ],
    },
}

SEVERITY_PROTOCOL = {
    "CRITICAL": {
        "urgencyLabel": "Life-Threatening — Act Within Minutes",
        "safetyFirst": "Ensure road/traffic safety first. Do not step into active traffic without hazard lights or help.",
        "immediateSteps": [
            "Control heavy bleeding with steady cloth pressure (do not remove soaked gauze; add fresh layers on top).",
            "If unconscious but breathing, keep the head level and airway clear of blood or debris.",
            "If you can safely transport, head to the nearest 24/7 emergency clinic listed below immediately.",
        ],
    },
    "HIGH": {
        "urgencyLabel": "Urgent — Needs Prompt Veterinary Care",
        "safetyFirst": "Injured animals often bite out of pain; protect your hands with thick cloth or gloves.",
        "immediateSteps": [
            "Immobilize the animal in a quiet, shaded spot away from traffic.",
            "Prevent heatstroke or hypothermia by shading from sun or covering lightly with a dry cloth.",
            "Keep a clear path for incoming volunteers or prepare safe transport in a carrier/box.",
        ],
    },
    "MEDIUM": {
        "urgencyLabel": "Moderate — Monitor & Stabilize",
        "safetyFirst": "Maintain a calm perimeter so the animal does not bolt into danger.",
        "immediateSteps": [
            "Offer clean water in a shallow dish only if the animal is alert and sitting upright.",
            "Keep the animal contained or under calm observation until responders arrive.",
        ],
    },
    "LOW": {
        "urgencyLabel": "Non-Critical — Safe Observation",
        "safetyFirst": "Avoid startling the animal or crowding it.",
        "immediateSteps": [
            "Observe from a comfortable distance and note any limping, collar/tag, or behavior changes.",
            "Provide shade and fresh water if safe to do so.",
        ],
    },
}

DISCLAIMER = (
    "First-aid guidance is for temporary stabilization and scene safety only. "
    "It does not replace professional veterinary examination or treatment."
)


def get_first_aid_guidance(species: str = "DOG", severity: str = "HIGH") -> dict:
    sp = (species or "DOG").upper()
    sev = (severity or "HIGH").upper()
    species_guide = SPECIES_FIRST_AID.get(sp, SPECIES_FIRST_AID["OTHER"])
    severity_guide = SEVERITY_PROTOCOL.get(sev, SEVERITY_PROTOCOL["HIGH"])
    return {
        "species": sp if sp in SPECIES_FIRST_AID else "OTHER",
        "severity": sev if sev in SEVERITY_PROTOCOL else "HIGH",
        "title": species_guide["title"],
        "urgencyLabel": severity_guide["urgencyLabel"],
        "safetyFirst": severity_guide["safetyFirst"],
        "immediateSteps": severity_guide["immediateSteps"],
        "dos": species_guide["dos"],
        "donts": species_guide["donts"],
        "disclaimer": DISCLAIMER,
    }
