from app import parse_query, run_sql
import pandas as pd

def test_logic():
    print("Testing NLP logic with varieties of questions...")
    
    test_queries = [
        # Basic Count
        ("How many airports in US?", "count", "US"),
        ("Number of airports in Germany?", "count", "Germany"),
        ("total airports in Japan", "count", "Japan"),
        ("count of airports in UK", "count", "UK"),
        
        # Basic List
        ("Show airports in Japan", "list", "Japan"),
        ("List airports in Tokyo", "list", "Tokyo"),
        ("find airports in Paris", "list", "Paris"),
        ("what are the airports in India?", "list", "India"),
        
        # Details
        ("What is HND?", "details", "HND"),
        ("tell me about DXB", "details", "DXB"),
        
        # Top/Stats
        ("Which country has the most airports?", "top", None),
        ("top country for airports", "top", None),
        
        # Total
        ("How many airports total?", "count", None),
        ("list all airports", "list", None)
    ]
    
    for input_text, expected_intent, expected_val in test_queries:
        query, params, intent = parse_query(input_text)
        print(f"\nInput: '{input_text}'")
        print(f"Detected Intent: {intent} | Params: {params}")
        
        if query:
            df = run_sql(query, params)
            if df is not None:
                if intent == "count":
                    print(f"Result: {df.iloc[0]['total']} airports")
                elif intent == "list":
                    print(f"Result: {len(df)} airports found")
                elif intent == "details":
                    print(f"Result: {df.iloc[0]['name']}")
                elif intent == "top":
                    print(f"Result: {df.iloc[0]['country']} ({df.iloc[0]['count']})")
            else:
                print("Result: SQL Execution failed")
        else:
            print("Result: No SQL generated")

if __name__ == "__main__":
    test_logic()