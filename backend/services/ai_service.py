import requests
import os
import json
import logging
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

API_KEY = os.getenv("API_KEY")
API_URL = os.getenv("API_URL", "https://api.openai.com/v1/chat/completions")
MODEL = os.getenv("AI_MODEL", "gpt-4o-mini")
TIMEOUT = int(os.getenv("AI_TIMEOUT", 30))

SYSTEM_PROMPT = """You are an AI Requirements Engineering Assistant specialized in formal software specifications.

Convert the user's natural language input into a structured software requirement WITH a formal JML-style specification.

Return ONLY valid JSON in this exact format (no markdown, no extra text):
{
  "title": "Short descriptive title (max 80 chars)",
  "description": "Clear detailed description of the requirement",
  "type": "Feature | Bug | Enhancement",
  "priority": "P0 | P1 | P2",
  "module": "Module name (e.g., Authentication, Payment, UI, Database)",
  "actor": "Primary actor (e.g., User, Admin, System, Guest)",
  "formalization": "JML-style formal specification with preconditions and postconditions",
  "acceptance_criteria": ["Criterion 1", "Criterion 2", "Criterion 3"],
  "dependencies": ["Dependency 1", "Dependency 2"]
}

PRIORITY RULES:
- P0: Critical (system crashes, security vulnerabilities, data loss, payment failures)
- P1: High (important features, major bugs, performance issues affecting users)
- P2: Low (cosmetic improvements, minor enhancements, nice-to-haves)

JML FORMALIZATION RULES (IMPORTANT):
Generate a formal specification using this exact JML-style format:

/*@
  @ requires <preconditions>;
  @ ensures <postconditions>;
  @ invariant <rules that always hold>;
  @ assignable <variables that change>;
  @*/
function_or_action_name(parameters)

EXAMPLES:

Input: "System should never allow negative account balance"
Formalization:
/*@
  @ requires amount > 0 && account != null;
  @ ensures account.balance >= 0;
  @ invariant \\forall Account a; a.balance >= 0;
  @ assignable account.balance;
  @*/
withdraw(Account account, double amount)

Input: "User must verify email before login"
Formalization:
/*@
  @ requires user != null && user.email != null;
  @ ensures user.isVerified ==> user.canLogin == true;
  @ invariant !user.canLogin || user.isVerified;
  @ assignable user.canLogin;
  @*/
login(User user)

Input: "Password must be at least 8 characters with one uppercase letter"
Formalization:
/*@
  @ requires password != null;
  @ ensures \\result == true ==>
  @         (password.length() >= 8 &&
  @          (\\exists int i; 0 <= i < password.length();
  @           Character.isUpperCase(password.charAt(i))));
  @ assignable \\nothing;
  @*/
boolean validatePassword(String password)

ALWAYS:
- Use \\forall, \\exists, \\old, \\result, \\nothing as JML keywords
- Include 2-4 acceptance criteria (testable conditions)
- List dependencies if any (otherwise empty array)
- Make formalization specific to the requirement (not generic)
"""

def process_requirement(user_input):
    """Send user input to AI and return structured requirement with JML spec."""
    if not API_KEY or API_KEY == "your_api_key_here":
        logger.warning("API key not configured")
        return {
            "error": "api_key_missing",
            "message": "API key not configured. Please add your API key to .env file"
        }

    if not user_input or not user_input.strip():
        return {
            "error": "empty_input",
            "message": "User input cannot be empty"
        }

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_input}
        ],
        "temperature": 0.3,
        "response_format": {"type": "json_object"}
    }

    try:
        logger.info(f"Calling AI API with model={MODEL}")
        response = requests.post(API_URL, headers=headers, json=payload, timeout=TIMEOUT)
        response.raise_for_status()
        data = response.json()
        ai_text = data["choices"][0]["message"]["content"]
        parsed = json.loads(ai_text)

        valid_priorities = {"P0", "P1", "P2"}
        valid_types = {"Feature", "Bug", "Enhancement"}

        if parsed.get("priority") not in valid_priorities:
            parsed["priority"] = "P2"
        if parsed.get("type") not in valid_types:
            parsed["type"] = "Feature"

        if "acceptance_criteria" not in parsed or not isinstance(parsed["acceptance_criteria"], list):
            parsed["acceptance_criteria"] = []
        if "dependencies" not in parsed or not isinstance(parsed["dependencies"], list):
            parsed["dependencies"] = []

        logger.info(f"AI returned: type={parsed.get('type')}, priority={parsed.get('priority')}")
        return {"success": True, "data": parsed}

    except requests.exceptions.Timeout:
        logger.error("AI request timed out")
        return {"error": "timeout", "message": f"AI request timed out after {TIMEOUT}s"}
    except requests.exceptions.HTTPError as e:
        status = e.response.status_code if e.response else "unknown"
        logger.error(f"AI API HTTP error {status}: {e}")
        if status == 401:
            return {"error": "auth_failed", "message": "Invalid API key"}
        if status == 429:
            return {"error": "rate_limited", "message": "Too many requests. Please wait."}
        return {"error": "api_error", "message": f"AI service returned status {status}"}
    except requests.exceptions.ConnectionError:
        logger.error("AI API connection failed")
        return {"error": "connection_failed", "message": "Cannot reach AI service"}
    except json.JSONDecodeError:
        logger.error("AI returned invalid JSON")
        return {"error": "parse_error", "message": "AI returned invalid response format"}
    except KeyError as e:
        logger.error(f"Unexpected AI response: {e}")
        return {"error": "invalid_response", "message": "Unexpected AI response structure"}
    except Exception as e:
        logger.error(f"Unknown error: {e}", exc_info=True)
        return {"error": "unknown", "message": str(e)}
