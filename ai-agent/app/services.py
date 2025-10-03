from typing import Optional
import os
import pathlib

from prompt import Receipe_Generation
from models import Ingredient, Receipe


HERE = pathlib.Path(__file__).resolve().parent
ENV_FILE = HERE.parent.joinpath('.env')

# Load .env into environment if python-dotenv is available. This is optional
# and does not override existing environment variables (override=False).
try:
	from dotenv import load_dotenv

	load_dotenv(ENV_FILE, override=False)
except Exception:
	# python-dotenv not installed or .env missing -> continue without error
	pass


def _call_gemini(prompt: str, model: str = "gemini-2.5-flash", **kwargs) -> str:
	
	api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GOOGLE_GENERATIVE_API_KEY")
	if not api_key:
		raise RuntimeError("Environment variable GOOGLE_API_KEY (or GOOGLE_GENERATIVE_API_KEY) is required")

	try:
		import google.generativeai as genai  # type: ignore
	except Exception as e:
		raise RuntimeError("google.generativeai is not installed. Install with: pip install google-generative-ai") from e

	genai.configure(api_key=api_key)

	# Ensure prompt is a plain string so the client interprets it as text
	prompt_text = prompt if isinstance(prompt, str) else str(prompt)

	resp = None
	last_exc = None

	# 1) Prefer GenerativeModel.generate_content (v0.8.x)
	GenerativeModel = getattr(genai, "GenerativeModel", None)
	if GenerativeModel is not None:
		for candidate_model in (model, f"models/{model}" if not str(model).startswith("models/") else None):
			if not candidate_model:
				continue
			try:
				gm = GenerativeModel(candidate_model)
				resp = gm.generate_content(prompt_text)
				break
			except Exception as e:
				last_exc = e

	# 2) genai.generate_text
	if resp is None and hasattr(genai, "generate_text"):
		try:
			resp = genai.generate_text(model=model, prompt=prompt_text, **kwargs)
		except Exception as e:
			last_exc = e

	# 3) genai.generate
	if resp is None and hasattr(genai, "generate"):
		try:
			resp = genai.generate(model=model, prompt=prompt_text, **kwargs)
		except Exception as e:
			last_exc = e

	# 4) genai.responses.create
	responses_mod = getattr(genai, "responses", None)
	if resp is None and responses_mod is not None and hasattr(responses_mod, "create"):
		try:
			resp = responses_mod.create(model=model, input=prompt_text, **kwargs)
		except Exception as e:
			last_exc = e

	# 5) genai.text.generate
	text_mod = getattr(genai, "text", None)
	if resp is None and text_mod is not None and hasattr(text_mod, "generate"):
		try:
			resp = text_mod.generate(model=model, prompt=prompt_text, **kwargs)
		except Exception as e:
			last_exc = e

	if resp is None:
		raise RuntimeError(f"Failed to invoke google.generativeai with available client methods: {last_exc}") from last_exc

	# Extract text heuristically from possible response shapes
	# common: object with .text or .candidates; or dict with candidates/outputs
	try:
		if hasattr(resp, "text"):
			return resp.text
		# some responses expose candidates as attribute
		if hasattr(resp, "candidates"):
			candidates = getattr(resp, "candidates")
			if candidates and len(candidates) > 0:
				first = candidates[0]
				# candidate may be object with .content or .text
				if hasattr(first, "content"):
					return getattr(first, "content")
				if hasattr(first, "text"):
					return getattr(first, "text")
				return str(first)
	except Exception:
		# fall back to dict-style parsing
		pass

	if isinstance(resp, dict):
		candidates = resp.get("candidates") or resp.get("outputs")
		if candidates and isinstance(candidates, list) and len(candidates) > 0:
			first = candidates[0]
			if isinstance(first, dict):
				return first.get("content") or first.get("text") or str(first)
			return str(first)

	return str(resp)


def generate_receipe(ingredient: Ingredient, model: Optional[str] = None) -> Receipe:
	model = model or "gemini-2.0-flash"

	list_of_ingredients = ingredient.list_of_ingredients
	cuisine = ingredient.cuisine

	prompt = Receipe_Generation.format(list_of_ingredients=list_of_ingredients, cuisine=cuisine)

	text = _call_gemini(prompt, model=model)

	# Parse the model output into structured fields (recipe name, time, procedure)
	def _parse_output(s: str) -> tuple[str, str, str]:
		import re

		lines = [ln.strip() for ln in s.splitlines() if ln.strip()]
		name = None
		time = None
		procedure_lines: list[str] = []

		# find explicit labels
		for i, ln in enumerate(lines):
			m_name = re.match(r"^(?:Receipe|Recipe)\s*:\s*(.+)$", ln, re.I)
			if m_name and not name:
				name = m_name.group(1).strip()
				continue
			m_time = re.match(r"^Time\s*:\s*(.+)$", ln, re.I)
			if m_time and not time:
				time = m_time.group(1).strip()
				continue
			m_proc = re.match(r"^Procedure\s*[:]?\s*$", ln, re.I)
			if m_proc:
				# everything after this line is procedure
				procedure_lines = lines[i + 1 :]
				break

		# if no explicit procedure label, try to collect numbered steps
		if not procedure_lines:
			numbered = [ln for ln in lines if re.match(r"^\d+\.", ln)]
			if numbered:
				procedure_lines = numbered

		# fallback heuristics
		if not name and lines:
			# first non-empty line that doesn't look like a step or time
			for ln in lines:
				if not re.match(r"^\d+\.", ln) and not re.match(r"^Time\s*:", ln, re.I):
					name = ln
					break
		if not time:
			# try to find a token like 'hour' or 'min' nearby
			for ln in lines:
				if re.search(r"\b(hour|hr|min|minute|minutes)\b", ln, re.I):
					time = ln
					break

		proc_text = "\n".join(procedure_lines) if procedure_lines else s
		return (name or "Unknown Recipe", time or "unknown", proc_text)

	recipe_name, recipe_time, recipe_procedure = _parse_output(text)

	return Receipe(recipe=recipe_name, time=recipe_time, procedure=recipe_procedure)

