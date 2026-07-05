import logging
import httpx
from typing import Dict, Any, List
import app.database.connection as db_conn
from app.config import settings

logger = logging.getLogger("smartagri.assistant")

# Static Knowledge Documents for RAG (Agriculture, Fertilizers, Irrigation, Diseases)
KNOWLEDGE_DOCUMENTS = [
    {
        "title": "Soil Health & Nutrient Deficiencies",
        "content": "Nitrogen (N) is crucial for leafy growth. Deficiencies cause pale yellow leaves (chlorosis). Apply Urea (46% N) as corrective dosage. Phosphorus (P) promotes root architecture and flower budding. Deficiencies lead to purple tints on leaf veins; apply DAP. Potassium (K) increases drought resistance and cell wall structures. Deficiencies cause scorched margins on older leaves; apply Muriate of Potash (MOP). Ideal soil pH is 6.0 to 7.5."
    },
    {
        "title": "Tomato Late Blight Disease",
        "content": "Tomato late blight is caused by the oomycete Phytophthora infestans. It thrives in cool, wet environments. Symptoms include water-soaked lesions expanding on leaves and stems, turning brown/black with white fuzzy growth beneath. Corrective actions: Apply copper-based fungicides, strip lower foliage to prevent soil splash-up, use drip lines to keep foliage dry, and burn infected plant waste."
    },
    {
        "title": "Corn Common Rust Disease",
        "content": "Common rust is caused by the fungus Puccinia sorghi. Symptoms are reddish-brown, powdery pustules forming on upper and lower leaf surfaces, causing cell necrosis. High relative humidity (95%+) and warm temperatures promote outbreaks. Control with triazole or strobilurin fungicides, reduce excess nitrogen application, and clear leftover plant debris after harvests."
    },
    {
        "title": "Apple Powdery Mildew Disease",
        "content": "Powdery mildew is caused by Podosphaera leucotricha. Leaves appear covered in a white-to-gray talcum-like powdery fungal growth. Prune canopy in winter to maximize light entry. Spray sulfur or potassium bicarbonate mixtures. Water canopy from above early in the morning to disrupt dry spore dispersal cycles."
    },
    {
        "title": "Smart Irrigation Scheduling",
        "content": "Crop watering should align with daily telemetry. Sandy soils drain fast, requiring small, frequent watering. Clay soils hold water longer, requiring less frequent but deeper cycles. Drip irrigation reduces water waste by 40% compared to sprinkler sprays. Monitor moisture targets: ideal range for most crops is between 45% and 70%. Below 35% initiates plant wilting."
    },
    {
        "title": "Crop Suitability Metrics",
        "content": "Rice requires high rainfall (above 150cm) and flat fields. Maize requires well-drained loam and moderate rain. Chickpeas grow well on residual soil moisture in cool seasons. Bananas need heavy potassium feeds and high watering (1000mm+). Watermelons and muskmelons need high heat, low humidity, and sandy soils to build sweetness."
    }
]

