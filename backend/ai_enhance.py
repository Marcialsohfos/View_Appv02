import logging
import string
from typing import Dict, List, Any
from collections import Counter
from model_loader import get_summarizer

logger = logging.getLogger(__name__)

class AIEnhance:
    def __init__(self):
        self.sentence_model = None
        self.llm_service = None

        try:
            logger.info("📦 Chargement du modèle de résumé IA (summarizer)...")
            self.summarizer = get_summarizer()
            logger.info("✅ Modèle summarizer chargé avec succès.")
        except Exception as e:
            logger.warning(f"❌ Échec du chargement du summarizer : {e}")
            self.summarizer = None

        logger.info("✅ AIEnhance initialisé.")

    def smart_summarize(self, texte: str, max_length: int = 150) -> str:
        if self.summarizer and len(texte) > 200:
            try:
                input_length = len(texte.split())
                summary_max = min(max_length, input_length // 2)
                summary_min = max(50, summary_max // 3)

                summary = self.summarizer(
                    texte,
                    max_length=summary_max,
                    min_length=summary_min,
                    do_sample=False
                )
                return summary[0]['summary_text']
            except Exception as e:
                logger.warning(f"❌ Résumé IA échoué, fallback activé : {e}")

        return self._fallback_summary(texte)

    def smart_summarize(self, texte: str, max_length: int = 150) -> str:
        try:
            summarizer = get_summarizer()
        except Exception as e:
            logger.warning(f"❌ Chargement summarizer échoué : {e}")
            return self._fallback_summary(texte)

        if summarizer and len(texte) > 200:
            try:
                input_length = len(texte.split())
                summary_max = min(max_length, input_length // 2)
                summary_min = max(50, summary_max // 3)

                summary = summarizer(
                    texte,
                    max_length=summary_max,
                    min_length=summary_min,
                    do_sample=False
                )
                return summary[0]['summary_text']
            except Exception as e:
                logger.warning(f"Résumé IA échoué, fallback: {e}")

        return self._fallback_summary(texte)

    def _fallback_summary(self, texte: str) -> str:
        sentences = [s.strip() for s in texte.split('.') if s.strip()]
        if len(sentences) <= 2:
            return texte

        important_sentences = [sentences[0]]
        keywords = self._extract_keywords(texte, 5)
        for sentence in sentences[1:4]:
            if any(keyword in sentence.lower() for keyword in keywords):
                important_sentences.append(sentence)

        return '. '.join(important_sentences[:3]) + '.'

    def _extract_keywords(self, texte: str, top_n: int = 10) -> List[str]:
        try:
            words = texte.translate(str.maketrans('', '', string.punctuation)).lower().split()
            stop_words = {'le', 'la', 'les', 'de', 'des', 'du', 'et', 'est', 'son', 'ses', 'dans', 'pour', 'par'}
            meaningful_words = [word for word in words if len(word) > 3 and word not in stop_words]
            word_freq = Counter(meaningful_words)
            return [word for word, count in word_freq.most_common(top_n)]
        except Exception as e:
            logger.warning(f"Erreur extraction keywords: {e}")
            return []

    def _analyze_complexity(self, texte: str) -> float:
        words = texte.split()
        if not words:
            return 0.0
        avg_word_length = sum(len(word) for word in words) / len(words)
        unique_words = len(set(words))
        lexical_diversity = unique_words / len(words)
        return min(1.0, (avg_word_length * 0.1 + lexical_diversity) / 2)

    def _suggest_structure(self, paragraphs: List[str], sentences: List[str]) -> Dict[str, Any]:
        slides = []
        if sentences:
            slides.append({
                "title": "Introduction",
                "content": sentences[0][:100] + "..." if len(sentences[0]) > 100 else sentences[0],
                "type": "introduction"
            })

        for i, para in enumerate(paragraphs[:5]):
            slides.append({
                "title": f"Point {i+1}",
                "content": para[:150] + "..." if len(para) > 150 else para,
                "type": "content"
            })

        if len(sentences) > 1:
            slides.append({
                "title": "Conclusion",
                "content": "Synthèse des points principaux et perspectives",
                "type": "conclusion"
            })

        return {
            "total_slides": len(slides),
            "slides": slides,
            "recommended_style": "professionnel",
            "estimated_duration": len(slides) * 2
        }

    def _analyze_content_type(self, texte: str) -> str:
        texte_lower = texte.lower()
        keywords_technique = {'technique', 'technologie', 'code', 'programmation', 'algorithme', 'données'}
        keywords_commercial = {'vente', 'marketing', 'client', 'business', 'profit', 'stratégie'}
        keywords_educatif = {'apprentissage', 'éducation', 'enseignement', 'cours', 'étudiant'}

        if any(keyword in texte_lower for keyword in keywords_technique):
            return "technique"
        elif any(keyword in texte_lower for keyword in keywords_commercial):
            return "commercial"
        elif any(keyword in texte_lower for keyword in keywords_educatif):
            return "éducatif"
        else:
            return "général"

    def _basic_analysis(self, texte: str) -> Dict[str, Any]:
        words = texte.split()
        sentences = [s.strip() for s in texte.split('.') if s.strip()]

        return {
            "statistics": {
                "word_count": len(words),
                "sentence_count": len(sentences),
                "paragraph_count": len([p for p in texte.split('\n') if p.strip()]),
                "avg_sentence_length": len(words) / len(sentences) if sentences else 0,
                "complexity_score": 0.5
            },
            "keywords": ["analyse", "texte", "présentation"],
            "recommended_structure": {
                "total_slides": 4,
                "slides": [
                    {"title": "Introduction", "content": "Présentation du sujet", "type": "introduction"},
                    {"title": "Développement", "content": "Points principaux", "type": "content"},
                    {"title": "Exemples", "content": "Illustrations concrètes", "type": "content"},
                    {"title": "Conclusion", "content": "Synthèse et perspectives", "type": "conclusion"}
                ],
                "recommended_style": "professionnel",
                "estimated_duration": 8
            },
            "content_analysis": "général"
        }
