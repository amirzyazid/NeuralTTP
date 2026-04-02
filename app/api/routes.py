from fastapi import APIRouter, HTTPException
from typing import List
from app.services.mitre_data import mitre_service
from app.models import SearchQuery, SearchResult
from app.services.search_service import search_service

router = APIRouter()

@router.get("/groups", tags=["Groups"])
def list_groups():
    """Retrieve all MITRE ATT&CK Threat Groups (Intrusion Sets)."""
    return {"count": len(mitre_service.get_groups()), "data": mitre_service.get_groups()}

@router.get("/groups/{group_id}", tags=["Groups"])
def get_group(group_id: str):
    """Retrieve details for a specific Threat Group by STIX ID or MITRE ID (e.g. G0016)."""
    group = mitre_service.get_group(group_id)
    if not group:
        raise HTTPException(status_code=404, detail="Threat group not found.")
    return group

@router.get("/techniques", tags=["Techniques"])
def list_techniques():
    """Retrieve all MITRE ATT&CK Techniques (Attack Patterns)."""
    return {"count": len(mitre_service.get_techniques()), "data": mitre_service.get_techniques()}

@router.get("/techniques/{technique_id}", tags=["Techniques"])
def get_technique(technique_id: str):
    """Retrieve details for a specific Technique by STIX ID or MITRE ID (e.g. T1566)."""
    technique = mitre_service.get_technique(technique_id)
    if not technique:
        raise HTTPException(status_code=404, detail="Technique not found.")
    return technique

@router.get("/software", tags=["Software"])
def list_software():
    """Retrieve all MITRE ATT&CK Software (Malware and Tools)."""
    return {"count": len(mitre_service.get_software()), "data": mitre_service.get_software()}

@router.get("/software/{software_id}", tags=["Software"])
def get_software(software_id: str):
    """Retrieve details for a specific piece of Software by STIX ID or MITRE ID (e.g. S0154)."""
    software = mitre_service.get_single_software(software_id)
    if not software:
        raise HTTPException(status_code=404, detail="Software not found.")
    return software

@router.post("/search/techniques", tags=["Smart Analytics"], response_model=List[SearchResult])
def search_techniques(body: SearchQuery):
    """
    **AI Semantic Vector Search for Chatbots**
    
    Submit unstructured natural language text describing attack symptoms (e.g., 'files were encrypted into .locked and a bitcoin ransom note was dropped') to instantly fetch the most mathematically relevant MITRE techniques.
    
    *Note: The very first time this endpoint is struck, the server will briefly pause to vectorize the entire MITRE database. All subsequent requests are extremely fast.*
    """
    results = search_service.search(body.query, body.top_k)
    return results
