import json
import os
import re
from .schemas import Decision

def _number(pattern: str, text: str, default: float) -> float:
    match = re.search(pattern, text, re.I)
    return float(match.group(1).replace(",", ".")) if match else default

def demo_parse(text: str) -> Decision:
    current = _number(r"(?:prix\s+actuel(?:\s+de)?|actuellement\s+à|à)\s*(\d+(?:[.,]\d+)?)\s*€?", text, 30)
    increase_match = re.search(r"(?:augmente|augmentation|hausse|augmenter)[^\d]{0,20}(\d+(?:[.,]\d+)?)\s*%", text, re.I)
    new = current * (1 + float(increase_match.group(1).replace(",", ".")) / 100) if increase_match else _number(r"(?:nouveau\s+prix|passe\s+à|prix\s+à)\s*(\d+(?:[.,]\d+)?)\s*€?", text, current * 1.10)
    cost = _number(r"(?:coût|cout|achat)(?:\s+unitaire)?\s*(?:de|à|:)?\s*(\d+(?:[.,]\d+)?)", text, 12)
    sales = int(_number(r"(\d+)\s*(?:ventes|unités|articles)\s*(?:par|/)?\s*(?:mois|mensuelles)?", text, 100))
    return Decision(current_price=current, new_price=round(new, 2), unit_cost=cost, monthly_sales=sales,
        elasticity=-1.9, uncertainty=1.09,
        assumptions=["Élasticité moyenne (-1,9) et incertitude (1,09) : hypothèses de démonstration à vérifier.", "La demande suit une élasticité constante, sans saisonnalité ni contrainte de stock."],
        origins={"current_price":"Estimation par défaut" if current == 30 else "Détecté dans le texte", "new_price":"Déduit du pourcentage" if increase_match else "Déduit de la formulation", "unit_cost":"Estimation par défaut" if cost == 12 else "Détecté dans le texte", "monthly_sales":"Estimation par défaut" if sales == 100 else "Détecté dans le texte", "elasticity":"Estimation de démonstration", "uncertainty":"Estimation de démonstration"})

def analyze(text: str) -> tuple[Decision, str]:
    if os.getenv("OPENAI_API_KEY"):
        try:
            from openai import OpenAI
            client = OpenAI()
            response = client.chat.completions.create(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), response_format={"type":"json_object"}, messages=[
                {"role":"system","content":"Extract a price increase decision as JSON matching Decision fields: current_price,new_price,unit_cost,monthly_sales,elasticity,uncertainty. Use defaults 30,33,12,100,-1.9,1.09 only when absent. Include assumptions and missing_fields."},
                {"role":"user","content":text}])
            raw = json.loads(response.choices[0].message.content)
            raw.setdefault("assumptions", []).append("Les valeurs extraites doivent être vérifiées par l'utilisateur.")
            raw.setdefault("origins", {k:"Détecté par IA, à confirmer" for k in ("current_price","new_price","unit_cost","monthly_sales","elasticity","uncertainty")})
            return Decision.model_validate(raw), "LLM OpenAI"
        except Exception:
            pass
    return demo_parse(text), "Mode démonstration (parseur à règles, sans LLM)"
