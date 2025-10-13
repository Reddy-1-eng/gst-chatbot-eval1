import json
import random
import re
from typing import Dict, List, Tuple
import numpy as np
from datetime import datetime

class FinancialLLM:
    """
    LLM-powered financial chatbot with domain-specific knowledge
    Simulates fine-tuned model behavior for financial Q&A
    """
    
    def __init__(self):
        self.model_name = "FinancialLLM-v1.0"
        self.confidence_threshold = 0.7
        self.conversation_history = []
        self.financial_knowledge = {}
        self.evaluation_metrics = {
            'total_queries': 0,
            'accurate_responses': 0,
            'average_confidence': 0.0,
            'response_time_ms': []
        }
    
    def initialize(self):
        """Initialize the financial LLM model"""
        print("🔧 Initializing Financial LLM...")
        self.load_financial_knowledge()
        print("✅ Financial LLM initialized successfully!")
    
    def load_financial_knowledge(self):
        """Load domain-specific financial knowledge base"""
        self.financial_knowledge = {
            'investment': {
                'keywords': ['invest', 'portfolio', 'stocks', 'bonds', 'mutual funds', 'etf', 'roi', 'returns'],
                'responses': [
                    "Investment strategies depend on your risk tolerance and time horizon. Diversification across asset classes is key to managing risk.",
                    "Consider your investment goals: are you saving for retirement, a house, or general wealth building? This will guide your asset allocation.",
                    "Dollar-cost averaging can help reduce the impact of market volatility on your investments over time."
                ]
            },
            'budgeting': {
                'keywords': ['budget', 'expenses', 'spending', 'save', 'emergency fund'],
                'responses': [
                    "The 50/30/20 rule is a good starting point: 50% needs, 30% wants, 20% savings and debt repayment.",
                    "Track your expenses for a month to understand your spending patterns before creating a budget.",
                    "An emergency fund of 3-6 months of expenses is crucial for financial security."
                ]
            },
            'retirement': {
                'keywords': ['retirement', '401k', 'ira', 'pension', 'social security'],
                'responses': [
                    "Start retirement planning early to take advantage of compound interest. Even small amounts can grow significantly over time.",
                    "Maximize employer 401(k) matching - it's free money towards your retirement.",
                    "Consider both traditional and Roth retirement accounts based on your current and expected future tax situation."
                ]
            },
            'debt': {
                'keywords': ['debt', 'credit card', 'loan', 'mortgage', 'refinance'],
                'responses': [
                    "Focus on paying off high-interest debt first (avalanche method) or smallest balances first (snowball method) for motivation.",
                    "Consider debt consolidation if it lowers your overall interest rate and monthly payments.",
                    "Maintain a good credit score by paying bills on time and keeping credit utilization below 30%."
                ]
            },
            'insurance': {
                'keywords': ['insurance', 'life insurance', 'health insurance', 'disability'],
                'responses': [
                    "Life insurance is important if others depend on your income. Term life insurance is often more affordable than whole life.",
                    "Health insurance is crucial for protecting against medical expenses. Understand your deductible and out-of-pocket maximums.",
                    "Disability insurance protects your income if you can't work due to illness or injury."
                ]
            }
        }
    
    def generate_response(self, user_message: str) -> str:
        """Generate response using financial domain knowledge"""
        start_time = datetime.now()
        
        # Update metrics
        self.evaluation_metrics['total_queries'] += 1
        
        # Preprocess message
        message_lower = user_message.lower()
        
        # Check for greetings
        if any(greeting in message_lower for greeting in ['hello', 'hi', 'hey', 'good morning', 'good afternoon']):
            response = "Hello! I'm your AI Financial Advisor. I can help you with investments, budgeting, retirement planning, debt management, and insurance questions. What would you like to know?"
        
        # Check for thanks
        elif any(thanks in message_lower for thanks in ['thank', 'thanks', 'appreciate']):
            response = "You're welcome! I'm here to help with all your financial questions. Feel free to ask anything else about personal finance."
        
        # Financial domain matching
        else:
            response = self._match_financial_domain(message_lower)
        
        # Calculate response time
        end_time = datetime.now()
        response_time = (end_time - start_time).total_seconds() * 1000
        self.evaluation_metrics['response_time_ms'].append(response_time)
        
        # Store conversation
        self.conversation_history.append({
            'user': user_message,
            'bot': response,
            'timestamp': datetime.now().isoformat()
        })
        
        return response
    
    def _match_financial_domain(self, message: str) -> str:
        """Match user message to financial domain and generate appropriate response"""
        best_match = None
        max_matches = 0
        
        # Find the domain with most keyword matches
        for domain, data in self.financial_knowledge.items():
            matches = sum(1 for keyword in data['keywords'] if keyword in message)
            if matches > max_matches:
                max_matches = matches
                best_match = domain
        
        if best_match and max_matches > 0:
            # Get a response from the matched domain
            responses = self.financial_knowledge[best_match]['responses']
            response = random.choice(responses)
            
            # Add domain-specific context
            if 'calculate' in message or 'how much' in message:
                response += "\n\nFor specific calculations, please provide the relevant numbers (amount, interest rate, time period) and I'll help you compute the results."
            
            self.evaluation_metrics['accurate_responses'] += 1
            return response
        
        else:
            # Default financial advice
            return self._get_default_financial_response(message)
    
    def _get_default_financial_response(self, message: str) -> str:
        """Provide default financial guidance when no specific domain is matched"""
        default_responses = [
            "I specialize in personal finance advice. Could you be more specific about what aspect of finance you'd like help with? I can assist with investments, budgeting, retirement planning, debt management, or insurance.",
            "That's an interesting financial question. To provide the best advice, could you tell me more about your specific situation or goals?",
            "Personal finance is highly individual. For the most accurate advice, consider consulting with a certified financial planner who can review your complete financial picture."
        ]
        
        # Add calculation help if numbers are mentioned
        if re.search(r'\d+', message):
            return random.choice(default_responses) + "\n\nI notice you mentioned some numbers. If you need help with financial calculations, please specify what you'd like to calculate."
        
        return random.choice(default_responses)
    
    def handle_quick_action(self, action_type: str) -> str:
        """Handle quick action button responses"""
        quick_actions = {
            'cashflow': {
                'title': 'Cash Flow Analysis',
                'response': "Cash flow analysis helps you understand money coming in vs. going out.\n\n📊 **Key Metrics:**\n• Monthly Income\n• Fixed Expenses (rent, utilities, insurance)\n• Variable Expenses (groceries, entertainment)\n• Net Cash Flow (Income - Expenses)\n\n💡 **Tips:**\n• Aim for positive cash flow\n• Track expenses for 3 months to get accurate averages\n• Identify areas where you can reduce spending"
            },
            'budget': {
                'title': 'Budget Optimization',
                'response': "Budget optimization helps maximize your financial efficiency.\n\n🎯 **50/30/20 Rule:**\n• 50% - Needs (housing, utilities, groceries)\n• 30% - Wants (dining out, entertainment)\n• 20% - Savings & Debt Payment\n\n📈 **Optimization Tips:**\n• Review subscriptions monthly\n• Use budgeting apps to track spending\n• Set up automatic transfers to savings"
            },
            'assets': {
                'title': 'Asset Performance Analysis',
                'response': "Asset performance analysis helps evaluate your investment portfolio.\n\n📊 **Key Performance Indicators:**\n• Return on Investment (ROI)\n• Sharpe Ratio (risk-adjusted returns)\n• Portfolio Diversification\n• Asset Allocation Balance\n\n🔍 **Analysis Framework:**\n• Compare against market benchmarks\n• Review quarterly performance\n• Rebalance annually or when allocations drift >5%"
            }
        }
        
        return quick_actions.get(action_type, {}).get('response', 
            "I can help you with cash flow analysis, budget optimization, or asset performance analysis. What would you like to explore?")
    
    def get_confidence_score(self, message: str) -> float:
        """Calculate confidence score for the response"""
        message_lower = message.lower()
        
        # Higher confidence for domain-specific keywords
        total_keywords = 0
        matched_keywords = 0
        
        for domain_data in self.financial_knowledge.values():
            for keyword in domain_data['keywords']:
                total_keywords += 1
                if keyword in message_lower:
                    matched_keywords += 1
        
        if total_keywords > 0:
            base_confidence = matched_keywords / total_keywords
        else:
            base_confidence = 0.5
        
        # Boost confidence for specific financial terms
        financial_terms = ['investment', 'budget', 'retirement', 'insurance', 'debt', 'savings', 'portfolio']
        term_matches = sum(1 for term in financial_terms if term in message_lower)
        
        confidence = min(0.95, base_confidence + (term_matches * 0.1))
        
        # Update average confidence
        if self.evaluation_metrics['total_queries'] > 0:
            current_avg = self.evaluation_metrics['average_confidence']
            total_queries = self.evaluation_metrics['total_queries']
            self.evaluation_metrics['average_confidence'] = ((current_avg * (total_queries - 1)) + confidence) / total_queries
        
        return round(confidence, 2)
    
    def get_evaluation_metrics(self) -> Dict:
        """Get model evaluation metrics"""
        accuracy = 0.0
        if self.evaluation_metrics['total_queries'] > 0:
            accuracy = self.evaluation_metrics['accurate_responses'] / self.evaluation_metrics['total_queries']
        
        avg_response_time = 0.0
        if self.evaluation_metrics['response_time_ms']:
            avg_response_time = np.mean(self.evaluation_metrics['response_time_ms'])
        
        return {
            'model_name': self.model_name,
            'total_queries': self.evaluation_metrics['total_queries'],
            'accuracy': round(accuracy, 3),
            'average_confidence': round(self.evaluation_metrics['average_confidence'], 3),
            'average_response_time_ms': round(avg_response_time, 2),
            'knowledge_domains': list(self.financial_knowledge.keys()),
            'conversation_history_length': len(self.conversation_history)
        }
    
    def fine_tune_simulation(self) -> Dict:
        """Simulate fine-tuning process for demonstration"""
        return {
            'status': 'simulated',
            'base_model': 'LLaMA-2-7B',
            'fine_tuning_dataset': 'financial_qa_10k_samples',
            'training_epochs': 3,
            'learning_rate': 2e-5,
            'validation_accuracy': 0.89,
            'perplexity': 12.4,
            'bleu_score': 0.76
        }