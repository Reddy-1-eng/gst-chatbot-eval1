import re
import string
from typing import List, Dict

class TextPreprocessor:
    """
    Text preprocessing utilities for financial chatbot
    """
    
    def __init__(self):
        self.financial_abbreviations = {
            'roi': 'return on investment',
            'etf': 'exchange traded fund',
            'ira': 'individual retirement account',
            '401k': '401k retirement plan',
            'apr': 'annual percentage rate',
            'apy': 'annual percentage yield',
            'cd': 'certificate of deposit',
            'hsa': 'health savings account',
            'roth': 'roth retirement account',
            'trad': 'traditional',
            'cc': 'credit card',
            'mtg': 'mortgage',
            'refi': 'refinance',
            'pmi': 'private mortgage insurance'
        }
        
        self.financial_synonyms = {
            'money': ['cash', 'funds', 'capital', 'finances'],
            'save': ['savings', 'saving', 'put away', 'set aside'],
            'invest': ['investment', 'investing', 'put money in'],
            'debt': ['loan', 'owe', 'borrowed money', 'liability'],
            'income': ['salary', 'wages', 'earnings', 'pay'],
            'expense': ['cost', 'spending', 'expenditure', 'outflow']
        }
    
    def preprocess(self, text: str) -> str:
        """
        Main preprocessing function
        """
        # Convert to lowercase
        text = text.lower().strip()
        
        # Expand abbreviations
        text = self._expand_abbreviations(text)
        
        # Clean text
        text = self._clean_text(text)
        
        # Normalize financial terms
        text = self._normalize_financial_terms(text)
        
        return text
    
    def _expand_abbreviations(self, text: str) -> str:
        """Expand common financial abbreviations"""
        words = text.split()
        expanded_words = []
        
        for word in words:
            # Remove punctuation for matching
            clean_word = word.strip(string.punctuation)
            
            if clean_word in self.financial_abbreviations:
                expanded_words.append(self.financial_abbreviations[clean_word])
            else:
                expanded_words.append(word)
        
        return ' '.join(expanded_words)
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep important punctuation
        text = re.sub(r'[^\w\s\.\?\!\$\%\-]', '', text)
        
        # Normalize currency symbols
        text = re.sub(r'\$', 'dollar ', text)
        text = re.sub(r'\%', ' percent', text)
        
        return text.strip()
    
    def _normalize_financial_terms(self, text: str) -> str:
        """Normalize financial terminology"""
        # Handle common variations
        text = re.sub(r'\b401\s*k\b', '401k', text)
        text = re.sub(r'\bk\s*401\b', '401k', text)
        text = re.sub(r'\broth\s+ira\b', 'roth ira', text)
        text = re.sub(r'\btraditional\s+ira\b', 'traditional ira', text)
        
        # Normalize percentage expressions
        text = re.sub(r'(\d+)\s*percent', r'\1%', text)
        text = re.sub(r'(\d+)\s*pct', r'\1%', text)
        
        # Normalize dollar amounts
        text = re.sub(r'dollar\s*(\d+)', r'$\1', text)
        text = re.sub(r'(\d+)\s*dollars?', r'$\1', text)
        
        return text
    
    def extract_financial_entities(self, text: str) -> Dict[str, List]:
        """Extract financial entities from text"""
        entities = {
            'amounts': [],
            'percentages': [],
            'time_periods': [],
            'financial_products': [],
            'financial_concepts': []
        }
        
        # Extract dollar amounts
        amounts = re.findall(r'\$[\d,]+(?:\.\d{2})?', text)
        entities['amounts'] = amounts
        
        # Extract percentages
        percentages = re.findall(r'\d+(?:\.\d+)?%', text)
        entities['percentages'] = percentages
        
        # Extract time periods
        time_patterns = [
            r'\d+\s+(?:year|month|day|week)s?',
            r'(?:annual|monthly|daily|weekly)',
            r'(?:short|long)[\s-]?term'
        ]
        for pattern in time_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            entities['time_periods'].extend(matches)
        
        # Extract financial products
        products = [
            '401k', 'ira', 'roth ira', 'traditional ira', 'etf', 'mutual fund',
            'stock', 'bond', 'cd', 'savings account', 'checking account',
            'credit card', 'mortgage', 'loan', 'insurance'
        ]
        for product in products:
            if product in text.lower():
                entities['financial_products'].append(product)
        
        # Extract financial concepts
        concepts = [
            'budget', 'investment', 'retirement', 'emergency fund', 'debt',
            'credit score', 'interest rate', 'compound interest', 'diversification',
            'risk tolerance', 'asset allocation', 'net worth'
        ]
        for concept in concepts:
            if concept in text.lower():
                entities['financial_concepts'].append(concept)
        
        return entities
    
    def calculate_financial_complexity(self, text: str) -> float:
        """Calculate complexity score of financial text"""
        entities = self.extract_financial_entities(text)
        
        # Base complexity on number of financial terms
        complexity = 0.0
        
        # Weight different types of entities
        weights = {
            'amounts': 0.2,
            'percentages': 0.2,
            'time_periods': 0.1,
            'financial_products': 0.3,
            'financial_concepts': 0.2
        }
        
        for entity_type, entity_list in entities.items():
            complexity += len(entity_list) * weights.get(entity_type, 0.1)
        
        # Normalize to 0-1 scale
        max_complexity = 10.0  # Arbitrary max
        return min(1.0, complexity / max_complexity)
    
    def suggest_clarification(self, text: str) -> List[str]:
        """Suggest clarification questions for ambiguous queries"""
        suggestions = []
        
        # Check for vague terms
        vague_terms = ['best', 'good', 'better', 'should i', 'what about', 'how much']
        if any(term in text.lower() for term in vague_terms):
            suggestions.append("Could you provide more specific details about your financial situation?")
        
        # Check for missing context
        if 'invest' in text.lower() and not any(term in text.lower() for term in ['amount', 'goal', 'timeline']):
            suggestions.append("What's your investment timeline and risk tolerance?")
        
        if 'budget' in text.lower() and not any(term in text.lower() for term in ['income', 'expenses', 'salary']):
            suggestions.append("What's your monthly income and current expenses?")
        
        if 'retirement' in text.lower() and not any(term in text.lower() for term in ['age', 'years', 'when']):
            suggestions.append("What's your current age and when do you plan to retire?")
        
        return suggestions