from typing import List, Dict, Any

class TransactionAnalyzer:
    """Core domain logic analyzer parsing processed transaction datasets."""
    
    @staticmethod
    def calculate_totals(transactions: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculates structural net totals, aggregate income, and combined expenses."""
        total_income = sum(t['amount'] for t in transactions if t['type'] == 'income')
        total_expense = sum(t['amount'] for t in transactions if t['type'] == 'expense')
        net_savings = total_income - total_expense
        
        return {
            "total_income": total_income,
            "total_expense": total_expense,
            "net_savings": net_savings
        }

    @staticmethod
    def identify_top_expense_categories(category_summaries: List[tuple]) -> List[dict]:
        """Calculates percentage breakdowns for categorical expense distribution patterns."""
        total_spent = sum(amount for _, amount in category_summaries)
        breakdown = []
        
        for category, amount in category_summaries:
            percentage = (amount / total_spent * 100) if total_spent > 0 else 0
            breakdown.append({
                "category": category,
                "amount": amount,
                "percentage": round(percentage, 2)
            })
        return breakdown