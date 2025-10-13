"""
FAQ Matching Utilities
Handles FAQ database searching and matching logic
"""

from typing import List, Dict, Tuple, Optional
from difflib import SequenceMatcher
import re

class FAQMatcher:
    """Handles FAQ matching and similarity scoring"""
    
    def __init__(self, similarity_threshold: float = 0.3):
        self.similarity_threshold = similarity_threshold
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two texts"""
        return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()
    
    def find_best_match(self, query: str, faqs: List[Dict]) -> Tuple[Optional[Dict], float]:
        """Find the best matching FAQ for a query"""
        best_match = None
        best_score = 0
        
        for faq in faqs:
            # Calculate similarity with question
            question_score = self.calculate_similarity(query, faq['question'])
            
            # Calculate similarity with answer
            answer_score = self.calculate_similarity(query, faq['answer'])
            
            # Check keyword matches
            keyword_score = self._calculate_keyword_score(query, faq.get('keywords', []))
            
            # Combined score (weighted)
            combined_score = (question_score * 0.5 + answer_score * 0.3 + keyword_score * 0.2)
            
            if combined_score > best_score:
                best_score = combined_score
                best_match = faq
        
        # Only return if above threshold
        if best_score >= self.similarity_threshold:
            return best_match, best_score
        
        return None, best_score
    
    def _calculate_keyword_score(self, query: str, keywords: List[str]) -> float:
        """Calculate score based on keyword matches"""
        if not keywords:
            return 0
        
        query_words = set(query.lower().split())
        keyword_matches = sum(1 for keyword in keywords if keyword.lower() in query_words)
        
        return keyword_matches / len(keywords)
    
    def extract_keywords(self, text: str) -> List[str]:
        """Extract potential keywords from text"""
        # Simple keyword extraction (can be enhanced with NLP)
        words = re.findall(r'\b\w+\b', text.lower())
        
        # Filter out common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should'}
        
        keywords = [word for word in words if word not in stop_words and len(word) > 2]
        return keywords[:10]  # Return top 10 keywords
    
    def suggest_similar_questions(self, query: str, faqs: List[Dict], limit: int = 3) -> List[Dict]:
        """Suggest similar questions based on the query"""
        suggestions = []
        
        for faq in faqs:
            score = self.calculate_similarity(query, faq['question'])
            if score > 0.2:  # Lower threshold for suggestions
                suggestions.append({
                    'question': faq['question'],
                    'score': score
                })
        
        # Sort by score and return top suggestions
        suggestions.sort(key=lambda x: x['score'], reverse=True)
        return suggestions[:limit]
