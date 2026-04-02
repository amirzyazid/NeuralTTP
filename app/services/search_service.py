import logging
import numpy as np
from fastembed import TextEmbedding
from app.services.mitre_data import mitre_service

logger = logging.getLogger(__name__)

class SemanticSearchService:
    def __init__(self):
        self.embedding_model = None
        self.technique_embeddings = None
        self.technique_map = []
        
    def _initialize(self):
        # Only build it once
        if self.embedding_model is not None:
            return
            
        logger.info("Initializing AI Semantic Vector Search Engine...")
        logger.info("Loading FastEmbed Local Model (it will download automatically if missing)...")
        self.embedding_model = TextEmbedding()
        
        logger.info("Extracting MITRE techniques for vectorization...")
        techniques = mitre_service.get_techniques()
        
        if not techniques:
            logger.warning("No techniques found. Cannot build search index.")
            return

        documents = []
        for t in techniques:
            desc = t.get("description", "")
            name = t.get("name", "")
            
            # Merging name and description so the AI has context
            doc = f"Technique: {name}\nDetails: {desc}"
            documents.append(doc)
            self.technique_map.append(t)
            
        logger.info(f"Generating vectors for {len(documents)} MITRE techniques. This takes a few seconds...")
        # Generate the N-dimensional embeddings mathematically
        embeddings_list = list(self.embedding_model.embed(documents))
        self.technique_embeddings = np.array(embeddings_list)
        logger.info("Semantic Search Engine is successfully vectorized and ready!")

    def cosine_similarity(self, query_vec, data_matrix):
        """Calculates distance between mathematical vectors."""
        norm_q = np.linalg.norm(query_vec)
        norm_d = np.linalg.norm(data_matrix, axis=1)
        if norm_q == 0:
            return np.zeros(data_matrix.shape[0])
        return np.dot(data_matrix, query_vec) / (norm_q * norm_d)

    def search(self, query: str, top_k: int = 5):
        # We lazy-load the model ONLY when someone actually tries to search!
        self._initialize()
        
        if self.technique_embeddings is None or len(self.technique_map) == 0:
            return []
            
        # 1. Ask the AI to embed the chatbot's string into vector space
        query_vector = list(self.embedding_model.embed([query]))[0]
        
        # 2. Compute similarity against the entire MITRE set mathematically
        similarities = self.cosine_similarity(query_vector, self.technique_embeddings)
        
        # 3. Grab the top matching results
        top_indices = np.argsort(similarities)[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            score = float(similarities[idx])
            results.append({
                "technique": self.technique_map[idx],
                "similarity_score": score
            })
            
        return results

# Singleton 
search_service = SemanticSearchService()
