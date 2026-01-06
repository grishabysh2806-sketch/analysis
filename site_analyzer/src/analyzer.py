import requests
from bs4 import BeautifulSoup
import logging
import re
from typing import Dict, Any, Tuple
from .models import AnalysisMetrics
from .config import DEFAULT_TIMEOUT, DEFAULT_USER_AGENT

class SiteAnalyzer:
    def __init__(self, timeout: int = DEFAULT_TIMEOUT, user_agent: str = DEFAULT_USER_AGENT):
        self.timeout = timeout
        self.headers = {"User-Agent": user_agent}
        self.logger = logging.getLogger(__name__)

    def fetch_site(self, url: str) -> Tuple[Optional[str], Optional[int], str]:
        """
        Fetches the site content.
        Returns: (html_content, status_code, error_message)
        """
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url

        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            return response.text, response.status_code, ""
        except requests.RequestException as e:
            self.logger.warning(f"Failed to fetch {url}: {e}")
            return None, 0, str(e)

    def analyze(self, url: str) -> Tuple[AnalysisMetrics, str]:
        html, status_code, error = self.fetch_site(url)
        
        if not html:
            return AnalysisMetrics(), "unavailable"

        soup = BeautifulSoup(html, 'html.parser')
        
        metrics = AnalysisMetrics()
        
        metrics.usability = self._evaluate_usability(soup, html)
        metrics.style = self._evaluate_style(soup, html)
        metrics.code_quality = self._evaluate_code_quality(soup, html)
        metrics.color_harmony = self._evaluate_color_harmony(soup, html)
        metrics.overall_look = self._evaluate_overall_look(soup, html, metrics)
        
        return metrics, "ok"

    def _evaluate_usability(self, soup: BeautifulSoup, html: str) -> float:
        """
        Evaluates usability based on navigation, meta tags, etc.
        """
        score = 5.0 # Base score
        
        # Check for navigation
        if soup.find('nav'):
            score += 1.5
        elif soup.find('ul', class_=re.compile(r'nav|menu', re.I)):
            score += 1.0
            
        # Check for viewport (responsiveness indicator)
        if soup.find('meta', attrs={'name': 'viewport'}):
            score += 2.0
            
        # Check for header and footer
        if soup.find('header'):
            score += 0.5
        if soup.find('footer'):
            score += 0.5
            
        # Check link density (too many links might be bad, but reasonable amount is good)
        links = soup.find_all('a')
        if 5 < len(links) < 100:
            score += 0.5
            
        return min(10.0, score)

    def _evaluate_style(self, soup: BeautifulSoup, html: str) -> float:
        """
        Evaluates style based on CSS usage, classes.
        """
        score = 4.0
        
        # Check for external stylesheets
        links = soup.find_all('link', rel='stylesheet')
        if links:
            score += 2.0
            
        # Check for modern layout hints (flex, grid) in style tags or attributes
        # This is a very rough heuristic
        if 'display: flex' in html or 'display: grid' in html:
            score += 2.0
        
        # Check for inline styles (too many is often bad practice/old style)
        elements_with_style = soup.find_all(attrs={"style": True})
        if len(elements_with_style) < 20: # Arbitrary threshold
            score += 1.0
        elif len(elements_with_style) > 50:
            score -= 1.0

        # AI INTEGRATION POINT
        # ---------------------------------------------------------
        # Here you could call an AI Vision model (e.g. GPT-4o with a screenshot)
        # to evaluate the visual aesthetics.
        # example: score = ai_client.evaluate_visuals(screenshot)
        # ---------------------------------------------------------

        return min(10.0, max(1.0, score))

    def _evaluate_code_quality(self, soup: BeautifulSoup, html: str) -> float:
        """
        Evaluates code quality (structure, semantic tags).
        """
        score = 5.0
        
        # Semantic tags presence
        semantic_tags = ['article', 'section', 'aside', 'main', 'figure']
        found_semantic = sum(1 for tag in semantic_tags if soup.find(tag))
        score += found_semantic * 0.5
        
        # Alt attributes on images
        images = soup.find_all('img')
        if images:
            images_with_alt = sum(1 for img in images if img.get('alt'))
            ratio = images_with_alt / len(images)
            score += ratio * 2.0
        else:
            score += 1.0 # No images is neutral/ok
            
        # Script placement (scripts at bottom is better, or defer/async)
        # Simple check: do we have scripts in head without defer/async?
        head = soup.find('head')
        if head:
            head_scripts = head.find_all('script', src=True)
            blocking_scripts = [s for s in head_scripts if not (s.get('defer') is not None or s.get('async') is not None)]
            if not blocking_scripts:
                score += 1.0
            else:
                score -= 0.5

        return min(10.0, max(1.0, score))

    def _evaluate_color_harmony(self, soup: BeautifulSoup, html: str) -> float:
        """
        Evaluates color harmony.
        """
        # Very rough heuristic: extract hex codes and count unique colors.
        # Ideally, a site has a palette of 3-5 main colors.
        hex_colors = re.findall(r'#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3}', html)
        unique_colors = set(hex_colors)
        
        score = 5.0
        count = len(unique_colors)
        
        if 2 <= count <= 10:
            score += 3.0 # Good palette size
        elif count > 20:
            score -= 1.0 # Too chaotic?
        elif count < 2:
            score -= 1.0 # Too boring?
            
        return min(10.0, max(1.0, score))

    def _evaluate_overall_look(self, soup: BeautifulSoup, html: str, metrics: AnalysisMetrics) -> float:
        """
        Integrates other metrics and adds a subjective factor.
        """
        # Base it on the average of others + "first impression" heuristics
        avg = (metrics.usability + metrics.style + metrics.color_harmony) / 3
        
        score = avg
        
        # Bonus for having a title
        if soup.title and soup.title.string:
            score += 0.5
            
        # AI INTEGRATION POINT
        # ---------------------------------------------------------
        # Call LLM to summarize the "vibe" of the text content
        # or analyze the professionalism of the copy.
        # ---------------------------------------------------------
        
        return min(10.0, max(1.0, score))