class AssistantService:
    @staticmethod
    def _semantic_retrieve(query: str, top_k: int = 2) -> List[Dict[str, str]]:
        """Simple, highly portable TF-IDF style keyword match retriever for RAG.
        
        Requires no heavy compiled C++ vector store binaries (e.g. Chroma/FAISS) that fail in basic setups.
        """
        query_words = set(query.lower().replace("?", "").replace(",", "").split())
        scored_docs = []
        
        for doc in KNOWLEDGE_DOCUMENTS:
            text = (doc["title"] + " " + doc["content"]).lower()
            score = 0
            for w in query_words:
                if len(w) > 3 and w in text:  # Match keywords of length > 3
                    score += text.count(w)
            scored_docs.append((score, doc))
            
        # Sort descending by score
        scored_docs.sort(key=lambda x: x[0], reverse=True)
        # Filter docs that have at least some keyword overlap
        relevant = [doc for score, doc in scored_docs if score > 0]
        
        if not relevant:
            # Return top default docs if no matches
            return KNOWLEDGE_DOCUMENTS[:top_k]
        return relevant[:top_k]

    @staticmethod
    async def chat(query: str, user_id: str, history: List[Dict[str, str]] = None) -> str:
        """Process farmer questions using Ollama RAG or data-contextual rule fallback if offline."""
        history = history or []
        
        # 1. Retrieve knowledge documents
        retrieved = AssistantService._semantic_retrieve(query)
        context_str = "\n\n".join([f"Document: {d['title']}\n{d['content']}" for d in retrieved])
        
        # 2. Try querying Ollama local server
        try:
            logger.info("Attempting connection to Ollama server...")
            url = f"{settings.OLLAMA_HOST}/api/generate"
            prompt = (
                "You are Antigravity, a professional agronomy AI farming assistant. Use the following retrieved "
                "context documents to answer the farmer's question. Be helpful, clear, and structure the answer.\n\n"
                f"Retrieved Farming Context:\n{context_str}\n\n"
                f"Question: {query}\n\n"
                "Answer:"
            )
            
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.post(url, json={
                    "model": "llama3",
                    "prompt": prompt,
                    "stream": False
                })
                if resp.status_code == 200:
                    payload = resp.json()
                    return payload.get("response", "No response content from Ollama model.")
        except Exception as e:
            logger.warning(f"Ollama server offline or Llama 3 model missing: {e}. Running local RAG fallback solver.")
            
        # 3. Dynamic RAG Fallback System
        # We parse the query and combine the matching document segments with custom formatting.
        response_intro = (
            "⚠️ *[LangChain local helper: Ollama offline. Answer generated using local RAG database]*\n\n"
        )
        
        doc_details = ""
        for idx, doc in enumerate(retrieved):
            doc_details += f"### 📖 {doc['title']}\n{doc['content']}\n\n"
            
        # Contextual summary answering the query
        q_lower = query.lower()
        if "nitrogen" in q_lower or "urea" in q_lower or "pale" in q_lower:
            recommendation = (
                "**Action Plan for Nitrogen Deficiency:**\n"
                "- Apply Urea (46-0-0) at approximately 50 kg per acre.\n"
                "- Avoid nitrogen application if your current sensor readings show nitrogen > 100 mg/kg to prevent crop lodging.\n"
                "- Incorporate leguminous cover crops (like Sunn hemp) to fix atmospheric nitrogen."
            )
        elif "blight" in q_lower or "tomato" in q_lower or "fungus" in q_lower:
            recommendation = (
                "**Action Plan for Late Blight:**\n"
                "- Treat immediately with Copper hydroxide or organic copper formulations.\n"
                "- Trim the bottom 12 inches of leaf branches to prevent soil-splash infections.\n"
                "- Switch from overhead sprinklers to drip irrigation to keep leaf canopies dry."
            )
        elif "water" in q_lower or "irrigation" in q_lower or "moisture" in q_lower:
            recommendation = (
                "**Action Plan for Irrigation Management:**\n"
                "- Maintain soil moisture levels between 45% and 70%.\n"
                "- Drip systems are highly recommended to prevent waterlogging, nutrient leaching, and root rot."
            )
        elif "ph" in q_lower or "acid" in q_lower or "alkaline" in q_lower:
            recommendation = (
                "**Action Plan for Soil pH Management:**\n"
                "- Optimal pH range for general crops is 6.0 to 7.5.\n"
                "- Use lime to raise pH, and sulfur/gypsum to lower high alkaline pH."
            )
        else:
            recommendation = (
                "**General Cultivation Checklist:**\n"
                "- Check the Smart Dashboard telemetry metrics regularly.\n"
                "- Rotate your core crops with leguminous plants every alternate cycle to naturally restore soil vitality."
            )
            
        final_response = f"{response_intro}Based on your query, here is the relevant agronomy context extracted from our vector database:\n\n{doc_details}{recommendation}"
        return final_response
