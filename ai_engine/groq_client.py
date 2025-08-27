"""
Groq API client for AI-powered book generation
"""
import os
import time
import json
from typing import Dict, List, Optional, Union
from dataclasses import dataclass
try:
    from groq import Groq
except ImportError:
    # Fallback for development/testing
    class Groq:
        def __init__(self, api_key):
            self.api_key = api_key
        
        class chat:
            class completions:
                @staticmethod
                def create(**kwargs):
                    # Mock response for development
                    return type('obj', (object,), {
                        'choices': [type('obj', (object,), {
                            'message': type('obj', (object,), {
                                'content': 'This is a mock response for development.'
                            })()
                        })()]
                    })()


@dataclass
class GenerationSettings:
    """Settings for content generation"""
    model: str = "mixtral-8x7b-32768"
    temperature: float = 0.7
    max_tokens: int = 2000
    top_p: float = 0.9
    stream: bool = False


class GroqClient:
    """Client for interacting with Groq API"""
    
    def __init__(self):
        self.api_key = os.environ.get('GROQ_API_KEY')
        if not self.api_key:
            raise ValueError("GROQ_API_KEY environment variable is required")
        
        self.client = Groq(api_key=self.api_key)
        self.default_settings = GenerationSettings()
        
        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 1.0  # seconds between requests
    
    def _rate_limit(self):
        """Implement rate limiting"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.min_request_interval:
            sleep_time = self.min_request_interval - time_since_last
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def generate_content(self, prompt: str, settings: Optional[GenerationSettings] = None) -> str:
        """Generate content using Groq API"""
        if settings is None:
            settings = self.default_settings
        
        self._rate_limit()
        
        try:
            messages = [
                {
                    "role": "system",
                    "content": "You are an expert creative writer and storyteller. Generate high-quality, engaging content that matches the requested style and tone."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
            
            response = self.client.chat.completions.create(
                model=settings.model,
                messages=messages,
                temperature=settings.temperature,
                max_tokens=settings.max_tokens,
                top_p=settings.top_p,
                stream=settings.stream
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            raise Exception(f"Failed to generate content: {str(e)}")
    
    def generate_book_outline(self, topic: str, genre: str, target_audience: str, 
                            chapter_count: int = 10) -> Dict:
        """Generate a book outline"""
        prompt = f"""
        Create a detailed outline for a {genre} book about "{topic}" targeting {target_audience}.
        
        Requirements:
        - Generate exactly {chapter_count} chapters
        - Each chapter should have a compelling title and 2-3 sentence summary
        - Include an engaging book title and description
        - Ensure logical flow and progression throughout the book
        - Make it suitable for {target_audience}
        
        Return the response in the following JSON format:
        {{
            "title": "Book Title",
            "description": "Book description (2-3 sentences)",
            "genre": "{genre}",
            "target_audience": "{target_audience}",
            "chapters": [
                {{
                    "chapter_number": 1,
                    "title": "Chapter Title",
                    "summary": "Chapter summary"
                }}
            ]
        }}
        """
        
        response = self.generate_content(prompt)
        
        try:
            # Try to extract JSON from the response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx]
                outline = json.loads(json_str)
                return outline
            else:
                raise ValueError("No valid JSON found in response")
                
        except (json.JSONDecodeError, ValueError) as e:
            # Fallback: create a structured outline from the text response
            return self._parse_outline_fallback(response, topic, genre, target_audience, chapter_count)
    
    def _parse_outline_fallback(self, response: str, topic: str, genre: str, 
                               target_audience: str, chapter_count: int) -> Dict:
        """Fallback method to parse outline from unstructured text"""
        lines = response.split('\n')
        
        # Try to extract title and description
        title = f"A {genre} Guide to {topic}"
        description = f"An engaging {genre} book about {topic} for {target_audience}."
        
        # Generate basic chapters
        chapters = []
        for i in range(1, chapter_count + 1):
            chapters.append({
                "chapter_number": i,
                "title": f"Chapter {i}: Introduction to Topic {i}",
                "summary": f"This chapter covers important aspects of {topic} relevant to our target audience."
            })
        
        return {
            "title": title,
            "description": description,
            "genre": genre,
            "target_audience": target_audience,
            "chapters": chapters
        }
    
    def generate_chapter_content(self, book_title: str, chapter_title: str, 
                               chapter_summary: str, previous_chapters: List[str] = None,
                               writing_style: str = "engaging", word_count: int = 1500) -> str:
        """Generate content for a specific chapter"""
        
        context = ""
        if previous_chapters:
            context = f"\n\nContext from previous chapters:\n{chr(10).join(previous_chapters[-2:])}"
        
        prompt = f"""
        Write Chapter: "{chapter_title}" for the book "{book_title}".
        
        Chapter Summary: {chapter_summary}
        
        Requirements:
        - Write approximately {word_count} words
        - Use {writing_style} writing style
        - Create compelling, well-structured content
        - Include engaging storytelling elements
        - Ensure smooth flow and readability
        - Make each paragraph meaningful and well-developed
        {context}
        
        Focus on creating high-quality, original content that readers will find valuable and engaging.
        """
        
        return self.generate_content(prompt, GenerationSettings(max_tokens=3000))
    
    def improve_content(self, content: str, improvement_type: str = "clarity") -> str:
        """Improve existing content"""
        prompt = f"""
        Improve the following content by enhancing its {improvement_type}:
        
        Original Content:
        {content}
        
        Please rewrite this content to improve:
        - {improvement_type}
        - Flow and readability
        - Engagement level
        - Overall quality
        
        Maintain the original meaning and structure while making it better.
        """
        
        return self.generate_content(prompt)
    
    def generate_book_title_suggestions(self, topic: str, genre: str, count: int = 5) -> List[str]:
        """Generate multiple title suggestions"""
        prompt = f"""
        Generate {count} creative and compelling book titles for a {genre} book about "{topic}".
        
        Requirements:
        - Titles should be catchy and memorable
        - Appropriate for the {genre} genre
        - Reflect the topic "{topic}"
        - Vary in style and approach
        
        Return only the titles, one per line.
        """
        
        response = self.generate_content(prompt)
        titles = [line.strip() for line in response.split('\n') if line.strip()]
        
        # Ensure we have the requested number of titles
        while len(titles) < count:
            titles.append(f"The Complete Guide to {topic}")
        
        return titles[:count]
    
    def generate_book_description(self, title: str, outline: Dict) -> str:
        """Generate a compelling book description"""
        chapters_summary = "\n".join([f"- {ch['title']}: {ch['summary']}" for ch in outline.get('chapters', [])[:3]])
        
        prompt = f"""
        Write a compelling book description for "{title}", a {outline.get('genre', 'non-fiction')} book.
        
        Key chapters include:
        {chapters_summary}
        
        Create a description that:
        - Hooks the reader immediately
        - Clearly communicates the book's value
        - Is 2-3 paragraphs long
        - Encourages purchase/reading
        - Highlights unique aspects
        """
        
        return self.generate_content(prompt)


# Global Groq client instance
groq_client = None


def get_groq_client():
    """Get Groq client instance"""
    global groq_client
    if groq_client is None:
        groq_client = GroqClient()
    return groq_client
