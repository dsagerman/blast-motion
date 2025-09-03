import requests
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import streamlit as st
from config import (
    BLAST_USERNAME, BLAST_PASSWORD, AUTH_ENDPOINT, 
    INSIGHTS_TEAM_ENDPOINT, INSIGHTS_INDIVIDUAL_ENDPOINT,
    DEFAULT_PER_PAGE, DEFAULT_PAGE
)

class BlastMotionAPI:
    """Client for interacting with the Blast Motion API"""
    
    def __init__(self):
        self.token = None
        self.session = requests.Session()
        
    def authenticate(self) -> bool:
        """Authenticate with the Blast Motion API and get JWT token"""
        if not BLAST_USERNAME or not BLAST_PASSWORD:
            st.error("Please set BLAST_USERNAME and BLAST_PASSWORD environment variables")
            return False
            
        try:
            response = self.session.post(
                AUTH_ENDPOINT,
                data={
                    'username': BLAST_USERNAME,
                    'password': BLAST_PASSWORD
                }
            )
            response.raise_for_status()
            
            data = response.json()
            self.token = data.get('token')
            
            if self.token:
                # Set authorization header for future requests
                self.session.headers.update({
                    'Authorization': f'Bearer {self.token}'
                })
                return True
            else:
                st.error("Failed to get authentication token")
                return False
                
        except requests.exceptions.RequestException as e:
            st.error(f"Authentication failed: {str(e)}")
            return False
    
    def _make_request(self, url: str, params: Dict[str, Any] = None) -> Optional[Dict]:
        """Make authenticated request to the API"""
        if not self.token:
            if not self.authenticate():
                return None
                
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"API request failed: {str(e)}")
            return None
    
    def get_team_insights(self, 
                         start_date: str, 
                         end_date: str,
                         academy_id: Optional[str] = None,
                         page: int = DEFAULT_PAGE,
                         per_page: int = DEFAULT_PER_PAGE,
                         sort_by: Optional[str] = None,
                         order: Optional[str] = None) -> Optional[Dict]:
        """
        Get team insights data
        
        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            academy_id: Optional academy ID
            page: Page number
            per_page: Results per page
            sort_by: Field to sort by
            order: Sort order ('asc' or 'desc')
        """
        params = {
            'date[]': [start_date, end_date],
            'page': page,
            'per_page': per_page,
            'roster': 'all',
            'search': ''
        }
        
        if academy_id:
            params['academy_id'] = academy_id
        if sort_by:
            params['sort_by'] = sort_by
        if order:
            params['order'] = order
            
        return self._make_request(INSIGHTS_TEAM_ENDPOINT, params)
    
    def get_individual_insights(self, 
                               user_id: int,
                               start_date: str, 
                               end_date: str,
                               academy_id: Optional[str] = None,
                               page: int = DEFAULT_PAGE,
                               per_page: int = DEFAULT_PER_PAGE,
                               sort_by: Optional[str] = None,
                               order: Optional[str] = None,
                               videos_only: Optional[bool] = None) -> Optional[Dict]:
        """
        Get individual player insights data
        
        Args:
            user_id: Player ID from team insights
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            academy_id: Optional academy ID
            page: Page number
            per_page: Results per page
            sort_by: Field to sort by
            order: Sort order ('asc' or 'desc')
            videos_only: Filter for actions with videos only
        """
        url = f"{INSIGHTS_INDIVIDUAL_ENDPOINT}/{user_id}/metrics"
        
        params = {
            'date[]': [start_date, end_date],
            'page': page,
            'per_page': per_page
        }
        
        if academy_id:
            params['academy_id'] = academy_id
        if sort_by:
            params['sort_by'] = sort_by
        if order:
            params['order'] = order
        if videos_only is not None:
            params['videos_only'] = str(videos_only).lower()
            
        return self._make_request(url, params)
    
    def get_all_team_data(self, 
                         start_date: str, 
                         end_date: str,
                         academy_id: Optional[str] = None) -> List[Dict]:
        """Get all team data by paginating through all pages"""
        all_data = []
        page = 1
        
        while True:
            response = self.get_team_insights(
                start_date=start_date,
                end_date=end_date,
                academy_id=academy_id,
                page=page,
                per_page=100  # Get more per page for efficiency
            )
            
            if not response or not response.get('success'):
                break
                
            data = response.get('data', {}).get('data', [])
            if not data:
                break
                
            all_data.extend(data)
            
            # Check if there are more pages
            current_page = response.get('data', {}).get('current_page', 0)
            last_page = response.get('data', {}).get('last_page', 0)
            
            if current_page >= last_page:
                break
                
            page += 1
            
        return all_data
