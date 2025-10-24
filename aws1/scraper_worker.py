"""
LTK Data Extractor

This module is responsible for extracting raw data from ShopLTK for a given user.
It handles API communication, data parsing, and downloading media assets.
"""

import os
import sys
import time
import uuid
import json
import boto3
import logging
import random
import requests
from typing import List, Dict, Any, Optional

# Add parent directory to sys.path for local imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

REGION = "ap-south-1"
SCRAPER_SQS_URL = "https://sqs.ap-south-1.amazonaws.com/216989109632/ltk-scraper-stack-ScraperSQS5302060F-Zn5Qrcy3dS6W"  ##initial one {profile: ""}
POST_PROCESSOR_SQS_URL = "https://sqs.ap-south-1.amazonaws.com/216989109632/ltk-scraper-stack-PostProcessorSQS414C5833-FYN8JBwTWNeg"

class LTKDataExtractor:
    """Class to extract data from Shop LTK for a given user."""
    
    def __init__(
        self, 
        username: str, 
        profile_id: Optional[str] = None,
        output_dir: str = "ltk_data", 
        max_posts: int = 200
    ):
        
        """
        Initialize the LTK data extractor.
        
        Args:
            username: LTK username to scrape
            profile_id: Optional profile ID (will be fetched if not provided)
            output_dir: Directory to store output files and media
            max_posts: Maximum number of posts to extract
        """
        self.username = username
        self.profile_id = profile_id
        self.output_dir = output_dir
        self.max_posts = max_posts
        self.session = requests.Session()

        self.user_agents = [
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:123.0) Gecko/20100101 Firefox/123.0',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0',
        ]



        





    def get_user_agent(self) -> str:
        """Return a random user agent string."""
        return random.choice(self.user_agents)



    def fetch_profile_id(self) -> Optional[str]:
        """
        Fetch profile ID for the username if not provided.
        
        Returns:
            str: Profile ID if successful, None otherwise
        """
        self.profile_id = "2a92c3bf-b791-11ed-8106-0826adbb345d"
        if self.profile_id:
            return self.profile_id
            
        try:
            logger.info(f"Fetching profile ID for username: {self.username}")
            url = f"https://www.shopltk.com/api/v5/profile/get?username={self.username}"
            
            headers = {
                'User-Agent': self.get_user_agent(),
                'Accept': 'application/json',
                'Referer': f'https://www.shopltk.com/explore/{self.username}'
            }
            
            response = self.session.get(url, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if 'profile' in data and 'id' in data['profile']:
                    self.profile_id = data['profile']['id']
                    logger.info(f"Found profile ID: {self.profile_id}")
                    return self.profile_id
                else:
                    logger.error("Profile ID not found in API response")
            else:
                logger.error(f"Failed to get profile: {response.status_code}")
                
        except Exception as e:
            logger.error(f"Error fetching profile ID: {e}")
            
        return None

    


    def extract_data(self):
            print("extract_data fn enterd")
            if not self.profile_id:
                self.profile_id = self.fetch_profile_id()
            if not self.profile_id:
                logger.error("No profile ID available. Cannot proceed.")
                return {"success": False, "error": "No profile ID available"}

            page = 1
            posts_per_page = 36

            while True:
                logger.info(f"Fetching page {page}")
                url = "https://api-gateway.rewardstyle.com/api/ltk/v2/search/shop"
                headers = {
                    'User-Agent': self.get_user_agent(),
                    'Accept': 'application/json',
                    'Content-Type': 'application/json',
                    'Origin': 'https://www.shopltk.com',
                    'Referer': f'https://www.shopltk.com/explore/{self.username}'
                }
                payload = {
                    "query": "",
                    "ranking": "recent",
                    "profile_id": self.profile_id,
                    "page": page,
                    "limit": posts_per_page,
                    "filters": [],
                    "analytics": ["version:3.508.0-CS-216.1", "platform:web"]
                }
                response = self.session.post(url, headers=headers, json=payload)
                print("response is : ")
                print(response)
                if response.status_code != 200:
                    break

                data = response.json()
                hits = data.get("hits", [])
                logger.info(f"🧪 Found {len(hits)} hits in API response for page {page}")

                if not hits:
                    break

                self._process_hits(hits)
                if len(hits) < posts_per_page:
                    break
                page += 1
                time.sleep(1)

    def _get_posts_from_api(self) -> List[Dict[str, Any]]:
        """
        Get posts using the search API.
        
        Returns:
            list: List of post data dictionaries
        """
        try:
            logger.info("Getting posts from ShopLTK API")
            
            all_posts = []
            page = 1
            posts_per_page = 36 # This is what the network request showed
            
            while len(all_posts) < self.max_posts:
                logger.info(f"Fetching page {page} from API")
                
                # Construct API request based on the observed network traffic
                url = "https://api-gateway.rewardstyle.com/api/ltk/v2/search/shop"
                print("xxx")
                headers = {
                    'User-Agent': self.get_user_agent(),
                    'Accept': 'application/json',
                    'Content-Type': 'application/json',
                    'Origin': 'https://www.shopltk.com',
                    'Referer': f'https://www.shopltk.com/explore/{self.username}'
                }
                
                payload = {
                    "query": "",
                    "ranking": "recent",
                    "profile_id": self.profile_id,
                    "page": page,
                    "limit": posts_per_page,
                    "filters": [],
                    "analytics": ["version:3.508.0-CS-216.1", "platform:web"]
                }
                
                response = self.session.post(url, headers=headers, json=payload)
                
                if response.status_code != 200:
                    logger.error(f"Failed to get posts from API (page {page}): {response.status_code}")
                    break
                
                try:
                    data = response.json()
                    
                    # Save the response for debugging
                    self._save_json_data(data, f"api_response_page_{page}.json")
                    
                    # Extract posts from the hits array in the Algolia response
                    if 'hits' in data:
                        hits = data['hits']
                        
                        if not hits:
                            logger.info(f"No more posts found on page {page}")
                            break
                        
                        logger.info(f"Found {len(hits)} posts on page {page}")
                        
                        # Process each post from the hits array
                        page_posts = self._process_hits(hits)
                        
                        all_posts.extend(page_posts)
                        
                        # If we got fewer posts than requested, we're at the end
                        if len(hits) < posts_per_page:
                            logger.info(f"Reached end of posts (got {len(hits)} on page {page})")
                            break
                    else:
                        logger.warning(f"No 'hits' field in API response for page {page}")
                        break
                    
                except json.JSONDecodeError as e:
                    logger.error(f"Invalid JSON response from API (page {page}): {e}")
                    break
                
                # Move to next page
                page += 1
                
                # Sleep to avoid rate limiting
                time.sleep(1)
            
            logger.info(f"Retrieved {len(all_posts)} posts in total")
            
            # Limit to max_posts if needed
            if len(all_posts) > self.max_posts:
                logger.info(f"Limiting to {self.max_posts} posts as requested")
                all_posts = all_posts[:self.max_posts]
            
            return all_posts
            
        except Exception as e:
            logger.error(f"Error getting posts from API: {e}")
            return []
    

    def get_velvee_user_id(self, username: str) -> str:
        """Hardcoded UUID mapping for known influencers."""
        if username.lower() == "anuwaytostyle":
            return "e1f9d8f4-42de-41ae-8b3b-198edbe78674"
        return "unknown"

    
    def _process_hits(self, hits: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Process post data from the hits array in the API response.
        
        Args:
            hits: List of hit dictionaries from the API response
            
        Returns:
            list: List of processed post dictionaries
        """
        sqs = boto3.client("sqs", region_name=REGION)
        for hit in hits:
            try:
                post_id = hit.get('objectID', str(uuid.uuid4())  )
                # if post_id in self.existing_post_ids:
                #      logger.info(f"⏭️ Skipping duplicate post {post_id} (already extracted)")
                #      continue
                
                # post_ids = [hit.get('objectID') for hit in hits if hit.get('objectID')]

                post_data = {
                    "post_id": post_id,
                    "s3_image_url":"",
                    "s3_video_url":"",
                    "caption": hit.get('caption', ''),
                    "image_url": hit.get('image_link', ''),
                    "local_image_path": "",
                    "look_id": str(uuid.uuid4()),
                    "video_url": hit.get('video_link', ''),
                    "local_video_path": "",
                    "media_type": hit.get('media_type', 'picture'),
                    "date_timestamp": hit.get('date_timestamp', 0),
                    "products": [],
                    "original_hit": hit,  # Store the original hit data for reference
                    "post_url": f"https://www.shopltk.com/explore/{self.username}/posts/{post_id}",
                    "affiliate_links": [], # for easy visualization n debugging, not important. 
                    ##### below ones for schema

                    "post_urls": [], # add s3_image_url and s3_video_url here if not "" ***** addd code snippet later
                    "platform": "ltk",
                    "velvee_user_id": self.get_velvee_user_id(self.username),  #anu uuid o  #### pre-table lambda
                    "like_count": 0, ##number
                    "comments_counts" : 0,
                    "poster_type":   "influencer", ## can be any other string also,
                    "type": "post"
                }

                sqs.send_message(
                    QueueUrl=POST_PROCESSOR_SQS_URL,
                    MessageBody=json.dumps(post_data)
                )
                logger.info(f"✅ Sent post {post_id} to PostProcessorSQS")

            except Exception as e:
                logger.error(f"Error wshile pusing posts to processor sqs {e} ")


def poll_scraper_sqs():
        sqs = boto3.client("sqs", region_name=REGION)
        while True:
            response = sqs.receive_message(
                QueueUrl=SCRAPER_SQS_URL,
                MaxNumberOfMessages=1,
                WaitTimeSeconds=10,
                VisibilityTimeout=1800
            )
            messages = response.get("Messages", [])
            if not messages:
                logger.info("Queue is empty, waiting...")
                time.sleep(5)
                continue

            for message in messages:
                try:
                    body = json.loads(message["Body"])
                    profile_url = body["profile_url"]
                    username = profile_url.rstrip("/").split("/")[-1]
                    logger.info(f"📥 Received profile: {username}")

                    extractor = LTKDataExtractor(username=username, max_posts=10)
                    extractor.extract_data()

                    sqs.delete_message(
                        QueueUrl=SCRAPER_SQS_URL,
                        ReceiptHandle=message["ReceiptHandle"]
                    )
                    logger.info("🗑️ Deleted message from ScraperSQS")
                except Exception as e:
                    logger.error(f"❌ Error processing message: {e}")

if __name__ == "__main__":
    poll_scraper_sqs()