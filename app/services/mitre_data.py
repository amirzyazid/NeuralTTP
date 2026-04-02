import requests
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MitreDataService:
    def __init__(self):
        self.url = "https://raw.githubusercontent.com/mitre/cti/master/enterprise-attack/enterprise-attack.json"
        
        # In-memory datasets
        self.groups = []
        self.techniques = []
        self.software = []
        
        # Load immediately
        self._load_data()

    def _load_data(self):
        try:
            logger.info(f"Fetching MITRE Enterprise ATT&CK dataset from {self.url}...")
            response = requests.get(self.url, timeout=30)
            response.raise_for_status()
            data = response.json()
            objects = data.get("objects", [])

            logger.info(f"Loaded {len(objects)} STIX objects. Filtering by type...")

            for obj in objects:
                obj_type = obj.get("type")
                if obj.get("revoked"):
                    continue  # Skip revoked items
                
                # Format to a simpler dict
                external_refs = obj.get("external_references", [])
                
                # Mitre ID is usually the first external dict entry where source_name is mitre-attack
                mitre_id = next((ref.get("external_id") for ref in external_refs if ref.get("source_name") == "mitre-attack"), None)
                web_url = next((ref.get("url") for ref in external_refs if ref.get("url")), None)

                parsed_item = {
                    "id": obj.get("id"),
                    "mitre_id": mitre_id,
                    "name": obj.get("name"),
                    "description": obj.get("description", ""),
                    "url": web_url
                }
                
                # Group (Intrusion Set)
                if obj_type == "intrusion-set":
                    self.groups.append(parsed_item)
                # Technique (Attack Pattern)
                elif obj_type == "attack-pattern":
                    self.techniques.append(parsed_item)
                # Software (Malware / Tool)
                elif obj_type in ("malware", "tool"):
                    parsed_item["software_type"] = obj_type
                    self.software.append(parsed_item)
                    
            logger.info(f"Successfully loaded: {len(self.groups)} Groups, {len(self.techniques)} Techniques, {len(self.software)} Software.")
        except Exception as e:
            logger.error(f"Failed to load MITRE data: {e}")
            raise

    def get_groups(self):
        return self.groups

    def get_group(self, group_id: str):
        for g in self.groups:
            if g["id"] == group_id or g["mitre_id"] == group_id:
                return g
        return None

    def get_techniques(self):
        return self.techniques

    def get_technique(self, technique_id: str):
        for t in self.techniques:
            if t["id"] == technique_id or t["mitre_id"] == technique_id:
                return t
        return None
        
    def get_software(self):
        return self.software

    def get_single_software(self, software_id: str):
        for s in self.software:
            if s["id"] == software_id or s["mitre_id"] == software_id:
                return s
        return None

# Singleton instance
mitre_service = MitreDataService()
