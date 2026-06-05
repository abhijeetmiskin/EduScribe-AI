import sys
import os

# Add parent directory to path so we can import src.summarizer
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.summarizer import generate_learning_materials

def run_tests():
    print("=== Testing generate_learning_materials Parser ===")

    # Test Case 1: Standard dividers with an intro sentence
    response_1 = """Here is the analyzed output:
=== SECTION DIVIDER ===
This is the complete lecture summary. It explains the concepts of mutex locks and definitions.
=== SECTION DIVIDER ===
## Key Concepts
- Mutex: Mutual exclusion object.
=== SECTION DIVIDER ===
**Card 1**
- **Question**: What is a mutex?
- **Answer**: A sync mechanism.
"""
    # Mocking query_llm to return response_1
    import src.summarizer
    orig_query_llm = src.summarizer.query_llm
    src.summarizer.query_llm = lambda *args, **kwargs: response_1

    print("\nTest Case 1: Standard dividers with intro...")
    result = generate_learning_materials("dummy text", "provider")
    print("Summary parsed:", repr(result["summary"]))
    print("Concepts parsed:", repr(result["concepts"]))
    print("Flashcards parsed:", repr(result["flashcards"]))
    
    assert "This is the complete lecture summary" in result["summary"]
    assert "Mutex: Mutual exclusion" in result["concepts"]
    assert "**Card 1**" in result["flashcards"]
    print("Test Case 1: PASSED")

    # Test Case 2: Manual fallback when dividers are missing (with tricky words inside text)
    response_2 = """The lecture discusses the concepts of mutex locks and definitions. Mutex locks are used for mutual exclusion.
We also cover some definitions of race conditions.

## Key Concepts
Mutex: a lock used to prevent race conditions.
Glossary of terms includes semaphores.

## Flashcards
**Card 1**
- **Question**: Explain mutex.
- **Answer**: It prevents race conditions.
"""
    src.summarizer.query_llm = lambda *args, **kwargs: response_2

    print("\nTest Case 2: Manual fallback (no dividers, tricky terms in text)...")
    result = generate_learning_materials("dummy text", "provider")
    print("Summary parsed:", repr(result["summary"]))
    print("Concepts parsed:", repr(result["concepts"]))
    print("Flashcards parsed:", repr(result["flashcards"]))

    assert "The lecture discusses the concepts of mutex locks and definitions." in result["summary"]
    assert "Mutex: a lock used to prevent" in result["concepts"]
    assert "**Card 1**" in result["flashcards"]
    print("Test Case 2: PASSED")

    # Restore original function
    src.summarizer.query_llm = orig_query_llm
    print("\n=== All Parser Tests PASSED successfully! ===")

if __name__ == "__main__":
    run_tests()
