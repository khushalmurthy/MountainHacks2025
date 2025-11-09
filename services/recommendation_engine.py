"""
Clothing size recommendation engine based on body dimensions.
"""
from typing import Dict, List, Any, Optional
import numpy as np

class RecommendationEngine:
    """Generates clothing size recommendations based on body measurements."""
    
    def __init__(self):
        # Standard size charts (in centimeters)
        # These are example values; in production, use real size charts
        self.size_charts = {
            "shirt": {
                "XS": {"chest": 86, "waist": 71, "shoulder": 40},
                "S": {"chest": 91, "waist": 76, "shoulder": 42},
                "M": {"chest": 96, "waist": 81, "shoulder": 44},
                "L": {"chest": 101, "waist": 86, "shoulder": 46},
                "XL": {"chest": 106, "waist": 91, "shoulder": 48},
                "XXL": {"chest": 111, "waist": 96, "shoulder": 50}
            },
            "pants": {
                "XS": {"waist": 71, "hips": 86, "inseam": 76},
                "S": {"waist": 76, "hips": 91, "inseam": 78},
                "M": {"waist": 81, "hips": 96, "inseam": 80},
                "L": {"waist": 86, "hips": 101, "inseam": 82},
                "XL": {"waist": 91, "hips": 106, "inseam": 84},
                "XXL": {"waist": 96, "hips": 111, "inseam": 86}
            },
            "dress": {
                "XS": {"chest": 86, "waist": 71, "hips": 86},
                "S": {"chest": 91, "waist": 76, "hips": 91},
                "M": {"chest": 96, "waist": 81, "hips": 96},
                "L": {"chest": 101, "waist": 86, "hips": 101},
                "XL": {"chest": 106, "waist": 91, "hips": 106},
                "XXL": {"chest": 111, "waist": 96, "hips": 111}
            }
        }
    
    def get_recommendations(
        self,
        dimensions: Dict[str, float],
        clothing_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get clothing size recommendations based on body dimensions.
        
        Args:
            dimensions: Dictionary with body measurements
            clothing_type: Type of clothing (optional)
            
        Returns:
            Dictionary with size recommendations
        """
        recommendations = {}
        
        if clothing_type:
            # Get recommendation for specific clothing type
            recommendations[clothing_type] = self._recommend_size(
                dimensions,
                clothing_type
            )
        else:
            # Get recommendations for all clothing types
            for clothing_type in self.size_charts.keys():
                recommendations[clothing_type] = self._recommend_size(
                    dimensions,
                    clothing_type
                )
        
        return recommendations
    
    def _recommend_size(
        self,
        dimensions: Dict[str, float],
        clothing_type: str
    ) -> Dict[str, Any]:
        """
        Recommend size for a specific clothing type.
        
        Args:
            dimensions: Body measurements
            clothing_type: Type of clothing
            
        Returns:
            Size recommendation with details
        """
        if clothing_type not in self.size_charts:
            return {"error": f"Unknown clothing type: {clothing_type}"}
        
        size_chart = self.size_charts[clothing_type]
        
        # Calculate fit scores for each size
        fit_scores = {}
        
        for size, size_measurements in size_chart.items():
            score = 0.0
            total_weight = 0.0
            
            for measurement, size_value in size_measurements.items():
                if measurement in dimensions:
                    body_value = dimensions[measurement]
                    # Calculate fit score (closer to size = better fit)
                    diff = abs(body_value - size_value)
                    # Normalize score (0-1, where 1 is perfect fit)
                    max_diff = size_value * 0.2  # Allow 20% tolerance
                    measurement_score = max(0, 1 - (diff / max_diff))
                    
                    # Weight different measurements
                    weight = self._get_measurement_weight(measurement, clothing_type)
                    score += measurement_score * weight
                    total_weight += weight
            
            if total_weight > 0:
                fit_scores[size] = score / total_weight
            else:
                fit_scores[size] = 0.0
        
        # Find best fit
        best_size = max(fit_scores, key=fit_scores.get)
        best_score = fit_scores[best_size]
        
        # Get alternative sizes (within 10% of best score)
        alternative_sizes = [
            size for size, score in fit_scores.items()
            if score >= best_score * 0.9 and size != best_size
        ]
        
        return {
            "recommended_size": best_size,
            "fit_score": round(best_score, 2),
            "alternative_sizes": alternative_sizes,
            "fit_scores": {size: round(score, 2) for size, score in fit_scores.items()},
            "measurement_comparison": self._compare_measurements(
                dimensions,
                size_chart[best_size],
                clothing_type
            )
        }
    
    def _get_measurement_weight(self, measurement: str, clothing_type: str) -> float:
        """
        Get weight for a measurement based on clothing type.
        
        Args:
            measurement: Measurement name
            clothing_type: Type of clothing
            
        Returns:
            Weight value
        """
        weights = {
            "shirt": {"chest": 0.4, "waist": 0.3, "shoulder": 0.3},
            "pants": {"waist": 0.4, "hips": 0.4, "inseam": 0.2},
            "dress": {"chest": 0.3, "waist": 0.4, "hips": 0.3}
        }
        
        if clothing_type in weights and measurement in weights[clothing_type]:
            return weights[clothing_type][measurement]
        
        return 0.33  # Default equal weight
    
    def _compare_measurements(
        self,
        body_dimensions: Dict[str, float],
        size_measurements: Dict[str, float],
        clothing_type: str
    ) -> Dict[str, Any]:
        """
        Compare body measurements with size chart measurements.
        
        Args:
            body_dimensions: Body measurements
            size_measurements: Size chart measurements
            clothing_type: Type of clothing
            
        Returns:
            Comparison details
        """
        comparison = {}
        
        for measurement, size_value in size_measurements.items():
            if measurement in body_dimensions:
                body_value = body_dimensions[measurement]
                difference = body_value - size_value
                percentage_diff = (difference / size_value) * 100 if size_value > 0 else 0
                
                comparison[measurement] = {
                    "body_measurement": round(body_value, 2),
                    "size_measurement": round(size_value, 2),
                    "difference": round(difference, 2),
                    "percentage_difference": round(percentage_diff, 2),
                    "fit_status": self._get_fit_status(abs(percentage_diff))
                }
        
        return comparison
    
    def _get_fit_status(self, percentage_diff: float) -> str:
        """
        Get fit status based on percentage difference.
        
        Args:
            percentage_diff: Percentage difference
            
        Returns:
            Fit status string
        """
        if percentage_diff < 2:
            return "perfect_fit"
        elif percentage_diff < 5:
            return "good_fit"
        elif percentage_diff < 10:
            return "acceptable_fit"
        else:
            return "poor_fit"
    
    def generate_size_chart(self, dimensions: Dict[str, float]) -> Dict[str, Any]:
        """
        Generate a personalized size chart based on body measurements.
        
        Args:
            dimensions: Body measurements
            
        Returns:
            Personalized size chart
        """
        size_chart = {}
        
        for clothing_type in self.size_charts.keys():
            recommendation = self._recommend_size(dimensions, clothing_type)
            size_chart[clothing_type] = {
                "recommended_size": recommendation["recommended_size"],
                "fit_score": recommendation["fit_score"]
            }
        
        return size_chart

