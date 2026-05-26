from ai.personality_analyzer import analyze_personality
from ai.rag_pipeline import retrieve_books, generate_recommendation


class BookRecommenderAgent:
    """
    ReAct style agent — Thought, Action, Observation loop.
    Each step builds on the previous one.
    """

    def run(self, user_description: str) -> dict:

        # THOUGHT: understand who this user is
        # ACTION: call personality analyzer
        print("Step 1: Analyzing personality...")
        personality = analyze_personality(user_description)
        # OBSERVATION: got structured traits
        print(f"  Traits: {personality['traits']}")

        # THOUGHT: find books that match this personality
        # ACTION: build search query and run vector search
        print("Step 2: Searching books...")
        search_query = f"{' '.join(personality['traits'])} {' '.join(personality['genres'])} {personality['summary']}"
        books = retrieve_books(search_query, n_results=3)
        # OBSERVATION: got top 3 matching books
        print(f"  Found: {[b['title'] for b in books]}")

        # THOUGHT: explain why each book fits this person
        # ACTION: run RAG for each book
        print("Step 3: Generating explanations...")
        recommendations = []
        for book in books:
            explanation = generate_recommendation(
                f"Traits: {personality['traits']}. {personality['summary']}",
                book
            )
            recommendations.append({
                **book,
                "explanation": explanation,
                "match_score": round(book["similarity"] * 100, 1)
            })
            print(f"  Explained: {book['title']}")

        print("Done!")
        return {
            "personality": personality,
            "recommendations": recommendations
        }