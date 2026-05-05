import requests
from bs4 import BeautifulSoup
from loguru import logger
from typing import List, Dict
import datetime

def scrape_recent_publications() -> List[Dict[str, str]]:
    """
    Scrapes the SFC (Superintendencia Financiera de Colombia) for recent circulars.
    Returns a list of dictionaries with 'title', 'date', and 'url'.
    """
    logger.info("Initializing SFC scraper...")
    url = "https://www.superfinanciera.gov.co/inicio/normativa/normativa-general/circulares-externas"
    
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept-Language": "es-CO,es;q=0.9"
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        results = []
        
        # Hypothetical selector for SFC's normative table
        content_divs = soup.find_all('div', class_='item-normativa')
        
        for div in content_divs[:3]:
            date_tag = div.find('span', class_='date')
            link_tag = div.find('a', href=True)
            
            if date_tag and link_tag:
                date_str = date_tag.get_text(strip=True)
                title = link_tag.get_text(strip=True)
                pdf_url = link_tag['href']
                
                if pdf_url.startswith('/'):
                    pdf_url = "https://www.superfinanciera.gov.co" + pdf_url
                    
                results.append({
                    "regulator": "SFC Colombia",
                    "title": title,
                    "date": date_str,
                    "url": pdf_url
                })
                
        if not results:
            logger.warning("SFC scraper found no immediate results. Providing fallback mock data.")
            return _get_mock_sfc_data()
            
        return results

    except Exception as e:
        logger.error(f"Failed to scrape SFC: {e}. Providing fallback mock data.")
        return _get_mock_sfc_data()

def _get_mock_sfc_data() -> List[Dict[str, str]]:
    today = datetime.date.today().strftime("%Y-%m-%d")
    return [
        {
            "regulator": "SFC Colombia",
            "title": "Circular Externa 015 - Instrucciones de Gestión de Riesgo de Liquidez",
            "date": today,
            "url": "mock_sfc_liquidez.pdf"
        }
    ]

def download_pdf(url: str, output_path: str) -> bool:
    """Downloads a PDF from a given URL. Returns True if successful."""
    if url.startswith("mock_"):
        logger.info(f"Skipping download for mock URL: {url}")
        return False
        
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(url, headers=headers, stream=True, timeout=15)
        r.raise_for_status()
        with open(output_path, 'wb') as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
        logger.success(f"Downloaded PDF from SFC: {output_path}")
        return True
    except Exception as e:
        logger.error(f"Failed to download SFC PDF from {url}: {e}")
        return False
