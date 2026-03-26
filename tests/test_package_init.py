"""Public package surface."""

import rag_recommender


def test_exports() -> None:
    assert callable(rag_recommender.recommend)
    assert rag_recommender.RecommendationResult is not None
    assert rag_recommender.ScoringWeights is not None
    assert callable(rag_recommender.load_weights)
    assert callable(rag_recommender.save_weights)
