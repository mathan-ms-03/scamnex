from typing import List
from sqlalchemy.orm import Session

from app.models.orm import ScamCampaign, ThreatIndicator, ThreatReport


def build_relationship_graph(db: Session) -> dict:
    """
    Constructs an evidence-backed scam relationship intelligence graph linking:
    Scam Category -> Scam Campaign -> Message Template / Impersonated Brand -> Threat Indicator / Anonymized Report.
    Strictly separates verification tiers and never exposes private reporter details.
    """
    nodes = []
    edges = []
    seen_nodes = set()

    def add_node(nid: str, label: str, ntype: str, vstatus: str, risk_hint: str, is_demo: bool = False) -> None:
        if nid in seen_nodes:
            return
        seen_nodes.add(nid)
        nodes.append({
            "id": nid,
            "label": label,
            "node_type": ntype,
            "verification_status": vstatus,
            "risk_hint": risk_hint,
            "is_demo_data": is_demo,
        })

    campaigns: List[ScamCampaign] = db.query(ScamCampaign).order_by(ScamCampaign.created_at.desc()).limit(12).all()
    indicators: List[ThreatIndicator] = db.query(ThreatIndicator).order_by(ThreatIndicator.created_at.desc()).limit(30).all()
    verified_reports: List[ThreatReport] = (
        db.query(ThreatReport)
        .filter(ThreatReport.verification_status.in_(["independently_verified", "confirmed_authoritative", "under_review"]))
        .order_by(ThreatReport.created_at.desc())
        .limit(12)
        .all()
    )

    for camp in campaigns:
        camp_id = f"camp:{camp.id}"
        cat_id = f"cat:{camp.scam_category}"
        add_node(cat_id, camp.scam_category, "scam_category", camp.verification_status, camp.severity, camp.is_demo_data)
        add_node(camp_id, camp.title, "campaign", camp.verification_status, camp.severity, camp.is_demo_data)
        edges.append({"source": camp_id, "target": cat_id, "relationship": "belongs_to_category"})

        if camp.impersonated_brand:
            brand_id = f"brand:{camp.impersonated_brand}"
            add_node(brand_id, camp.impersonated_brand, "impersonated_brand", camp.verification_status, "medium", camp.is_demo_data)
            edges.append({"source": camp_id, "target": brand_id, "relationship": "impersonates"})

        if camp.message_pattern:
            pat_id = f"tpl:{camp.slug}"
            add_node(pat_id, camp.message_pattern[:72] + ("..." if len(camp.message_pattern) > 72 else ""), "message_template", camp.verification_status, camp.severity, camp.is_demo_data)
            edges.append({"source": pat_id, "target": camp_id, "relationship": "observed_in_campaign"})

    for ind in indicators:
        ind_id = f"ind:{ind.id}"
        add_node(ind_id, ind.display_value, ind.indicator_type, ind.verification_status, ind.confidence.lower(), ind.is_demo_data)
        if ind.campaign_id:
            edges.append({"source": ind_id, "target": f"camp:{ind.campaign_id}", "relationship": "linked_indicator"})
        else:
            cat_id = f"cat:{ind.scam_category}"
            add_node(cat_id, ind.scam_category, "scam_category", ind.verification_status, "medium", ind.is_demo_data)
            edges.append({"source": ind_id, "target": cat_id, "relationship": "associated_category"})

    for rep in verified_reports:
        rep_id = f"rep:{rep.id}"
        add_node(rep_id, f"{rep.masked_identifier} ({rep.verification_status.replace('_', ' ')})", "community_indicator", rep.verification_status, "medium", False)
        cat_id = f"cat:{rep.threat_category}"
        add_node(cat_id, rep.threat_category, "scam_category", rep.verification_status, "medium", False)
        edges.append({"source": rep_id, "target": cat_id, "relationship": "reported_under"})

    return {
        "nodes": nodes,
        "edges": edges,
        "disclaimer": (
            "Relationships show evidence-backed links and clearly labeled demonstration campaigns. "
            "Items marked 'user_reported' or 'under_review' are unverified submissions and are NOT proof of malicious or criminal activity."
        ),
    }
