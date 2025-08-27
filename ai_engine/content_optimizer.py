"""
Content optimization and enhancement utilities
"""
import re
import json
from typing import Dict, List, Tuple, Optional
from .groq_client import get_groq_client


class ContentOptimizer:
    """Optimizes and enhances book content"""
    
    def __init__(self):
        self.groq_client = get_groq_client()
    
    def analyze_content_quality(self, content: str) -> Dict:
        """Analyze content quality metrics"""
        words = content.split()
        sentences = re.split(r'[.!?]+', content)
        paragraphs = content.split('\n\n')
        
        # Basic metrics
        word_count = len(words)
        sentence_count = len([s for s in sentences if s.strip()])
        paragraph_count = len([p for p in paragraphs if p.strip()])
        
        # Average calculations
        avg_words_per_sentence = word_count / max(sentence_count, 1)
        avg_sentences_per_paragraph = sentence_count / max(paragraph_count, 1)
        
        # Readability score (simplified)
        readability_score = self.calculate_readability_score(
            word_count, sentence_count, avg_words_per_sentence
        )
        
        return {
            'word_count': word_count,
            'sentence_count': sentence_count,
            'paragraph_count': paragraph_count,
            'avg_words_per_sentence': round(avg_words_per_sentence, 1),
            'avg_sentences_per_paragraph': round(avg_sentences_per_paragraph, 1),
            'readability_score': readability_score,
            'quality_grade': self.get_quality_grade(readability_score)
        }
    
    def calculate_readability_score(self, word_count: int, sentence_count: int, 
                                   avg_words_per_sentence: float) -> float:
        """Calculate simplified readability score (0-100)"""
        # Simplified Flesch Reading Ease approximation
        if sentence_count == 0:
            return 0
        
        # Penalty for very long sentences
        sentence_penalty = max(0, (avg_words_per_sentence - 15) * 2)
        
        # Base score
        base_score = 100 - sentence_penalty
        
        # Adjust for very short content
        if word_count < 100:
            base_score *= 0.8
        
        return max(0, min(100, base_score))
    
    def get_quality_grade(self, readability_score: float) -> str:
        """Get quality grade based on readability score"""
        if readability_score >= 90:
            return "Excellent"
        elif readability_score >= 80:
            return "Good"
        elif readability_score >= 70:
            return "Fair"
        elif readability_score >= 60:
            return "Poor"
        else:
            return "Very Poor"
    
    def suggest_improvements(self, content: str) -> List[Dict]:
        """Suggest specific improvements for content"""
        suggestions = []
        analysis = self.analyze_content_quality(content)
        
        # Check for long sentences
        if analysis['avg_words_per_sentence'] > 20:
            suggestions.append({
                'type': 'sentence_length',
                'priority': 'high',
                'message': 'Consider breaking down long sentences for better readability.'
            })
        
        # Check for short paragraphs
        if analysis['avg_sentences_per_paragraph'] < 2:
            suggestions.append({
                'type': 'paragraph_length',
                'priority': 'medium',
                'message': 'Consider expanding paragraphs with more detailed explanations.'
            })
        
        # Check for repetitive words
        repetitive_words = self.find_repetitive_words(content)
        if repetitive_words:
            suggestions.append({
                'type': 'word_repetition',
                'priority': 'medium',
                'message': f'Consider varying the use of repeated words: {", ".join(repetitive_words[:3])}'
            })
        
        # Check for passive voice (simplified)
        passive_sentences = self.find_passive_voice(content)
        if len(passive_sentences) > analysis['sentence_count'] * 0.3:
            suggestions.append({
                'type': 'passive_voice',
                'priority': 'low',
                'message': 'Consider using more active voice for engaging writing.'
            })
        
        return suggestions
    
    def find_repetitive_words(self, content: str, threshold: int = 5) -> List[str]:
        """Find words that appear too frequently"""
        words = re.findall(r'\b\w+\b', content.lower())
        word_count = {}
        
        # Skip common words
        common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those', 'you', 'your', 'we', 'our', 'they', 'their', 'it', 'its'}
        
        for word in words:
            if len(word) > 3 and word not in common_words:
                word_count[word] = word_count.get(word, 0) + 1
        
        return [word for word, count in word_count.items() if count >= threshold]
    
    def find_passive_voice(self, content: str) -> List[str]:
        """Find sentences with passive voice (simplified detection)"""
        sentences = re.split(r'[.!?]+', content)
        passive_indicators = ['was', 'were', 'been', 'being', 'is', 'are', 'am']
        passive_sentences = []
        
        for sentence in sentences:
            sentence = sentence.strip().lower()
            if any(indicator in sentence for indicator in passive_indicators):
                if 'by' in sentence:  # Simple passive voice detection
                    passive_sentences.append(sentence)
        
        return passive_sentences
    
    def enhance_content_with_ai(self, content: str, enhancement_type: str = "clarity") -> str:
        """Use AI to enhance content"""
        try:
            prompt = f"""
            Enhance the following content by improving its {enhancement_type}:
            
            {content}
            
            Requirements:
            - Maintain the original message and structure
            - Improve {enhancement_type} and readability
            - Keep the same approximate length
            - Use engaging and professional language
            - Ensure smooth flow between sentences and paragraphs
            """
            
            return self.groq_client.generate_content(prompt)
            
        except Exception as e:
            # Return original content if enhancement fails
            return content
    
    def generate_content_variations(self, content: str, count: int = 3) -> List[str]:
        """Generate variations of the same content"""
        variations = []
        
        styles = [
            "more conversational and engaging",
            "more formal and professional",
            "more creative and expressive"
        ]
        
        for i, style in enumerate(styles[:count]):
            try:
                prompt = f"""
                Rewrite the following content in a {style} style while maintaining the same core message:
                
                {content}
                
                Keep the same approximate length and structure, but adjust the tone and word choice to match the requested style.
                """
                
                variation = self.groq_client.generate_content(prompt)
                variations.append(variation)
                
            except Exception:
                # If AI fails, create a simple variation
                variations.append(self.create_simple_variation(content, i))
        
        return variations
    
    def create_simple_variation(self, content: str, variation_index: int) -> str:
        """Create a simple variation when AI enhancement fails"""
        # Basic synonym replacement for simple variation
        replacements = [
            {'important': 'crucial', 'help': 'assist', 'good': 'excellent'},
            {'understand': 'comprehend', 'show': 'demonstrate', 'use': 'utilize'},
            {'create': 'develop', 'make': 'generate', 'find': 'discover'}
        ]
        
        if variation_index < len(replacements):
            modified_content = content
            for old, new in replacements[variation_index].items():
                modified_content = re.sub(r'\b' + old + r'\b', new, modified_content, flags=re.IGNORECASE)
            return modified_content
        
        return content
    
    def optimize_chapter_structure(self, content: str) -> str:
        """Optimize chapter structure and formatting"""
        # Split content into sections
        sections = content.split('\n\n')
        optimized_sections = []
        
        for section in sections:
            section = section.strip()
            if not section:
                continue
            
            # Ensure proper paragraph structure
            if len(section.split()) < 30:  # Short paragraph
                # Try to expand if it's not a header
                if not section.startswith('#') and not section.isupper():
                    section = self.expand_short_paragraph(section)
            
            optimized_sections.append(section)
        
        return '\n\n'.join(optimized_sections)
    
    def expand_short_paragraph(self, paragraph: str) -> str:
        """Expand short paragraphs with more detail"""
        if len(paragraph.split()) >= 30:
            return paragraph
        
        try:
            prompt = f"""
            Expand the following paragraph to be more detailed and comprehensive while maintaining its core message:
            
            {paragraph}
            
            Make it approximately 50-80 words while keeping the same tone and style.
            """
            
            expanded = self.groq_client.generate_content(prompt)
            return expanded
            
        except Exception:
            # Simple expansion fallback
            sentences = paragraph.split('.')
            if len(sentences) > 1:
                expanded = f"{sentences[0]}. This concept is particularly important because it provides valuable insights. {'. '.join(sentences[1:])}"
                return expanded
            
            return paragraph


# Global content optimizer instance
content_optimizer = None


def get_content_optimizer():
    """Get content optimizer instance"""
    global content_optimizer
    if content_optimizer is None:
        content_optimizer = ContentOptimizer()
    return content_optimizer
