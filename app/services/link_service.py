from urllib.parse import urlparse
from app.db.db import get_supabase
from app.schemas.link import LinkCreate


class LinkService:
    def __init__(self):
        self.supabase = get_supabase()

    def get_favicon_url(self, url: str) -> str:
        """Constructs the Google Favicon service URL"""
        parsed_url = urlparse(url)
        domain = parsed_url.netloc
        return f'https://www.google.com/s2/favicons?domain={domain}&sz=64'

    async def create_relay_links(self, link_data: LinkCreate, user_id: str):
        """
        Takes one URL and title, and creates multiple rows in the links_queue (one for each target device)
        """
        favicon = self.get_favicon_url(str(link_data.url))

        rows_to_insert = [
            {
            'url': str(link_data.url),
            'title': link_data.title or 'New Link',
            'favicon_url': favicon,
            'target_id': str(target_id),
            'sender_id': None,
            'status': 'pending'
            }
            for target_id in link_data.target_ids
        ]  

        response = self.supabase.table('links_queue').insert(rows_to_insert).execute()

        return response.data

link_service = LinkService()