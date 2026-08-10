"""OpenAlex API client for discovering research papers."""
import os
import requests
from typing import List, Dict, Optional


class OpenAlexClient:
    """Client for interacting with OpenAlex API."""
    
    BASE_URL = "https://api.openalex.org"
    
    def __init__(self, email: Optional[str] = None):
        """Initialize OpenAlex client.
        
        Args:
            email: Your email for polite pool (gets faster rate limits)
        """
        self.email = email or os.getenv('OPENALEX_EMAIL', 'your-email@example.com')
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': f'ResearchLearningAssistant ({self.email})'
        })
    
    def search_works(self, query: str, limit: int = 20, filters: Optional[Dict] = None) -> List[Dict]:
        """Search for research papers/works.
        
        Args:
            query: Search query string
            limit: Maximum number of results (default 20)
            filters: Optional filters (e.g., {'publication_year': '2020-2024'})
        
        Returns:
            List of work objects
        """
        params = {
            'search': query,
            'per-page': min(limit, 200),  # API max is 200
            'mailto': self.email
        }
        
        # Add filters if provided
        if filters:
            filter_str = ','.join([f"{k}:{v}" for k, v in filters.items()])
            params['filter'] = filter_str
        
        try:
            response = self.session.get(f"{self.BASE_URL}/works", params=params)
            response.raise_for_status()
            data = response.json()
            return data.get('results', [])
        except requests.RequestException as e:
            print(f"Error searching OpenAlex: {e}")
            return []
    
    def get_work(self, work_id: str) -> Optional[Dict]:
        """Get detailed information about a specific work.
        
        Args:
            work_id: OpenAlex work ID (e.g., 'W2741809807' or full URL)
        
        Returns:
            Work object or None if not found
        """
        # Handle both short IDs and full URLs
        if work_id.startswith('http'):
            url = work_id
        else:
            if not work_id.startswith('W'):
                work_id = f"W{work_id}"
            url = f"{self.BASE_URL}/works/{work_id}"
        
        try:
            response = self.session.get(url, params={'mailto': self.email})
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching work {work_id}: {e}")
            return None
    
    def get_related_works(self, work_id: str, limit: int = 10) -> List[Dict]:
        """Get papers related to a specific work (via citations).
        
        Args:
            work_id: OpenAlex work ID
            limit: Maximum number of results
        
        Returns:
            List of related work objects
        """
        work = self.get_work(work_id)
        if not work:
            return []
        
        # Get papers that cite this work
        params = {
            'filter': f"cites:{work_id}",
            'per-page': min(limit, 200),
            'mailto': self.email,
            'sort': 'cited_by_count:desc'  # Most cited first
        }
        
        try:
            response = self.session.get(f"{self.BASE_URL}/works", params=params)
            response.raise_for_status()
            data = response.json()
            return data.get('results', [])
        except requests.RequestException as e:
            print(f"Error fetching related works: {e}")
            return []
    
    def search_by_topic(self, topic: str, limit: int = 20) -> List[Dict]:
        """Search papers by topic/concept.
        
        Args:
            topic: Topic name or concept
            limit: Maximum number of results
        
        Returns:
            List of work objects
        """
        return self.search_works(query=topic, limit=limit)
    
    @staticmethod
    def format_work(work: Dict) -> Dict:
        """Format OpenAlex work object for database storage.
        
        Args:
            work: Raw OpenAlex work object
        
        Returns:
            Formatted dict for Paper model
        """
        # Extract authors
        authors = []
        for authorship in work.get('authorships', []):
            author = authorship.get('author', {})
            if author.get('display_name'):
                authors.append(author['display_name'])
        
        # Extract topics
        topics = []
        for topic in work.get('topics', []):
            if topic.get('display_name'):
                topics.append(topic['display_name'])
        
        # Get DOI and URL
        doi = work.get('doi', '').replace('https://doi.org/', '') if work.get('doi') else None
        url = work.get('primary_location', {}).get('landing_page_url') or work.get('doi', '')
        
        return {
            'openalex_id': work['id'].split('/')[-1],  # Extract W12345 from URL
            'title': work.get('title', 'Untitled'),
            'authors': ', '.join(authors) if authors else 'Unknown',
            'abstract': work.get('abstract', '') or work.get('abstract_inverted_index', ''),
            'publication_year': work.get('publication_year'),
            'doi': doi,
            'url': url,
            'cited_by_count': work.get('cited_by_count', 0),
            'topics': ', '.join(topics[:5]) if topics else ''  # First 5 topics
        }