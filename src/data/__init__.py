"""
Data package for FAQ Chatbot
"""

from .faq_database import FAQ_DATABASE, get_faq_by_category, get_all_faqs, search_faqs

__all__ = ['FAQ_DATABASE', 'get_faq_by_category', 'get_all_faqs', 'search_faqs']
