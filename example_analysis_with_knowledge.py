"""
Example: How to use the knowledge base for AI-powered training analysis

This demonstrates how an AI agent would load relevant training science
knowledge before analyzing your training data.
"""
import sys
import json
from pathlib import Path
from datetime import datetime

sys.path.insert(0, 'src')
from knowledge_loader import KnowledgeLoader, create_analysis_prompt


def example_session_analysis():
    """Example: Analyze a single training session with knowledge context"""

    # Load knowledge base
    loader = KnowledgeLoader()

    # Load a sample training session (from processed data)
    sample_file = Path('data/processed/training/2026-01-08.json')
    if not sample_file.exists():
        print("No training data found. Run fetch_strava_data.py first.")
        return

    with open(sample_file, 'r') as f:
        training_data = json.load(f)

    # Get relevant knowledge for session evaluation
    print("=== Loading Training Knowledge ===\n")
    knowledge_context = loader.get_query_context('evaluate_session')

    print(f"Loaded knowledge from {len(knowledge_context.split('---'))} documents")
    print("\nKnowledge preview:")
    print(knowledge_context[:200] + "...\n")

    # In a real scenario, you would pass this to an AI model like Claude
    print("=== Creating Analysis Prompt ===\n")

    prompt = f"""You are a sports science expert. Analyze this training session.

# Training Science Knowledge

{knowledge_context}

# Training Session Data

Date: {training_data['date']}
Activities: {len(training_data['activities'])}

First activity:
- Type: {training_data['activities'][0]['type']}
- Name: {training_data['activities'][0]['name']}
- Duration: {training_data['activities'][0]['duration_seconds']}s
- Distance: {training_data['activities'][0]['distance_meters']}m
- Average HR: {training_data['activities'][0].get('average_heartrate', 'N/A')} bpm

# Analysis Task

1. Classify the training session type
2. Evaluate the execution quality
3. Assess the training load
4. Provide recommendations
"""

    print("Prompt created successfully!")
    print(f"Prompt length: {len(prompt)} characters")
    print("\nPrompt preview:")
    print(prompt[:300] + "...")


def example_load_analysis():
    """Example: Analyze training load over time"""

    loader = KnowledgeLoader()

    print("\n=== Training Load Analysis Example ===\n")

    # Get relevant knowledge
    knowledge = loader.get_query_context('analyze_training_load')

    print("Loaded knowledge for training load analysis")
    print(f"Topics covered: training load theory, overtraining detection")
    print(f"\nKnowledge length: {len(knowledge)} characters")


def example_browse_knowledge():
    """Example: Browse the knowledge base"""

    loader = KnowledgeLoader()

    print("\n=== Knowledge Base Browser ===\n")

    # List categories
    print("Available categories:")
    for category_name, category_data in loader.index['categories'].items():
        print(f"\n{category_name.upper()}")
        print(f"  Description: {category_data['description']}")
        print(f"  Documents: {len(category_data['documents'])}")

    # List query types
    print("\n\nPre-defined query types:")
    for query_type in loader.index['query_mappings'].keys():
        print(f"  - {query_type}")

    # Get a specific document
    print("\n\nLoading a specific document:")
    doc_content = loader.get_document('fundamentals/training_load.md')
    print("fundamentals/training_load.md:")
    print(doc_content)


if __name__ == '__main__':
    print("=" * 70)
    print("Knowledge-Based Training Analysis Examples")
    print("=" * 70)

    # Example 1: Browse knowledge base
    example_browse_knowledge()

    # Example 2: Analyze a training session
    example_session_analysis()

    # Example 3: Training load analysis
    example_load_analysis()

    print("\n" + "=" * 70)
    print("To use this in production:")
    print("1. Fill in the placeholder markdown files with real training science")
    print("2. Use KnowledgeLoader to get relevant context")
    print("3. Pass context + training data to an AI model (e.g., Claude API)")
    print("4. Get evidence-based training analysis")
    print("=" * 70)
