"""
Service to calculate fit scores for clothing recommendations.
"""
from typing import Dict, Any, List

class FitScorer:
    """Calculates fit scores based on dimension comparisons."""
    
    def calculate_fit_scores(self, dimensions: Dict[str, Any], comparisons: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate fit scores for each brand and size.
        
        Args:
            dimensions: User dimensions
            comparisons: Brand comparison results
            
        Returns:
            Dictionary with fit scores for each brand
        """
        fit_scores = {}
        
        for brand, comparison in comparisons.items():
            brand_scores = {}
            
            if "all_sizes" in comparison:
                for size, size_data in comparison["all_sizes"].items():
                    match_score = size_data.get("match_score", 0)
                    differences = size_data.get("differences", {})
                    
                    # Calculate overall fit score
                    fit_score = self._calculate_fit_score(match_score, differences)
                    
                    brand_scores[size] = {
                        "fit_score": fit_score,
                        "match_score": match_score,
                        "fit_quality": self._get_fit_quality(fit_score),
                        "differences": differences
                    }
            
            fit_scores[brand] = {
                "best_size": comparison.get("best_match"),
                "best_fit_score": brand_scores.get(
                    comparison.get("best_match", ""),
                    {}
                ).get("fit_score", 0) if comparison.get("best_match") else 0,
                "sizes": brand_scores
            }
        
        return fit_scores
    
    def _calculate_fit_score(self, match_score: float, differences: Dict[str, Any]) -> float:
        """Calculate overall fit score from match score and differences."""
        # Base score from match
        base_score = match_score
        
        # Penalty for large differences
        max_diff_percent = 0
        for key, diff_data in differences.items():
            diff_percent = diff_data.get("difference_percent", 0)
            max_diff_percent = max(max_diff_percent, diff_percent)
        
        # Apply penalty (exponential penalty for large differences)
        if max_diff_percent > 10:
            penalty = min(30, max_diff_percent - 10)
            base_score -= penalty
        
        # Ensure score is between 0 and 100
        fit_score = max(0, min(100, base_score))
        
        return round(fit_score, 2)
    
    def _get_fit_quality(self, fit_score: float) -> str:
        """Get fit quality description based on score."""
        if fit_score >= 90:
            return "Perfect Fit"
        elif fit_score >= 80:
            return "Excellent Fit"
        elif fit_score >= 70:
            return "Good Fit"
        elif fit_score >= 60:
            return "Fair Fit"
        elif fit_score >= 50:
            return "Poor Fit"
        else:
            return "Very Poor Fit"
    
    def get_recommendations(self, fit_scores: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Get clothing recommendations based on fit scores.
        
        Args:
            fit_scores: Fit scores dictionary
            
        Returns:
            List of recommendations sorted by fit score
        """
        recommendations = []
        
        for brand, brand_data in fit_scores.items():
            best_size = brand_data.get("best_size")
            best_score = brand_data.get("best_fit_score", 0)
            
            if best_size and best_score > 50:  # Only recommend if score > 50
                recommendations.append({
                    "brand": brand,
                    "size": best_size,
                    "fit_score": best_score,
                    "fit_quality": brand_data.get("sizes", {}).get(
                        best_size, {}
                    ).get("fit_quality", "Unknown"),
                    "confidence": "High" if best_score > 80 else "Medium" if best_score > 65 else "Low"
                })
        
        # Sort by fit score (descending)
        recommendations.sort(key=lambda x: x["fit_score"], reverse=True)
        
        return recommendations

