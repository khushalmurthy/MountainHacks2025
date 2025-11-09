"""
Service to compare user dimensions with brand size charts via web scraping.
"""
import asyncio
from typing import Dict, Any, List, Optional
import aiohttp
from bs4 import BeautifulSoup
import json

class BrandComparison:
    """Compares user dimensions with brand size charts."""
    
    # Common brand size chart URLs (these would need to be actual URLs)
    BRAND_URLS = {
        "nike": "https://www.nike.com/size-fit-guide",
        "adidas": "https://www.adidas.com/us/help/size_charts",
        "zara": "https://www.zara.com/us/en/help/size-guide",
        "h&m": "https://www2.hm.com/en_us/customer-service/size-guide.html",
        "uniqlo": "https://www.uniqlo.com/us/en/size-guide",
        "gap": "https://www.gap.com/browse/sizeGuide.do",
        "old_navy": "https://oldnavy.gap.com/browse/sizeGuide.do",
        "levis": "https://www.levi.com/US/en_US/size-guide",
    }
    
    # Fallback size charts (simplified)
    FALLBACK_CHARTS = {
        "nike": {
            "XS": {"chest": 86, "waist": 71, "hips": 91},
            "S": {"chest": 91, "waist": 76, "hips": 96},
            "M": {"chest": 96, "waist": 81, "hips": 101},
            "L": {"chest": 101, "waist": 86, "hips": 106},
            "XL": {"chest": 106, "waist": 91, "hips": 111},
        },
        "adidas": {
            "XS": {"chest": 88, "waist": 73, "hips": 93},
            "S": {"chest": 93, "waist": 78, "hips": 98},
            "M": {"chest": 98, "waist": 83, "hips": 103},
            "L": {"chest": 103, "waist": 88, "hips": 108},
            "XL": {"chest": 108, "waist": 93, "hips": 113},
        },
        "zara": {
            "XS": {"chest": 84, "waist": 69, "hips": 89},
            "S": {"chest": 89, "waist": 74, "hips": 94},
            "M": {"chest": 94, "waist": 79, "hips": 99},
            "L": {"chest": 99, "waist": 84, "hips": 104},
            "XL": {"chest": 104, "waist": 89, "hips": 109},
        },
    }
    
    async def compare_dimensions(self, dimensions: Dict[str, Any], brand: Optional[str] = None) -> Dict[str, Any]:
        """
        Compare user dimensions with brand size charts.
        
        Args:
            dimensions: User dimensions dictionary
            brand: Specific brand to compare (None for all brands)
            
        Returns:
            Dictionary with comparison results
        """
        brands_to_check = [brand] if brand else list(self.BRAND_URLS.keys())
        
        results = {}
        
        for brand_name in brands_to_check:
            try:
                # Try to scrape brand size chart
                size_chart = await self._scrape_brand_chart(brand_name)
                
                if not size_chart:
                    # Use fallback chart
                    size_chart = self.FALLBACK_CHARTS.get(brand_name, {})
                
                # Compare dimensions
                comparison = self._compare_with_chart(dimensions, size_chart)
                results[brand_name] = comparison
                
            except Exception as e:
                # Use fallback if scraping fails
                size_chart = self.FALLBACK_CHARTS.get(brand_name, {})
                comparison = self._compare_with_chart(dimensions, size_chart)
                results[brand_name] = comparison
        
        return results
    
    async def _scrape_brand_chart(self, brand: str) -> Optional[Dict[str, Any]]:
        """Scrape brand size chart from website."""
        if brand not in self.BRAND_URLS:
            return None
        
        url = self.BRAND_URLS[brand]
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=10) as response:
                    if response.status == 200:
                        html = await response.text()
                        soup = BeautifulSoup(html, 'html.parser')
                        
                        # Parse size chart (this would need to be customized per brand)
                        size_chart = self._parse_size_chart(soup, brand)
                        return size_chart
        except Exception as e:
            print(f"Error scraping {brand}: {e}")
            return None
    
    def _parse_size_chart(self, soup: BeautifulSoup, brand: str) -> Dict[str, Any]:
        """Parse size chart from HTML (simplified - would need brand-specific logic)."""
        # This is a placeholder - actual implementation would need
        # to parse each brand's specific HTML structure
        return self.FALLBACK_CHARTS.get(brand, {})
    
    def _compare_with_chart(self, dimensions: Dict[str, Any], size_chart: Dict[str, Any]) -> Dict[str, Any]:
        """Compare user dimensions with size chart."""
        comparisons = {}
        
        for size, measurements in size_chart.items():
            differences = {}
            match_score = 0
            total_measurements = 0
            
            # Compare each measurement
            for key in ["chest", "waist", "hips"]:
                if key in dimensions and key in measurements:
                    user_value = dimensions[key]
                    chart_value = measurements[key]
                    diff = abs(user_value - chart_value)
                    diff_percent = (diff / chart_value) * 100 if chart_value > 0 else 100
                    
                    differences[key] = {
                        "user": user_value,
                        "chart": chart_value,
                        "difference": diff,
                        "difference_percent": diff_percent
                    }
                    
                    # Calculate match score (lower difference = higher score)
                    match_score += max(0, 100 - diff_percent)
                    total_measurements += 1
            
            if total_measurements > 0:
                match_score = match_score / total_measurements
                comparisons[size] = {
                    "match_score": match_score,
                    "differences": differences
                }
        
        # Sort by match score
        sorted_sizes = sorted(
            comparisons.items(),
            key=lambda x: x[1]["match_score"],
            reverse=True
        )
        
        return {
            "best_match": sorted_sizes[0][0] if sorted_sizes else None,
            "best_score": sorted_sizes[0][1]["match_score"] if sorted_sizes else 0,
            "all_sizes": {size: data for size, data in sorted_sizes}
        }
    
    async def get_available_brands(self) -> List[str]:
        """Get list of available brands for comparison."""
        return list(self.BRAND_URLS.keys())

