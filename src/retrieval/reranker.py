"""Reranking using LightOn AI MonoQwen2-VL model"""

import logging
from typing import Any

import torch
from transformers import AutoModelForCausalLM, AutoProcessor

from ..config import settings

logger = logging.getLogger(__name__)


class Reranker:
    """Rerank retrieved documents using MonoQwen2-VL"""

    def __init__(self, model_name: str | None = None):
        self.model_name = model_name or settings.reranker_model
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = None
        self.processor = None

        logger.info(f"Initializing reranker: {self.model_name} on {self.device}")
        self._load_model()

    def _load_model(self):
        """Load the reranker model"""
        try:
            # Load processor and model
            self.processor = AutoProcessor.from_pretrained(
                self.model_name,
                trust_remote_code=True,
                token=settings.huggingface_token,
            )

            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                device_map="auto" if self.device == "cuda" else None,
                trust_remote_code=True,
                token=settings.huggingface_token,
            )

            if self.device == "cpu":
                self.model = self.model.to(self.device)

            self.model.eval()
            logger.info("Reranker model loaded successfully")

        except Exception as e:
            logger.error(f"Failed to load reranker model: {e}")
            logger.warning("Reranker will use fallback scoring based on vector similarity")
            self.model = None
            self.processor = None

    def rerank(self, query: str, documents: list[dict[str, Any]], top_n: int | None = None) -> list[dict[str, Any]]:
        """Rerank documents based on relevance to query"""
        if top_n is None:
            top_n = settings.top_n_rerank

        if not documents:
            return []

        # If model failed to load, use fallback (return based on similarity scores)
        if self.model is None or self.processor is None:
            logger.warning("Using fallback reranking (vector similarity)")
            return self._fallback_rerank(documents, top_n)

        try:
            # Score each document
            scored_docs = []
            for doc in documents:
                score = self._score_document(query, doc["chunk_text"])
                doc_with_score = doc.copy()
                doc_with_score["rerank_score"] = score
                scored_docs.append(doc_with_score)

            # Sort by rerank score
            scored_docs.sort(key=lambda x: x["rerank_score"], reverse=True)

            # Return top-n
            results = scored_docs[:top_n]
            logger.info(f"Reranked {len(documents)} documents to top {len(results)}")
            return results

        except Exception as e:
            logger.error(f"Error during reranking: {e}")
            return self._fallback_rerank(documents, top_n)

    def _score_document(self, query: str, document: str) -> float:
        """Score a single document's relevance to the query"""
        try:
            # Create prompt for relevance scoring
            prompt = f"""Given the query and document, rate the relevance on a scale of 0-1.
Query: {query}
Document: {document}

Relevance score (0-1):"""

            # Tokenize
            inputs = self.processor(text=prompt, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            # Generate score
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=10,
                    do_sample=False,
                    temperature=0.0,
                )

            # Decode output
            response = self.processor.decode(outputs[0], skip_special_tokens=True)

            # Extract score from response
            score = self._extract_score(response)
            return score

        except Exception as e:
            logger.error(f"Error scoring document: {e}")
            return 0.0

    def _extract_score(self, response: str) -> float:
        """Extract numerical score from model response"""
        try:
            # Try to find a number in the response
            import re

            numbers = re.findall(r"0?\.\d+|[01]\.?\d*", response)
            if numbers:
                score = float(numbers[0])
                return max(0.0, min(1.0, score))  # Clamp between 0 and 1
            return 0.5  # Default score if no number found
        except:
            return 0.5

    def _fallback_rerank(self, documents: list[dict[str, Any]], top_n: int) -> list[dict[str, Any]]:
        """Fallback reranking using existing similarity scores"""
        # Sort by similarity score (already computed during retrieval)
        sorted_docs = sorted(documents, key=lambda x: x.get("similarity", 0), reverse=True)
        results = sorted_docs[:top_n]

        # Add rerank_score field for consistency
        for doc in results:
            doc["rerank_score"] = doc.get("similarity", 0)

        return results