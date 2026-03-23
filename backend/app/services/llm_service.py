"""
CogniSurv - AI Causal Explanation Service
Generates causal explanations for district risk scores using
rule-based epidemiological reasoning. No external API required.
"""
import asyncio
import logging
from typing import AsyncGenerator, Dict

logger = logging.getLogger(__name__)


def _get_risk_label(score: float) -> str:
    if score >= 80: return "critically high"
    if score >= 60: return "high"
    if score >= 40: return "moderate"
    return "low"


def _get_roc_phrase(roc: float) -> str:
    if roc >= 6:  return "rapidly escalating"
    if roc >= 3:  return "escalating"
    if roc > 0:   return "slowly rising"
    if roc == 0:  return "stable"
    return "improving"


def _generate_explanation(district: Dict, plain_english: bool = False) -> str:
    name      = district.get("name", "This district")
    state     = district.get("state", "")
    score     = district.get("risk_score", 0)
    roc       = district.get("rate_of_change", 0)
    rtype     = district.get("risk_type", "mat")
    drivers   = district.get("drivers", [])
    plain_txt = district.get("plain_english", "")
    ai_txt    = district.get("ai_explanation", "")

    if plain_english and plain_txt:
        return plain_txt
    if ai_txt:
        return ai_txt

    if not drivers:
        return f"{name}, {state} has a composite risk score of {score}/100."

    focus      = "maternal mortality" if rtype == "mat" else "anemia"
    risk_lbl   = _get_risk_label(score)
    roc_phrase = _get_roc_phrase(roc)
    d0 = drivers[0] if len(drivers) > 0 else None
    d1 = drivers[1] if len(drivers) > 1 else None
    d2 = drivers[2] if len(drivers) > 2 else None

    if plain_english:
        txt = f"{name} has {risk_lbl} {focus} risk"
        if d0:
            txt += f", with {d0['name'].lower()} at {d0['val']} being the biggest problem"
        txt += f". Risk is {roc_phrase}"
        if roc > 0:
            txt += f" at +{roc} points per month"
        txt += ". "
        if score >= 80:
            txt += "This district needs urgent health intervention."
        elif score >= 60:
            txt += "Targeted intervention is needed soon."
        elif score < 40:
            txt += "This district can serve as a model for others."
        else:
            txt += "Early action can prevent this from getting worse."
        return txt

    parts = []
    parts.append(
        f"{focus.capitalize()} risk is {roc_phrase} in {name}, {state} "
        f"(composite score: {score}/100)."
    )

    if d0 and d1:
        parts.append(
            f"Primary drivers are {d0['name'].lower()} at {d0['val']} "
            f"and {d1['name'].lower()} at {d1['val']}."
        )
    elif d0:
        parts.append(f"The primary driver is {d0['name'].lower()} at {d0['val']}.")

    if d2:
        parts.append(
            f"{d2['name']} at {d2['val']} further compounds the risk, "
            f"creating compounding barriers to safe outcomes."
        )

    if roc >= 6:
        parts.append(
            f"The district is escalating rapidly at +{roc} points per month "
            f"and requires immediate public health intervention."
        )
    elif roc >= 3:
        parts.append(
            f"Risk is escalating at +{roc} points per month — "
            f"targeted intervention is needed before the situation worsens."
        )
    elif roc < 0:
        parts.append(
            f"Risk is improving at {roc} points per month, "
            f"indicating that current programs are having a measurable effect."
        )

    return " ".join(parts)


class LLMService:
    """
    Causal explanation service using rule-based epidemiological reasoning.
    Generates structured explanations from district risk features.
    """

    async def stream_explanation(
        self, district: Dict, plain_english: bool = False
    ) -> AsyncGenerator[str, None]:
        """Stream explanation word by word for the typing animation effect."""
        try:
            explanation = _generate_explanation(district, plain_english)
            words = explanation.split(" ")
            for i, word in enumerate(words):
                chunk = word + (" " if i < len(words) - 1 else "")
                yield chunk
                await asyncio.sleep(0.04)
        except Exception as e:
            logger.error(f"Explanation generation error: {e}")
            yield district.get("ai_explanation", "Explanation unavailable.")

    async def generate_explanation(
        self, district: Dict, plain_english: bool = False
    ) -> str:
        chunks = []
        async for chunk in self.stream_explanation(district, plain_english):
            chunks.append(chunk)
        return "".join(chunks)
