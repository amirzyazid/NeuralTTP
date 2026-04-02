import logging
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from .mitre_data import mitre_service

logger = logging.getLogger(__name__)

class TfidfSearchService:
    """TF-IDF based semantic-like search for MITRE techniques."""
    
    def __init__(self):
        self.vectorizer = None
        self.technique_vectors = None
        self.technique_map = []
        self.initialized = False
        
    def _initialize(self):
        """Initialize the search engine by vectorizing all techniques."""
        if self.initialized:
            return
        
        try:    
            logger.info("Initializing TF-IDF Search Engine...")
            techniques = mitre_service.get_techniques()
            
            if not techniques:
                logger.warning("No techniques found. Cannot build search index.")
                self.initialized = True
                return

            # Combine technique name and description for better context
            documents = []
            for t in techniques:
                desc = t.get("description", "") or ""
                name = t.get("name", "") or ""
                # Merge name and description
                doc = f"{name} {desc}".strip()
                if doc:  # Only add non-empty documents
                    documents.append(doc)
                    self.technique_map.append(t)
                
            if not documents:
                logger.warning("No valid documents to vectorize.")
                self.initialized = True
                return
                
            logger.info(f"Vectorizing {len(documents)} MITRE techniques using TF-IDF...")
            # Create TF-IDF vectorizer and fit it
            self.vectorizer = TfidfVectorizer(
                max_features=1000,
                lowercase=True,
                stop_words='english',
                ngram_range=(1, 2),
                min_df=1
            )
            self.technique_vectors = self.vectorizer.fit_transform(documents)
            logger.info("TF-IDF Search Engine is ready!")
            self.initialized = True
        except Exception as e:
            logger.error(f"Failed to initialize TF-IDF search: {e}")
            self.initialized = True
            raise

    def cosine_similarity(self, query_vec, data_matrix):
        """Calculates cosine similarity between vectors."""
        try:
            # Convert sparse matrices to dense for reliable computation
            query_array = query_vec.toarray().flatten()
            
            if hasattr(data_matrix, 'toarray'):
                data_array = data_matrix.toarray()
            else:
                data_array = data_matrix
            
            # Compute cosine similarity: normalize by L2 norms
            query_norm = np.linalg.norm(query_array)
            data_norms = np.linalg.norm(data_array, axis=1)
            
            # Avoid division by zero
            if query_norm == 0:
                return np.zeros(data_array.shape[0])
            
            similarities = (data_array @ query_array) / (query_norm * (data_norms + 1e-10))
            return similarities
        except Exception as e:
            logger.error(f"Error computing similarity: {e}")
            return np.zeros(data_matrix.shape[0])

    def search(self, query: str, top_k: int = 5):
        """Search for techniques matching the query using TF-IDF similarity."""
        try:
            self._initialize()
            
            if self.vectorizer is None or len(self.technique_map) == 0:
                logger.warning("Search engine not ready - no techniques available")
                return []
                
            # Vectorize the query using the trained vectorizer
            query_vector = self.vectorizer.transform([query])
            
            # Compute cosine similarity
            similarities = self.cosine_similarity(query_vector, self.technique_vectors)
            
            # Get top K results
            top_indices = np.argsort(similarities)[-top_k:][::-1]
            
            results = []
            for idx in top_indices:
                score = float(similarities[idx])
                # Only include results with some similarity
                if score > 0.0:
                    results.append({
                        "technique": self.technique_map[idx],
                        "similarity_score": score
                    })
                
            return results
        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise

# Singleton instance
tfidf_search_service = TfidfSearchService()
