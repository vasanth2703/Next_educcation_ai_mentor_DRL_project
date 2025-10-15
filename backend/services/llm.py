import httpx
import orjson
from typing import Dict, Any, Optional
import os, json, re
import logging

# Configure logging for llm.py
logger = logging.getLogger(__name__)

OLLAMA_BASE = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "deepseek-r1:1.5b")

class LLMService:
    def __init__(self, base_url: str = OLLAMA_BASE, model: str = OLLAMA_MODEL):
        self.base_url = base_url.rstrip("/")
        self.model = model

    async def generate_question(self, topic: str, difficulty: int, num_options: int = 4,
                                level: Optional[str] = None, style: Optional[str] = "mcq") -> Dict[str, Any]:
        """
        Uses Ollama /api/generate with stream=False to get a JSON blob defining the question.
        """
        sys_prompt = (
            "You are an expert exam-setter for engineering undergrad courses. "
            "Generate one question as strict JSON with the shape: "
            "{'question': str, 'options': [str], 'correct_index': int, 'answer': str, 'explanation': str}. "
            f"Topic={topic}. Difficulty={difficulty} on a 1-5 scale. "
            f"Level(Bloom)={level or 'auto'}. Style={style or 'mcq'}. "
            "Prefer concise, unambiguous phrasing. Keep options short; only one correct. "
            "IMPORTANT: Your response must be valid JSON only, with no additional text."
        )
        payload = {
            "model": self.model,
            "prompt": sys_prompt,
            "stream": False,
            "options": {"temperature": 0.7}
        }
        async with httpx.AsyncClient(timeout=60) as client:
            logger.info(f"Sending request to Ollama: {self.base_url}/api/generate with payload: {payload}")
            try:
                r = await client.post(f"{self.base_url}/api/generate", json=payload)
                r.raise_for_status()
                data = r.json()
                logger.info(f"Received raw response data from Ollama: {data}")
            except httpx.RequestError as exc:
                logger.error(f"An error occurred while requesting {exc.request.url!r}: {exc}")
                return {
                    "question": f"Error: Could not connect to LLM service for {topic} (difficulty {difficulty})",
                    "options": [],
                    "correct_index": None,
                    "answer": str(exc),
                    "explanation": "Please ensure the Ollama service is running and accessible."
                }
            except httpx.HTTPStatusError as exc:
                logger.error(f"Error response {exc.response.status_code} while requesting {exc.request.url!r}: {exc}")
                return {
                    "question": f"Error: LLM service returned an error for {topic} (difficulty {difficulty})",
                    "options": [],
                    "correct_index": None,
                    "answer": str(exc),
                    "explanation": f"HTTP Status Error: {exc.response.status_code}. Response: {exc.response.text}"
                }
            except Exception as exc:
                logger.error(f"An unexpected error occurred during LLM call: {exc}")
                return {
                    "question": f"Error: An unexpected error occurred during LLM call for {topic} (difficulty {difficulty})",
                    "options": [],
                    "correct_index": None,
                    "answer": str(exc),
                    "explanation": "An unexpected error occurred. Please check backend logs for details."
                }
            txt = data.get("response","").strip()
            logger.info(f"Extracted text from Ollama response: {txt}")
            
            # First, check if the response is wrapped in a code block
            code_block_pattern = r"```(?:json)?\s*([\s\S]*?)\s*```"
            code_block_match = re.search(code_block_pattern, txt)
            if code_block_match:
                # Extract content from code block
                json_content = code_block_match.group(1).strip()
                logger.info(f"Extracted JSON from code block: {json_content}")
                try:
                    obj = json.loads(json_content)
                    if "question" in obj:
                        return obj
                except Exception as e:
                    logger.error(f"JSON parsing failed for code block content: {e}")
            
            # Fallback to the original approach if code block extraction fails
            matches = re.findall(r"\{[\s\S]*\}", txt)
            logger.info(f"JSON matches found: {matches}")
            if matches:
                for m in matches[::-1]:
                    logger.info(f"Attempting to parse JSON: {m}")
                    try:
                        obj = json.loads(m)
                        if "question" in obj:
                            return obj
                    except Exception as e:
                        logger.error(f"JSON parsing failed for {m}: {e}")
                        continue
            return {
                "question": f"[LLM Freeform] {topic} (difficulty {difficulty})",
                "options": [],
                "correct_index": None,
                "answer": txt,
                "explanation": ""
            }
