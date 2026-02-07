"""
Knowledge Base Loader - Provides AI agents with training theory context
"""
import json
import os
from pathlib import Path
from typing import List, Dict, Optional


class KnowledgeLoader:
    """Loads and manages training knowledge base for AI analysis"""

    def __init__(self, knowledge_base_path: str = "knowledge_base"):
        """
        Initialize knowledge loader

        Args:
            knowledge_base_path: Path to knowledge base directory
        """
        self.base_path = Path(knowledge_base_path)
        self.index_path = self.base_path / "config" / "knowledge_index.json"
        self.index = self._load_index()

    def _load_index(self) -> Dict:
        """Load the knowledge index configuration"""
        with open(self.index_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def get_document(self, doc_path: str) -> str:
        """
        Load a specific knowledge document

        Args:
            doc_path: Relative path to document (e.g., 'fundamentals/training_load.md')

        Returns:
            Document content as string
        """
        full_path = self.base_path / doc_path
        with open(full_path, 'r', encoding='utf-8') as f:
            return f.read()

    def get_documents_by_topic(self, topic: str) -> List[Dict[str, str]]:
        """
        Get all documents related to a specific topic

        Args:
            topic: Topic keyword (e.g., 'heart_rate', 'recovery')

        Returns:
            List of documents with their paths and content
        """
        results = []
        for category in self.index['categories'].values():
            for doc in category['documents']:
                if topic in doc['topics']:
                    content = self.get_document(doc['file'])
                    results.append({
                        'file': doc['file'],
                        'topics': doc['topics'],
                        'use_cases': doc['use_cases'],
                        'content': content
                    })
        return results

    def get_documents_by_use_case(self, use_case: str) -> List[Dict[str, str]]:
        """
        Get documents relevant to a specific analysis use case

        Args:
            use_case: Use case identifier (e.g., 'load_analysis', 'session_classification')

        Returns:
            List of relevant documents with content
        """
        results = []
        for category in self.index['categories'].values():
            for doc in category['documents']:
                if use_case in doc['use_cases']:
                    content = self.get_document(doc['file'])
                    results.append({
                        'file': doc['file'],
                        'topics': doc['topics'],
                        'use_cases': doc['use_cases'],
                        'content': content
                    })
        return results

    def get_query_context(self, query_type: str) -> str:
        """
        Get combined knowledge context for a specific query type

        Args:
            query_type: Query type from query_mappings (e.g., 'analyze_training_load')

        Returns:
            Combined content from all relevant documents
        """
        if query_type not in self.index['query_mappings']:
            raise ValueError(f"Unknown query type: {query_type}")

        doc_paths = self.index['query_mappings'][query_type]
        combined_content = []

        for doc_path in doc_paths:
            # Handle wildcard patterns
            if '*' in doc_path:
                # Simple wildcard handling for patterns like 'training_methods/running/*.md'
                pattern_parts = doc_path.split('/')
                if len(pattern_parts) == 3 and pattern_parts[2] == '*.md':
                    # Get all matching documents from index
                    category_path = '/'.join(pattern_parts[:2])
                    for category in self.index['categories'].values():
                        for doc in category['documents']:
                            if doc['file'].startswith(category_path):
                                content = self.get_document(doc['file'])
                                combined_content.append(f"## {doc['file']}\n\n{content}")
            else:
                content = self.get_document(doc_path)
                combined_content.append(f"## {doc_path}\n\n{content}")

        return "\n\n---\n\n".join(combined_content)

    def list_all_topics(self) -> List[str]:
        """Get list of all available topics"""
        topics = set()
        for category in self.index['categories'].values():
            for doc in category['documents']:
                topics.update(doc['topics'])
        return sorted(topics)

    def list_all_use_cases(self) -> List[str]:
        """Get list of all available use cases"""
        use_cases = set()
        for category in self.index['categories'].values():
            for doc in category['documents']:
                use_cases.update(doc['use_cases'])
        return sorted(use_cases)

    def get_category_overview(self, category: str) -> Dict:
        """
        Get overview of a knowledge category

        Args:
            category: Category name (e.g., 'fundamentals', 'training_methods')

        Returns:
            Category metadata and document list
        """
        if category not in self.index['categories']:
            raise ValueError(f"Unknown category: {category}")

        return self.index['categories'][category]

    def get_references(self, ref_type: str = 'papers') -> Dict:
        """
        Load reference materials (papers or books)

        Args:
            ref_type: 'papers' or 'books'

        Returns:
            Reference data
        """
        ref_path = self.base_path / "references" / f"{ref_type}.json"
        with open(ref_path, 'r', encoding='utf-8') as f:
            return json.load(f)


def create_analysis_prompt(knowledge_loader: KnowledgeLoader,
                           query_type: str,
                           training_data: Dict) -> str:
    """
    Helper function to create a comprehensive analysis prompt with knowledge context

    Args:
        knowledge_loader: KnowledgeLoader instance
        query_type: Type of analysis query
        training_data: The athlete's training data to analyze

    Returns:
        Formatted prompt with knowledge context and data
    """
    knowledge_context = knowledge_loader.get_query_context(query_type)

    prompt = f"""You are a sports science expert analyzing training data.

# Knowledge Base Context

{knowledge_context}

# Training Data to Analyze

{json.dumps(training_data, indent=2)}

# Analysis Task

Based on the training science knowledge provided above, analyze the training data and provide insights.
"""

    return prompt


if __name__ == '__main__':
    # Example usage
    loader = KnowledgeLoader()

    print("=== Knowledge Base Overview ===\n")

    print("Available topics:")
    for topic in loader.list_all_topics():
        print(f"  - {topic}")

    print("\nAvailable use cases:")
    for use_case in loader.list_all_use_cases():
        print(f"  - {use_case}")

    print("\n=== Example: Loading Training Load Knowledge ===")
    docs = loader.get_documents_by_topic('training_load')
    print(f"Found {len(docs)} document(s)")
    for doc in docs:
        print(f"\nFile: {doc['file']}")
        print(f"Content preview: {doc['content'][:100]}...")
