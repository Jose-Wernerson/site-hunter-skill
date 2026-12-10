"""
Build lead rows from scan results for CRM/email use.
"""


def export_leads(scans: list) -> list:
    """
    Extract leads-ready data for CRM/email.
    Only high-opportunity prospects.
    """
    leads = []
    for scan in scans:
        # Only export high-opportunity or problematic sites
        opp = scan.get("opportunity_score") or 0
        score = scan.get("score") or 0

        if opp < 40 and score <= 60:
            continue  # Not a good lead

        phones = scan.get("phones", [])
        emails = scan.get("emails", [])

        site_down = bool(scan.get("site_down"))

        # Must have at least one contact method — except offline sites, which
        # are top leads; their contact is on the Google Business Profile.
        if not phones and not emails and not site_down:
            continue

        lead = {
            "domain": scan["domain"],
            "opportunity_score": opp,
            "technical_score": score,
            "contact_email": emails[0] if emails else None,
            "contact_phone": phones[0] if phones else None,
            "whatsapp": _extract_whatsapp(phones),
            "cms": scan.get("cms_detected"),
            "screenshot": scan.get("screenshot_path"),
            "scan_id": scan.get("id"),
            "url": f"https://{scan['domain']}",
            "observacao": _lead_note(scan),
        }
        leads.append(lead)

    # Sort by opportunity descending
    leads.sort(key=lambda x: x["opportunity_score"], reverse=True)
    return leads


def _lead_note(scan: dict) -> str:
    if scan.get("site_down"):
        if scan["domain"].endswith((".negocio.site", ".business.site")):
            return "Site do Google desativado em 2024: empresa sem site. Contato pelo Google Maps."
        return "Site fora do ar. Contato pelo Google Maps ou redes sociais."
    problems = sorted(scan.get("problems", []), key=lambda p: p.get("score", 0), reverse=True)
    return "; ".join(p.get("check", "") for p in problems[:3])


def _extract_whatsapp_link(phones: list) -> str:
    """wa.me link: digits only, with country code (wa.me/5585999452221)."""
    if not phones:
        return ""
    digits = "".join(c for c in phones[0] if c.isdigit())
    if not digits.startswith("55") or len(digits) not in (12, 13):
        digits = "55" + digits
    if len(digits) not in (12, 13):
        return ""
    return f"https://wa.me/{digits}"


def _extract_whatsapp(phones: list) -> str:
    """Return WhatsApp link."""
    return _extract_whatsapp_link(phones)
