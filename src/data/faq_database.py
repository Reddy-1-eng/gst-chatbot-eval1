"""
FAQ Database for the Llama Chatbot
Contains structured FAQ data organized by categories
"""

FAQ_DATABASE = {
    "general": [
        {
            "question": "What is your return policy?",
            "answer": "We offer a 30-day return policy for all products. Items must be in original condition with tags attached. Returns are processed within 3-5 business days.",
            "keywords": ["return", "refund", "policy", "exchange"]
        },
        {
            "question": "How can I track my order?",
            "answer": "You can track your order using the tracking number sent to your email. Visit our tracking page and enter your order number for real-time updates.",
            "keywords": ["track", "order", "shipping", "delivery"]
        },
        {
            "question": "What payment methods do you accept?",
            "answer": "We accept all major credit cards (Visa, MasterCard, American Express), PayPal, Apple Pay, and Google Pay.",
            "keywords": ["payment", "credit card", "paypal", "apple pay", "google pay"]
        },
        {
            "question": "How long does shipping take?",
            "answer": "Standard shipping takes 3-5 business days, while express shipping takes 1-2 business days. International shipping may take 7-14 business days.",
            "keywords": ["shipping", "delivery", "time", "express", "standard"]
        },
        {
            "question": "Do you offer customer support?",
            "answer": "Yes! Our customer support team is available 24/7 via live chat, email, and phone. We typically respond within 2 hours.",
            "keywords": ["support", "help", "contact", "customer service"]
        }
    ],
    "technical": [
        {
            "question": "How do I reset my password?",
            "answer": "Click 'Forgot Password' on the login page, enter your email, and follow the instructions in the reset email we'll send you.",
            "keywords": ["password", "reset", "forgot", "login"]
        },
        {
            "question": "What browsers are supported?",
            "answer": "We support Chrome, Firefox, Safari, and Edge. For the best experience, we recommend using the latest version of your browser.",
            "keywords": ["browser", "chrome", "firefox", "safari", "edge", "compatible"]
        },
        {
            "question": "How do I update my profile information?",
            "answer": "Go to 'My Account' > 'Profile Settings' to update your personal information, email, and preferences.",
            "keywords": ["profile", "account", "settings", "update", "information"]
        }
    ],
    "billing": [
        {
            "question": "How do I cancel my subscription?",
            "answer": "You can cancel your subscription anytime from your account settings. Go to 'Billing' > 'Subscription' > 'Cancel Subscription'.",
            "keywords": ["cancel", "subscription", "billing", "unsubscribe"]
        },
        {
            "question": "When will I be charged?",
            "answer": "Billing occurs on the same date each month as your initial subscription. You'll receive an email notification before each charge.",
            "keywords": ["billing", "charge", "payment", "subscription", "date"]
        },
        {
            "question": "Can I get a refund?",
            "answer": "We offer refunds within 7 days of purchase for digital products and 30 days for physical products, subject to our refund policy.",
            "keywords": ["refund", "money back", "return", "policy"]
        }
    ]
}

def get_faq_by_category(category):
    """Get FAQs for a specific category"""
    return FAQ_DATABASE.get(category, [])

def get_all_faqs():
    """Get all FAQs from all categories"""
    all_faqs = []
    for category, faqs in FAQ_DATABASE.items():
        for faq in faqs:
            faq['category'] = category
            all_faqs.append(faq)
    return all_faqs

def search_faqs(query, category=None):
    """Search FAQs by query and optional category"""
    results = []
    query_lower = query.lower()
    
    search_faqs = get_all_faqs() if category is None else get_faq_by_category(category)
    
    for faq in search_faqs:
        # Check question and answer
        if (query_lower in faq['question'].lower() or 
            query_lower in faq['answer'].lower() or
            any(keyword in query_lower for keyword in faq.get('keywords', []))):
            results.append(faq)
    
    return results
